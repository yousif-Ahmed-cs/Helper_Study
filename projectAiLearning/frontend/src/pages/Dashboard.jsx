import { useEffect, useState } from "react";
import { AreaChart, Area, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from "recharts";
import { Flame, Coins, Medal, ListChecks, BookOpen, ClipboardCheck, CalendarDays, RefreshCw } from "lucide-react";
import { Card, Button, Tabs, Gauge, Ring, Mascot } from "../components/ui.jsx";
import { getOverview, getConsistency, getStudyPlan, getWeakTopics } from "../api/client.js";

const TIPS = [
  "Short sessions with breaks beat one long cram. Try 25 minutes on, 5 off.",
  "Test yourself before you re-read. Recalling is what makes it stick.",
  "Review the topic you like least first, while your energy is high.",
  "Sleep is part of studying. Your brain files what you learned overnight.",
  "Put your phone in another room. Even a silent phone pulls your attention.",
  "Explain a topic out loud like you're teaching a friend. Gaps show up fast.",
];
const PASTELS = [
  ["bg-pink-50", "bg-pink-200 text-pink-700"], ["bg-emerald-50", "bg-emerald-200 text-emerald-700"],
  ["bg-amber-50", "bg-amber-200 text-amber-700"], ["bg-slate-100", "bg-slate-300 text-slate-700"],
];
const fmt = (m) => {
  const h = Math.floor(m / 60) % 24, mm = String(m % 60).padStart(2, "0");
  return `${((h + 11) % 12) + 1}:${mm} ${h >= 12 ? "PM" : "AM"}`;
};

function Mini({ label, children }) {
  return (
    <div className="rounded-xl border border-ink/10 bg-white px-4 py-3">
      <div className="text-xs text-ink/60">{label}</div>
      <div className="mt-1 font-semibold">{children}</div>
    </div>
  );
}

function Tile({ icon: Icon, label, value }) {
  return (
    <div className="rounded-3xl bg-lav p-4">
      <div className="flex items-center gap-2 text-sm text-ink/70"><Icon size={16} className="text-brand" />{label}</div>
      <div className="mt-3 text-right text-3xl font-bold text-brand">{value}</div>
    </div>
  );
}

export default function Dashboard({ go }) {
  const [o, setO] = useState(null);
  const [plan, setPlan] = useState([]);
  const [weak, setWeak] = useState([]);
  const [range, setRange] = useState("Week");
  const [chart, setChart] = useState([]);
  const [tip, setTip] = useState(new Date().getDate() % TIPS.length);

  useEffect(() => {
    getOverview().then(setO);
    getStudyPlan().then(setPlan);
    getWeakTopics().then(setWeak);
  }, []);
  useEffect(() => { getConsistency(range).then(setChart); }, [range]);

  if (!o) return <p className="text-ink/50">Loading…</p>;

  const mood = o.streak >= 3 && o.avg_score >= 60 ? "Happy" : o.streak >= 1 ? "Focused" : "Sleepy";
  const todayItems = plan[(new Date().getDay() + 6) % 7]?.items ?? [];
  let cursor = 16 * 60;
  const slots = todayItems.map((it) => { const s = cursor; cursor += it.minutes + 10; return { ...it, time: `${fmt(s)} - ${fmt(s + it.minutes)}` }; });
  const date = new Date().toLocaleDateString("en-GB", { day: "numeric", month: "long", year: "numeric" });

  return (
    <div className="grid gap-8 xl:grid-cols-[1fr_340px]">
      {/* ── العمود الرئيسي ── */}
      <div className="min-w-0 space-y-8">
        <div className="relative mt-10 rounded-3xl bg-lav p-6 pr-40 sm:p-8 sm:pr-56">
          <h2 className="text-3xl font-bold sm:text-4xl">Welcome back</h2>
          <p className="mt-2 text-ink/80">I'm Studi, ready to learn and have fun?</p>
          <Button className="mt-5" onClick={() => go("plan")}>Generate a new study plan</Button>
          <Mascot mood={mood} className="absolute -top-10 right-2 h-48 sm:right-10 sm:h-56" />
        </div>

        <section>
          <h3 className="mb-3 text-lg font-semibold">Study streak</h3>
          <div className="grid gap-3 sm:grid-cols-3">
            <Mini label="Consecutive days"><span className="flex items-center gap-1">{o.streak} <Flame size={16} className="text-orange-500" /></span></Mini>
            <Mini label="Studi's mood">{mood}</Mini>
            <Mini label="Weekly goal">{o.week_sessions}/5 sessions</Mini>
          </div>
        </section>

        <section>
          <h3 className="mb-3 text-lg font-semibold">Productivity scorecard</h3>
          <div className="grid gap-3 sm:grid-cols-3">
            <div className="rounded-xl border border-ink/10 bg-white p-4 text-center">
              <div className="mb-2 font-semibold">Study hours</div>
              <Gauge value={o.week_hours} max={20}>{o.week_hours}</Gauge>
              <div className="mt-2 text-sm font-medium">{o.week_hours >= 15 ? "Great job!" : "Keep going!"}</div>
              <div className="text-xs text-ink/60">Goal: 20 hours this week</div>
            </div>
            <div className="rounded-xl border border-ink/10 bg-white p-4 text-center">
              <div className="mb-2 font-semibold">Today's sessions</div>
              <Ring value={o.today_minutes} max={120} size={96} stroke={11}>{String(o.today_sessions).padStart(2, "0")}</Ring>
              <div className="mt-2 text-sm font-medium">{o.today_minutes} min focused</div>
              <button onClick={() => go("focus")} className="mt-1 rounded bg-lav px-3 py-0.5 text-xs font-medium text-brand">Start timer</button>
            </div>
            <div className="rounded-xl border border-ink/10 bg-white p-4 text-center">
              <div className="mb-2 font-semibold">Rating</div>
              <Gauge value={o.avg_score} max={100} color="#4F6BFF">{o.avg_score}%</Gauge>
              <div className="mt-2 text-sm font-medium">Brainpower</div>
              <button onClick={() => go("quizzes")} className="mt-1 rounded bg-lav px-3 py-0.5 text-xs font-medium text-brand">Details</button>
            </div>
          </div>
        </section>

        <section>
          <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
            <h3 className="text-lg font-semibold">Active study plan</h3>
            <span className="flex items-center gap-2 text-sm text-brand"><CalendarDays size={18} /> Today, {date}</span>
            <button onClick={() => go("plan")} className="text-sm text-brand underline">View all</button>
          </div>
          <div className="grid gap-3 sm:grid-cols-2">
            {slots.map((s, i) => {
              const [bg, ic] = PASTELS[i % 4];
              const Icon = i % 2 ? ClipboardCheck : BookOpen;
              return (
                <div key={i} className={`flex items-center gap-3 rounded-2xl p-3 ${bg}`}>
                  <div className={`grid h-11 w-11 place-items-center rounded-xl ${ic}`}><Icon size={20} /></div>
                  <div>
                    <div className="text-sm font-medium">{i % 2 ? "Quiz" : "Review"} - {s.topic}</div>
                    <div className="text-xs text-ink/50">{s.time}</div>
                  </div>
                </div>
              );
            })}
            {slots.length === 0 && <p className="text-sm text-ink/60">Nothing planned for today. Log a quiz to get new suggestions.</p>}
          </div>
        </section>
      </div>

      {/* ── اللوحة اليمين ── */}
      <aside className="space-y-8">
        <section>
          <h3 className="mb-3 text-lg font-semibold">Rewards and milestones</h3>
          <div className="grid grid-cols-2 gap-3">
            <div className="col-span-2 rounded-3xl bg-lav p-4">
              <div className="flex items-baseline justify-between">
                <span className="text-sm text-ink/70">Level</span><span className="text-3xl font-bold text-brand">{o.level}</span>
              </div>
              <div className="mt-2 h-2 rounded-full bg-white"><div className="h-2 rounded-full bg-brand" style={{ width: `${o.level_pct}%` }} /></div>
              <div className="mt-1 text-xs text-ink/60">{Math.round(o.level_pct * 10)} / 1000 XP to level {o.level + 1}</div>
            </div>
            <Tile icon={Coins} label="Coins earned" value={o.coins} />
            <Tile icon={Medal} label="Badges earned" value={o.badges.filter((b) => b.earned).length} />
            <Tile icon={ListChecks} label="Topics to review" value={weak.length} />
            <button onClick={() => go("rewards")} className="rounded-3xl bg-brand p-4 text-left text-sm font-medium text-white">View all rewards</button>
          </div>
        </section>

        <Card title="Studi's study tips" action={<button aria-label="Next tip" onClick={() => setTip((tip + 1) % TIPS.length)}><RefreshCw size={16} className="text-brand" /></button>}>
          <p className="rounded-xl bg-white p-3 text-sm">{TIPS[tip]}</p>
        </Card>

        <section>
          <div className="mb-3 flex items-center justify-between">
            <h3 className="text-lg font-semibold">Study consistency</h3>
            <Tabs options={["Week", "Month"]} value={range} onChange={setRange} />
          </div>
          <div className="h-56 rounded-xl border border-ink/10 bg-white p-2">
            <ResponsiveContainer>
              <AreaChart data={chart}>
                <defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stopColor="#7B5CFA" stopOpacity=".35" /><stop offset="100%" stopColor="#7B5CFA" stopOpacity="0" /></linearGradient></defs>
                <CartesianGrid stroke="#1E125912" />
                <XAxis dataKey="label" fontSize={11} interval={range === "Month" ? 4 : 0} />
                <YAxis fontSize={11} unit="h" />
                <Tooltip formatter={(v) => [`${v} h`, "Studied"]} />
                <Area type="monotone" dataKey="hours" stroke="#7B5CFA" strokeWidth={2} fill="url(#g)" />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </section>
      </aside>
    </div>
  );
}
