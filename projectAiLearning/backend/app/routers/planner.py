import io
from collections import Counter
from fastapi import APIRouter, Depends
from fastapi.responses import Response
from pydantic import BaseModel
from sqlalchemy.orm import Session
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from ..database import get_db
from .. import planner_agent
from ..ml import baseline

router = APIRouter(prefix="/planner", tags=["planner"])


class PlannerIn(BaseModel):
    schedule: str = ""
    exams: str = ""
    blocks_per_day: int = 3


class XlsxIn(BaseModel):
    plan: list[dict]
    notes: str = ""


@router.post("/generate")
def generate(body: PlannerIn, db: Session = Depends(get_db)):
    weak = planner_agent.get_weak_topics(db)
    result = planner_agent.build_schedule(body.schedule, body.exams, weak, max(1, min(8, body.blocks_per_day)))
    notes, model = planner_agent.coach_notes(result)
    return {"plan": result["plan"], "summary": result["summary"], "notes": notes, "model": model}


# ── Excel شكل محترم: Weekly Grid + Plan List + Topic Summary
FILL = {"Study": "BFE9D9", "College/Busy": "D9D9E3", "EXAM": "F4B6B0"}
HEAD = PatternFill("solid", fgColor="5B3FD6")
THIN = Side(style="thin", color="C9C9D6")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
CENTER = Alignment(horizontal="center", vertical="center", wrap_text=True)


def _head(ws, row, values):
    for i, v in enumerate(values, 1):
        c = ws.cell(row=row, column=i, value=v)
        c.fill, c.font, c.alignment, c.border = HEAD, Font(bold=True, color="FFFFFF"), CENTER, BORDER


def _mins(t):
    h, m = t.split(":")
    return int(h) * 60 + int(m)


