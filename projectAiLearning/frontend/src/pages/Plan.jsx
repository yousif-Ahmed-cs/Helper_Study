import { useEffect, useState } from "react";
import { PageTitle, Card, Button } from "../components/ui.jsx";
import { getStudyPlan } from "../api/client.js";

const BASE = "http://localhost:8000";
const TYPE_STYLE = {
  Study: "bg-white",
  EXAM: "bg-red-100 font-semibold",
  "College/Busy": "bg-ink/10 text-ink/70",
};

function Planner() {
  const [schedule, setSchedule] = useState("Sat 09:00-11:00 Networks lecture\nSun 12:00-14:00 Automata lab");
  const [exams, setExams] = useState("");
  const [blocks, setBlocks] = useState(3);
  const [res, setRes] = useState(null);
  const [loading, setLoading] = useState(false);
  const [err, setErr] = useState("");

  async function generate() {
    setLoading(true); setErr("");
    try {
      const r = await fetch(BASE + "/planner/generate", {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ schedule, exams, blocks_per_day: Number(blocks) || 3 }),
      });
      if (!r.ok) throw new Error("Request failed: " + r.status);
      setRes(await r.json());
    } catch (e) { setErr(String(e.message || e)); }
    setLoading(false);
  }

  async function download() {
    const r = await fetch(BASE + "/planner/xlsx", {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ plan: res.plan, notes: res.notes }),
    });
    const url = URL.createObjectURL(await r.blob());
    const a = document.createElement("a");
    a.href = url; a.download = "study_plan.xlsx"; a.click();
    URL.revokeObjectURL(url);
  }

  const box = "w-full rounded-lg border border-ink/10 bg-white p-2 text-sm";
  return (
    <Card title="AI Planner (LangChain + Ollama)" className="mb-6">
      <div className="grid gap-3 md:grid-cols-2">
        <label className="text-sm">College / weekly schedule (one per line: Sat 09:00-11:00 Networks lecture)
          <textarea className={box} rows={5} value={schedule} onChange={(e) => setSchedule(e.target.value)} />
        </label>
        <label className="text-sm">Exams (one per line: 2026-12-10 Networks)
          <textarea className={box} rows={5} value={exams} onChange={(e) => setExams(e.target.value)} />
        </label>
      </div>
      <div className="mt-3 flex flex-wrap items-center gap-3">
        <label className="text-sm">Study blocks/day
          <input type="number" min="1" max="8" className="ml-2 w-16 rounded-lg border border-ink/10 bg-white p-1" value={blocks} onChange={(e) => setBlocks(e.target.value)} />
        </label>
        <Button onClick={generate} disabled={loading}>{loading ? "Generating..." : "Generate plan"}</Button>
        {res && <Button onClick={download}>Download Excel</Button>}
        {err && <span className="text-sm text-red-600">{err}</span>}
      </div>
      {res && (
        <div className="mt-4">
          <div className="mb-3 rounded-xl bg-white p-3 text-sm">
            <b>Studi says{res.model ? ` (${res.model})` : ""}:</b> {res.notes}
          </div>
          <div className="max-h-96 overflow-auto rounded-xl">
            <table className="w-full text-left text-sm">
              <thead className="sticky top-0 bg-brand text-white">
                <tr>{["Date", "Day", "Start", "End", "Type", "Title", "Priority", "Why", "Goal"].map((h) => <th key={h} className="p-2">{h}</th>)}</tr>
              </thead>
              <tbody>
                {res.plan.map((r, i) => (
                  <tr key={i} className={TYPE_STYLE[r.type] || "bg-white"}>
                    <td className="p-2">{r.date}</td><td className="p-2">{r.day}</td>
                    <td className="p-2">{r.start}</td><td className="p-2">{r.end}</td>
                    <td className="p-2">{r.type}</td><td className="p-2">{r.title}</td>
                    <td className="p-2">{r.priority}</td><td className="p-2 text-xs">{r.why}</td><td className="p-2 text-xs">{r.goal}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </Card>
  );
}

export default function Plan() {
  const [plan, setPlan] = useState([]);
  useEffect(() => { getStudyPlan().then(setPlan); }, []);

  return (
    <>
      <PageTitle hint="Built from your weakest topics, your college schedule and your exams.">This week's plan</PageTitle>
      <Planner />
      <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-7">
        {plan.map((d) => (
          <div key={d.day} className="rounded-3xl bg-lav p-3">
            <h3 className="mb-3 font-semibold">{d.day}</h3>
            <div className="space-y-2">
              {d.items.map((it, i) => (
                <div key={i} className="rounded-lg p-2 text-sm text-white" style={{ background: it.color }}>
                  <div className="font-medium">{it.topic}</div>
                  <div className="text-xs opacity-90">{it.minutes} min</div>
                </div>
              ))}
              {d.items.length === 0 && <p className="text-sm text-ink/50">Nothing to review.</p>}
            </div>
          </div>
        ))}
      </div>
    </>
  );
}
