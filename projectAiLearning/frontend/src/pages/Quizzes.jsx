import { useEffect, useState } from "react";
import { LineChart, Line, XAxis, YAxis, Tooltip, Legend, ResponsiveContainer, CartesianGrid } from "recharts";
import { Card, PageTitle, Button } from "../components/ui.jsx";
import { getQuizzes, addQuiz, getTopics, getCourses } from "../api/client.js";

export default function Quizzes() {
  const [topics, setTopics] = useState([]);
  const [courses, setCourses] = useState([]);
  const [quizzes, setQuizzes] = useState([]);
  const [form, setForm] = useState({ topic_id: 1, date: new Date().toISOString().slice(0, 10), score: 7, total: 10 });
  const set = (k) => (e) => setForm({ ...form, [k]: k === "date" ? e.target.value : +e.target.value });

  const load = () => getQuizzes().then(setQuizzes);
  useEffect(() => { getTopics().then(setTopics); getCourses().then(setCourses); load(); }, []);

  const submit = async (e) => { e.preventDefault(); await addQuiz(form); load(); };

  // صف لكل تاريخ، وعمود لكل مادة
  const rows = {};
  quizzes.forEach((q) => {
    const course = courses.find((c) => c.id === topics.find((t) => t.id === q.topic_id)?.course_id);
    if (!course) return;
    rows[q.date] = { ...rows[q.date], date: q.date.slice(5), [course.name]: Math.round((q.score / q.total) * 100) };
  });
  const data = Object.keys(rows).sort().map((k) => rows[k]);

  return (
    <>
      <PageTitle hint="Track how each course is trending">Quizzes</PageTitle>
      <Card title="Add a quiz result">
        <form onSubmit={submit} className="flex flex-wrap items-end gap-3">
          <label className="text-sm">Topic<br />
            <select value={form.topic_id} onChange={set("topic_id")}>
              {topics.map((t) => <option key={t.id} value={t.id}>{t.name}</option>)}
            </select>
          </label>
          <label className="text-sm">Date<br /><input type="date" value={form.date} onChange={set("date")} /></label>
          <label className="text-sm">Score<br /><input type="number" min="0" value={form.score} onChange={set("score")} className="w-20" /></label>
          <label className="text-sm">Out of<br /><input type="number" min="1" value={form.total} onChange={set("total")} className="w-20" /></label>
          <Button type="submit">Save result</Button>
        </form>
      </Card>
      <Card title="Score by course (%)" className="mt-4">
        <div className="h-72">
          <ResponsiveContainer>
            <LineChart data={data}>
              <CartesianGrid stroke="#1B254015" vertical={false} />
              <XAxis dataKey="date" fontSize={12} />
              <YAxis domain={[0, 100]} fontSize={12} />
              <Tooltip /><Legend />
              {courses.map((c) => (
                <Line key={c.id} dataKey={c.name} stroke={c.color} strokeWidth={2.5} connectNulls dot={{ r: 3 }} />
              ))}
            </LineChart>
          </ResponsiveContainer>
        </div>
      </Card>
    </>
  );
}
