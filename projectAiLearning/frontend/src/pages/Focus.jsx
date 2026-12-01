import { useEffect, useState } from "react";
import { Card, PageTitle, Button, Ring } from "../components/ui.jsx";
import { getTopics, addSession } from "../api/client.js";

export default function Focus() {
  const [topics, setTopics] = useState([]);
  const [topic, setTopic] = useState(1);
  const [mins, setMins] = useState(25);
  const [left, setLeft] = useState(25 * 60);
  const [run, setRun] = useState(false);
  const [saved, setSaved] = useState(null);

  useEffect(() => { getTopics().then(setTopics); }, []);
  useEffect(() => {
    if (!run) return;
    const id = setInterval(() => setLeft((l) => l - 1), 1000);
    return () => clearInterval(id);
  }, [run]);

  const save = async (m) => {
    if (m < 1) return;
    await addSession({ topic_id: topic, date: new Date().toISOString().slice(0, 10), minutes: m, focus_level: 4 });
    setSaved(m); setRun(false); setLeft(mins * 60);
  };
  useEffect(() => { if (run && left <= 0) save(mins); }, [left]);

  const pick = (m) => { setMins(m); setLeft(m * 60); setRun(false); setSaved(null); };
  const mm = String(Math.floor(left / 60)).padStart(2, "0"), ss = String(left % 60).padStart(2, "0");
  const elapsed = Math.floor((mins * 60 - left) / 60);

  return (
    <>
      <PageTitle hint="Pick a topic, start the timer, and the session is logged for you">Focus timer</PageTitle>
      <Card className="mx-auto max-w-lg text-center">
        <div className="mb-5 flex flex-wrap justify-center gap-3">
          <select value={topic} onChange={(e) => setTopic(+e.target.value)} disabled={run}>
            {topics.map((t) => <option key={t.id} value={t.id}>{t.name}</option>)}
          </select>
          {[15, 25, 45].map((m) => (
            <button key={m} onClick={() => pick(m)} disabled={run}
              className={`rounded-lg px-3 py-2 text-sm font-medium ${mins === m ? "bg-ink text-white" : "bg-white"}`}>{m} min</button>
          ))}
        </div>
        <Ring value={mins * 60 - left} max={mins * 60} size={220} stroke={16} color="#7B5CFA">
          <span className="text-5xl">{mm}:{ss}</span>
        </Ring>
        <div className="mt-6 flex justify-center gap-3">
          <Button onClick={() => { setRun(!run); setSaved(null); }}>{run ? "Pause" : left < mins * 60 ? "Resume" : "Start"}</Button>
          <button onClick={() => save(elapsed)} disabled={elapsed < 1} className="rounded-lg bg-white px-4 py-2 text-sm font-medium disabled:opacity-40">Stop and save</button>
        </div>
        {saved && <p className="mt-4 text-sm font-medium text-mint">Saved {saved} minutes to your study log.</p>}
      </Card>
    </>
  );
}
