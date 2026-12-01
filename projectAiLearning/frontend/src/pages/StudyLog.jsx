import { useEffect, useState } from "react";
import { Card, PageTitle, Button } from "../components/ui.jsx";
import { getSessions, addSession, getTopics } from "../api/client.js";

export default function StudyLog() {
  const [topics, setTopics] = useState([]);
  const [rows, setRows] = useState([]);
  const [form, setForm] = useState({ topic_id: 1, date: new Date().toISOString().slice(0, 10), minutes: 45, focus_level: 3 });
  const set = (k) => (e) => setForm({ ...form, [k]: e.target.type === "number" || k === "topic_id" ? +e.target.value : e.target.value });

  const load = () => getSessions().then(setRows);
  useEffect(() => { getTopics().then(setTopics); load(); }, []);

  const submit = async (e) => {
    e.preventDefault();
    await addSession(form);
    load();
  };
  const name = (id) => topics.find((t) => t.id === id)?.name ?? "";

  return (
    <>
      <PageTitle hint="Log each session so the plan can learn from it">Study log</PageTitle>
      <Card title="Add a session">
        <form onSubmit={submit} className="flex flex-wrap items-end gap-3">
          <label className="text-sm">Topic<br />
            <select value={form.topic_id} onChange={set("topic_id")}>
              {topics.map((t) => <option key={t.id} value={t.id}>{t.name}</option>)}
            </select>
          </label>
          <label className="text-sm">Date<br /><input type="date" value={form.date} onChange={set("date")} /></label>
          <label className="text-sm">Minutes<br /><input type="number" min="5" value={form.minutes} onChange={set("minutes")} className="w-24" /></label>
          <label className="text-sm">Focus (1–5)<br /><input type="number" min="1" max="5" value={form.focus_level} onChange={set("focus_level")} className="w-24" /></label>
          <Button type="submit">Save session</Button>
        </form>
      </Card>
      <Card title="Recent sessions" className="mt-4">
        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead className="text-ink/50"><tr><th className="pb-2">Date</th><th>Topic</th><th>Minutes</th><th>Focus</th></tr></thead>
            <tbody>
              {rows.slice(0, 12).map((r) => (
                <tr key={r.id} className="border-t border-ink/10">
                  <td className="py-2">{r.date}</td><td>{name(r.topic_id)}</td><td>{r.minutes}</td><td>{r.focus_level}/5</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Card>
    </>
  );
}
