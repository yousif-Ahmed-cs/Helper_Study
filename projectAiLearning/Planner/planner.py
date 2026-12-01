"""Helper Study - Planner Agent (LangChain version of the n8n workflow).

n8n node                 ->  code step
Study Planner Form       ->  read_inputs()      (schedule.txt, exams.txt)
Get Weak Topics          ->  get_weak_topics    (LangChain tool, calls the API)
Build Schedule           ->  build_schedule     (LangChain tool, no conflicts)
Ollama Coach Notes       ->  coach_notes()      (LangChain: prompt | ChatOllama)
Add Notes + Make Excel   ->  save_excel()
Save Excel to Disk       ->  study_plan.xlsx next to this file
"""
import datetime as dt
import re
import sys
from pathlib import Path

import requests
from langchain_core.tools import tool
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from openpyxl import Workbook

API = "http://127.0.0.1:8000"
MODEL = "llama3.2"          # غيّره لاسم موديل Ollama بتاعك
BLOCKS_PER_DAY = 3
DAY_START, DAY_END, BLOCK = 9 * 60, 22 * 60, 60
HERE = Path(__file__).parent
DAYS = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]  # python weekday(): Mon=0
FULL = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def hm(m):
    return f"{m // 60:02d}:{m % 60:02d}"


def to_min(s):
    h, m = s.split(":")
    return int(h) * 60 + int(m)


# ---- node 1: form -> read_inputs
def read_inputs():
    schedule = (HERE / "schedule.txt").read_text(encoding="utf-8")
    exams = (HERE / "exams.txt").read_text(encoding="utf-8")
    return schedule, exams


# ---- node 2: Get Weak Topics (tool)
@tool
def get_weak_topics() -> list:
    """Get the student's weak topics from the Helper_Study API."""
    r = requests.get(f"{API}/insights/weak-topics", timeout=15)
    r.raise_for_status()
    return r.json()


# ---- node 3: Build Schedule (tool)
@tool
def build_schedule(schedule_text: str, exams_text: str, weak: list) -> dict:
    """Build a 7-day study plan with no overlap with busy times; exams get more blocks."""
    today = dt.date.today()
    days = [{"date": today + dt.timedelta(days=i), "busy": []} for i in range(7)]
    rows = []
    for line in schedule_text.splitlines():
        m = re.match(r"^\s*([A-Za-z]{3})[a-z]*\s+(\d{1,2}:\d{2})\s*-\s*(\d{1,2}:\d{2})\s*(.*)$", line)
        if not m or m.group(1).lower() not in DAYS:
            continue
        di, s, e = DAYS.index(m.group(1).lower()), to_min(m.group(2)), to_min(m.group(3))
        if e <= s:
            continue
        for d in days:
            if d["date"].weekday() == di:
                d["busy"].append((s, e))
                rows.append((d["date"], s, [str(d["date"]), FULL[di], hm(s), hm(e), "College/Busy", m.group(4) or "Busy"]))
    exams = []
    for line in exams_text.splitlines():
        m = re.match(r"^\s*(\d{4}-\d{2}-\d{2})\s+(.+)$", line)
        if not m:
            continue
        d = dt.date.fromisoformat(m.group(1))
        exams.append({"date": d, "subject": m.group(2).strip(), "left": (d - today).days})
        rows.append((d, -1, [str(d), FULL[d.weekday()], "", "", "EXAM", m.group(2).strip()]))
    topics = [{"title": f"{w['topic']} ({w['course']})", "course": str(w.get("course", "")).lower(),
               "w": float(w.get("weakness_score") or 30), "n": 0} for w in weak]
    for ex in exams:
        if not 0 <= ex["left"] <= 14:
            continue
        key, hit = ex["subject"].lower(), False
        for t in topics:
            if t["course"] and (t["course"] in key or key in t["course"]):
                t["w"] *= 1 + 3 / (ex["left"] + 1)
                hit = True
        if not hit:
            topics.append({"title": ex["subject"] + " revision", "course": key,
                           "w": 70 * (1 + 3 / (ex["left"] + 1)), "n": 0})
    if not topics:
        topics.append({"title": "General revision", "course": "", "w": 50, "n": 0})
    exam_dates = {e["date"] for e in exams}
    for d in days:
        if d["date"] in exam_dates:
            continue
        placed, s = 0, DAY_START
        while s + BLOCK <= DAY_END and placed < BLOCKS_PER_DAY:
            e = s + BLOCK
            if not any(s < be and e > bs for bs, be in d["busy"]):
                topics.sort(key=lambda t: t["w"] / (t["n"] + 1), reverse=True)
                t = topics[0]
                t["n"] += 1
                placed += 1
                rows.append((d["date"], s, [str(d["date"]), FULL[d["date"].weekday()], hm(s), hm(e), "Study", t["title"]]))
            s += BLOCK
    rows.sort(key=lambda r: (r[0], r[1]))
    summary = "; ".join(f"{t['title']}: {t['n']} blocks" for t in topics)
    return {"plan": [r[2] for r in rows], "summary": summary,
            "exams": [{"date": str(e["date"]), "subject": e["subject"]} for e in exams]}


# ---- node 4: Ollama Coach Notes (LangChain chain)
def coach_notes(result):
    try:
        from langchain_ollama import ChatOllama
        prompt = ChatPromptTemplate.from_template(
            "You are Studi, a friendly study coach. In 3 short sentences, give advice. "
            "Study blocks planned this week: {summary}. Exams: {exams}. Plain text.")
        chain = prompt | ChatOllama(model=MODEL) | StrOutputParser()
        return chain.invoke({"summary": result["summary"], "exams": result["exams"]}).strip()
    except Exception as ex:  # same as onError=continue in n8n
        print("Ollama مش شغال، هكمل من غير نصايح الـ AI:", type(ex).__name__)
        return "Plan summary: " + result["summary"]


# ---- node 5+6: Add Notes + Make Excel
def save_excel(result, note):
    wb = Workbook()
    ws = wb.active
    ws.title = "Study Plan"
    ws.append(["Date", "Day", "Start", "End", "Type", "Title"])
    for r in result["plan"]:
        ws.append(r)
    ws.append(["", "", "", "", "Coach notes", note])
    for col, w in zip("ABCDEF", [12, 12, 8, 8, 14, 60]):
        ws.column_dimensions[col].width = w
    out = HERE / "study_plan.xlsx"
    wb.save(out)
    return out


def main():
    schedule, exams = read_inputs()
    try:
        weak = get_weak_topics.invoke({})
    except Exception as ex:
        sys.exit(f"الـ backend مش شغال على {API} ({type(ex).__name__}). شغّله الأول.")
    result = build_schedule.invoke({"schedule_text": schedule, "exams_text": exams, "weak": weak})
    note = coach_notes(result)
    out = save_excel(result, note)
    print("خلص. الملف:", out)
    print(note)


if __name__ == "__main__":
    main()
