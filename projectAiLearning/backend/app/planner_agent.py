"""Planner Agent (LangChain) = نفس الـ n8n workflow بس كود.

n8n node            ->  هنا
Form                ->  الـ React form بيبعت schedule و exams
Get Weak Topics     ->  get_weak_topics(db)   (من قاعدة البيانات مباشرة)
Build Schedule      ->  build_schedule(...)   (بدون تعارض)
Ollama Coach Notes  ->  coach_notes(...)      (LangChain: prompt | ChatOllama)
Make Excel          ->  routers/planner.py /planner/xlsx
"""
import datetime as dt
import json
import re
import urllib.request

from . import config
from .ml import baseline

DAY_START, DAY_END, BLOCK = 9 * 60, 22 * 60, 60
DAYS = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]
FULL = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def _hm(m):
    return f"{m // 60:02d}:{m % 60:02d}"


def _min(s):
    h, m = s.split(":")
    return int(h) * 60 + int(m)


# ── node: Get Weak Topics
def get_weak_topics(db):
    return baseline.weak_topics(db)


def _priority(t):
    if t["exam_left"] is not None and t["exam_left"] <= 3:
        return "High"
    return "High" if t["w"] >= 60 else "Medium" if t["w"] >= 35 else "Low"


def _why(t):
    parts = [f"weakness score {round(t['base'])}/100"]
    if t["avg"] is not None:
        parts.append(f"quiz average {t['avg']}%")
    if t["gap"] is not None:
        parts.append(f"last reviewed {t['gap']} days ago")
    if t["exam_left"] is not None:
        parts.append(f"exam in {t['exam_left']} days")
    return ", ".join(parts)


def _rule_goal(title, n, exam_left):
    steps = ["Review your notes and write the key concepts of {t} in your own words.",
             "Solve 5 practice questions on {t} and mark the ones you got wrong.",
             "Redo the wrong questions on {t}, then take a mini quiz without notes."]
    g = steps[(n - 1) % 3].format(t=title)
    if exam_left is not None and exam_left <= 7 and (n - 1) % 3 == 2:
        g = f"Exam-style practice on {title}: timed questions, then fix every mistake."
    return g


# ── node: Build Schedule
def build_schedule(schedule_text, exams_text, weak, blocks_per_day=3):
    today = dt.date.today()
    days = [{"date": today + dt.timedelta(days=i), "busy": []} for i in range(7)]
    rows = []
    for line in (schedule_text or "").splitlines():
        m = re.match(r"^\s*([A-Za-z]{3})[a-z]*\s+(\d{1,2}:\d{2})\s*-\s*(\d{1,2}:\d{2})\s*(.*)$", line)
        if not m or m.group(1).lower() not in DAYS:
            continue
        di, s, e = DAYS.index(m.group(1).lower()), _min(m.group(2)), _min(m.group(3))
        if e <= s:
            continue
        for d in days:
            if d["date"].weekday() == di:
                d["busy"].append((s, e))
                rows.append((d["date"], s, {"date": str(d["date"]), "day": FULL[di], "start": _hm(s), "end": _hm(e),
                                            "type": "College/Busy", "title": m.group(4) or "Busy"}))
    exams = []
    for line in (exams_text or "").splitlines():
        m = re.match(r"^\s*(\d{4}-\d{2}-\d{2})\s+(.+)$", line)
        if not m:
            continue
        try:
            d = dt.date.fromisoformat(m.group(1))
        except ValueError:
            continue
        exams.append({"date": d, "subject": m.group(2).strip(), "left": (d - today).days})
        rows.append((d, -1, {"date": str(d), "day": FULL[d.weekday()], "start": "", "end": "", "type": "EXAM",
                             "title": m.group(2).strip()}))
    topics = [{"title": f"{w['topic']} ({w['course']})", "course": str(w.get("course", "")).lower(),
               "w": float(w.get("weakness_score") or 30), "n": 0, "avg": w.get("avg_score"),
               "gap": w.get("days_since_review"), "exam_left": None, "base": float(w.get("weakness_score") or 30)}
              for w in weak]
    for ex in exams:
        if not 0 <= ex["left"] <= 14:
            continue
        key, hit = ex["subject"].lower(), False
        for t in topics:
            if t["course"] and (t["course"] in key or key in t["course"]):
                t["w"] *= 1 + 3 / (ex["left"] + 1)
                t["exam_left"] = ex["left"] if t["exam_left"] is None else min(t["exam_left"], ex["left"])
                hit = True
        if not hit:
            topics.append({"title": ex["subject"] + " revision", "course": key,
                           "w": 70 * (1 + 3 / (ex["left"] + 1)), "n": 0, "avg": None, "gap": None,
                           "exam_left": ex["left"], "base": 70.0})
    if not topics:
        topics.append({"title": "General revision", "course": "", "w": 50, "n": 0, "avg": None,
                       "gap": None, "exam_left": None, "base": 50.0})
    exam_dates = {e["date"] for e in exams}
    for d in days:
        if d["date"] in exam_dates:
            continue
        placed, s = 0, DAY_START
        while s + BLOCK <= DAY_END and placed < blocks_per_day:
            e = s + BLOCK
            if not any(s < be and e > bs for bs, be in d["busy"]):
                topics.sort(key=lambda t: t["w"] / (t["n"] + 1), reverse=True)
                t = topics[0]
                t["n"] += 1
                placed += 1
                rows.append((d["date"], s, {"date": str(d["date"]), "day": FULL[d["date"].weekday()],
                                            "start": _hm(s), "end": _hm(e), "type": "Study", "title": t["title"],
                                            "priority": _priority(t), "why": _why(t),
                                            "goal": _rule_goal(t["title"], t["n"], t["exam_left"]),
                                            "step": t["n"] - 1}))
            s += BLOCK
    rows.sort(key=lambda r: (r[0], r[1]))
    summary = "; ".join(f"{t['title']}: {t['n']} blocks" for t in topics)
    return {"plan": [r[2] for r in rows], "summary": summary,
            "exams": [{"date": str(e["date"]), "subject": e["subject"]} for e in exams]}