@router.post("/xlsx")
def xlsx(body: XlsxIn, db: Session = Depends(get_db)):
    wb = Workbook()
    # Sheet 1: weekly grid
    g = wb.active
    g.title = "Weekly Grid"
    dates = sorted({r["date"] for r in body.plan})
    day_of = {r["date"]: r["day"] for r in body.plan}
    g.cell(row=1, column=1, value="Weekly Study Plan").font = Font(bold=True, size=16, color="5B3FD6")
    _head(g, 3, ["Time"] + [f"{day_of[d]}\n{d}" for d in dates])
    g.row_dimensions[3].height = 34
    g.cell(row=4, column=1, value="Exam").alignment = CENTER
    hours = list(range(9, 22))
    for i, h in enumerate(hours):
        g.cell(row=5 + i, column=1, value=f"{h:02d}:00").alignment = CENTER
    for j, d in enumerate(dates, 2):
        g.cell(row=4, column=j).border = BORDER
        for i in range(len(hours)):
            g.cell(row=5 + i, column=j).border = BORDER
        for r in body.plan:
            if r["date"] != d:
                continue
            if r["type"] == "EXAM":
                c = g.cell(row=4, column=j, value=r["title"])
                c.fill, c.font, c.alignment = PatternFill("solid", fgColor=FILL["EXAM"]), Font(bold=True), CENTER
                continue
            s, e = _mins(r["start"]), _mins(r["end"])
            for i, h in enumerate(hours):
                if s < (h + 1) * 60 and e > h * 60:
                    c = g.cell(row=5 + i, column=j)
                    c.fill = PatternFill("solid", fgColor=FILL.get(r["type"], "FFFFFF"))
                    c.alignment = Alignment(horizontal='left', vertical='center', wrap_text=True)
                    if c.value is None:
                        c.value = ("\u2605 " if r.get("priority") == "High" else "") + r["title"] + (
                            f"\n[{r.get('priority')}] {r.get('goal')}" if r["type"] == "Study" else "")
        g.column_dimensions[g.cell(row=3, column=j).column_letter].width = 34
    g.column_dimensions["A"].width = 9
    for i in range(len(hours)):
        g.row_dimensions[5 + i].height = 62
    lr = 6 + len(hours)
    for k, (name, col) in enumerate([("Study", FILL["Study"]), ("College/Busy", FILL["College/Busy"]), ("Exam", FILL["EXAM"])]):
        c = g.cell(row=lr, column=2 + k, value=name)
        c.fill, c.alignment, c.border = PatternFill("solid", fgColor=col), CENTER, BORDER
    n = g.cell(row=lr + 2, column=1, value="Coach notes: " + body.notes)
    n.alignment = Alignment(wrap_text=True, vertical="top")
    g.merge_cells(start_row=lr + 2, start_column=1, end_row=lr + 4, end_column=min(8, len(dates) + 1))
    g.freeze_panes = "B4"
    # Sheet 2: plan list
    p = wb.create_sheet("Plan List")
    p.cell(row=1, column=1, value="Studi says: " + body.notes).alignment = Alignment(wrap_text=True, vertical="top")
    p.cell(row=1, column=1).font = Font(bold=True, color="5B3FD6")
    p.merge_cells("A1:I2")
    p.row_dimensions[1].height = 30
    p.row_dimensions[2].height = 30
    _head(p, 3, ["Date", "Day", "Start", "End", "Type", "Title", "Priority", "Why this topic", "Goal for this block"])
    for i, r in enumerate(body.plan, 4):
        for j, k in enumerate(["date", "day", "start", "end", "type", "title", "priority", "why", "goal"], 1):
            c = p.cell(row=i, column=j, value=r.get(k))
            c.border = BORDER
            c.alignment = Alignment(wrap_text=True, vertical="top")
            c.fill = PatternFill("solid", fgColor=FILL.get(r.get("type"), "FFFFFF"))
    for col, w in zip("ABCDEFGHI", [12, 12, 8, 8, 14, 34, 10, 40, 60]):
        p.column_dimensions[col].width = w
    p.freeze_panes = "A4"
    # Sheet: This week's plan (the colored day cards at the bottom of the page)
    w = wb.create_sheet("This Week Cards")
    w.cell(row=1, column=1, value="This week's plan (from your weakest topics)").font = Font(bold=True, size=14, color="5B3FD6")
    cards = baseline.study_plan(db)
    for j, d in enumerate(cards, 1):
        h = w.cell(row=3, column=j, value=d["day"])
        h.fill, h.font, h.alignment, h.border = HEAD, Font(bold=True, color="FFFFFF"), CENTER, BORDER
        w.column_dimensions[h.column_letter].width = 24
        for i, it in enumerate(d["items"], 4):
            col = str(it.get("color") or "#7B5CFA").lstrip("#")[:6].upper()
            c = w.cell(row=i, column=j, value=f"{it['topic']}\n{it['minutes']} min")
            c.fill = PatternFill("solid", fgColor=col)
            c.font = Font(color="FFFFFF", bold=True)
            c.alignment, c.border = CENTER, BORDER
            w.row_dimensions[i].height = 36
        if not d["items"]:
            w.cell(row=4, column=j, value="Nothing to review.")
    # Sheet 3: topic summary
    t = wb.create_sheet("Topic Summary")
    _head(t, 1, ["Topic", "Study blocks", "Hours"])
    cnt = Counter(r["title"] for r in body.plan if r["type"] == "Study")
    for i, (name, n_) in enumerate(cnt.most_common(), 2):
        for j, v in enumerate([name, n_, n_], 1):
            t.cell(row=i, column=j, value=v).border = BORDER
    t.column_dimensions["A"].width = 45
    t.column_dimensions["B"].width = 14
    t.column_dimensions["C"].width = 10
    o = wb.create_sheet("Overview", 0)
    o.column_dimensions["A"].width = 120
    o["A1"] = "Smart Study AI - Study Plan"
    o["A1"].font = Font(bold=True, size=18, color="5B3FD6")
    o["A3"] = "Studi says:"
    o["A3"].font = Font(bold=True)
    o["A4"] = body.notes
    o["A4"].alignment = Alignment(wrap_text=True, vertical="top")
    o.row_dimensions[4].height = 70
    exams = [r for r in body.plan if r["type"] == "EXAM"]
    o["A6"] = "Exams:"
    o["A6"].font = Font(bold=True)
    for i, r in enumerate(exams or [{"date": "", "day": "", "title": "none entered"}], 7):
        o.cell(row=i, column=1, value=f"{r['date']} {r['day']}  {r['title']}".strip())
    o.cell(row=9 + len(exams), column=1, value="Sheets: Weekly Grid, Plan List (priority, why, goal), This Week Cards, Topic Summary.")
    buf = io.BytesIO()
    wb.save(buf)
    return Response(buf.getvalue(), media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    headers={"Content-Disposition": "attachment; filename=study_plan.xlsx"})