# ── اختيار اسم الموديل: من config أو أول qwen متسطّب
def pick_model():
    if config.OLLAMA_MODEL:
        return config.OLLAMA_MODEL
    try:
        with urllib.request.urlopen(config.OLLAMA_URL + "/api/tags", timeout=3) as r:
            names = [m["name"] for m in json.load(r).get("models", [])]
        for n in names:
            if "qwen" in n.lower():
                return n
        return names[0] if names else None
    except Exception:
        return None


def _rule_notes(result):
    top = [t.split(":")[0] for t in result["summary"].split("; ")[:2]]
    msg = "Start with " + " and ".join(top) + ", they get the most study time because they are your weakest or closest to an exam."
    if result["exams"]:
        msg += " Exams: " + ", ".join(f"{e['subject']} on {e['date']}" for e in result["exams"]) + "."
    return msg + " Take a 10 minute break between blocks and sleep well before exam days."


# ── node: Ollama Coach Notes + block goals (LangChain)
# الموديل صغير (0.5b)، فالـ prompt قصير والرد بيتفحص، ولو مش مظبوط بنستخدم النص الجاهز.
def coach_notes(result):
    fallback = _rule_notes(result)
    model = pick_model()
    if not model:
        return fallback, None
    try:
        from langchain_core.output_parsers import StrOutputParser
        from langchain_core.prompts import ChatPromptTemplate
        from langchain_ollama import ChatOllama

        counts = {}
        for r in result["plan"]:
            if r["type"] == "Study":
                counts[r["title"]] = counts.get(r["title"], 0) + 1
        titles = [t for t, _ in sorted(counts.items(), key=lambda x: -x[1])[:5]]
        prompt = ChatPromptTemplate.from_template(
            'Return JSON only: {{"notes": "two short study tips", "goals": {{"TOPIC": ["goal 1", "goal 2", "goal 3"]}}}}. '
            "Each goal is one short action for a one hour study block. Topics: {titles}.")
        chain = prompt | ChatOllama(model=model, base_url=config.OLLAMA_URL, format="json", temperature=0.3) | StrOutputParser()
        text = chain.invoke({"titles": titles})
        text = re.sub(r"<think>.*?</think>", "", text, flags=re.S).strip()
        data = json.loads(text[text.index("{"): text.rindex("}") + 1])
        goals = data.get("goals") if isinstance(data.get("goals"), dict) else {}
        for r in result["plan"]:
            g = goals.get(r["title"])
            if r["type"] == "Study" and isinstance(g, list):
                g = [x for x in g if isinstance(x, str) and 10 <= len(x) <= 200]
                if g:
                    r["goal"] = g[r["step"] % len(g)]
        notes = data.get("notes")
        if isinstance(notes, list):
            notes = " ".join(str(x) for x in notes)
        notes = str(notes or "").strip()
        return (notes if len(notes) >= 20 else fallback), model
    except Exception:
        return fallback, model
