// ─────────────────────────────────────────────────────────────
// ملف الـ API الوحيد. دلوقتي بيرجّع بيانات تجريبية (mock).
// لما الـ backend يجهز: غيّر USE_MOCK لـ false وكمّل بنفس الشكل.
// ─────────────────────────────────────────────────────────────
const USE_MOCK = false;
const BASE = "http://localhost:8000";

async function http(path, options) {
  const res = await fetch(BASE + path, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!res.ok) throw new Error(`Request failed: ${res.status}`);
  return res.json();
}

// ── بيانات تجريبية ثابتة (seeded) ──
const courses = [
  { id: 1, name: "Data Structures", color: "#2BB594" },
  { id: 2, name: "Databases", color: "#5B7CFA" },
  { id: 3, name: "Operating Systems", color: "#E5604D" },
  { id: 4, name: "Linear Algebra", color: "#B07CF0" },
];
const topics = [
  { id: 1, course_id: 1, name: "Trees" }, { id: 2, course_id: 1, name: "Graphs" },
  { id: 3, course_id: 2, name: "Normalization" }, { id: 4, course_id: 2, name: "SQL Joins" },
  { id: 5, course_id: 3, name: "Scheduling" }, { id: 6, course_id: 3, name: "Deadlocks" },
  { id: 7, course_id: 4, name: "Eigenvalues" }, { id: 8, course_id: 4, name: "Matrix Rank" },
];

let seed = 7;
const rnd = () => ((seed = (seed * 9301 + 49297) % 233280) / 233280);
const daysAgo = (n) => {
  const d = new Date(); d.setDate(d.getDate() - n);
  return d.toISOString().slice(0, 10);
};

let sessions = [];
for (let i = 83; i >= 0; i--) {
  if (rnd() < 0.3 && i > 2) continue;
  const t = topics[Math.floor(rnd() * topics.length)];
  sessions.push({
    id: sessions.length + 1, topic_id: t.id, date: daysAgo(i),
    minutes: 30 + Math.floor(rnd() * 120), focus_level: 1 + Math.floor(rnd() * 5),
  });
}

let quizzes = [];
for (let i = 0; i < 20; i++) {
  const t = topics[i % topics.length];
  const base = [0.82, 0.7, 0.55, 0.62, 0.45, 0.58, 0.75, 0.5][t.id - 1];
  const score = Math.max(2, Math.min(10, Math.round((base + (i / 20) * 0.15 + (rnd() - 0.5) * 0.2) * 10)));
  quizzes.push({ id: i + 1, topic_id: t.id, date: daysAgo(80 - i * 4), score, total: 10 });
}

const wait = (v) => new Promise((r) => setTimeout(() => r(v), 120));

// ── Courses / Topics ──
export const getCourses = () => (USE_MOCK ? wait(courses) : http("/courses"));
export const getTopics = () => (USE_MOCK ? wait(topics) : http("/topics"));

// ── Sessions ──
export const getSessions = () => (USE_MOCK ? wait([...sessions].reverse()) : http("/sessions"));
export const addSession = (s) => {
  if (!USE_MOCK) return http("/sessions", { method: "POST", body: JSON.stringify(s) });
  const row = { ...s, id: sessions.length + 1 };
  sessions.push(row);
  return wait(row);
};

// ── Quizzes ──
export const getQuizzes = () => (USE_MOCK ? wait([...quizzes]) : http("/quizzes"));
export const addQuiz = (q) => {
  if (!USE_MOCK) return http("/quizzes", { method: "POST", body: JSON.stringify(q) });
  const row = { ...q, id: quizzes.length + 1 };
  quizzes.push(row);
  return wait(row);
};

// ── Stats ──
export function getSummary() {
  if (!USE_MOCK) return http("/stats/summary");
  const hours = sessions.reduce((a, s) => a + s.minutes, 0) / 60;
  const avg = quizzes.reduce((a, q) => a + q.score / q.total, 0) / quizzes.length;
  const dates = new Set(sessions.map((s) => s.date));
  let streak = 0;
  for (let i = 0; dates.has(daysAgo(i)); i++) streak++;
  return wait({ hours: Math.round(hours), avg_score: Math.round(avg * 100), streak });
}

// ── Insights (rule-based دلوقتي، وبعدين ML من غير ما الشكل يتغير) ──
export function getWeakTopics() {
  if (!USE_MOCK) return http("/insights/weak-topics");
  const out = topics.map((t) => {
    const qs = quizzes.filter((q) => q.topic_id === t.id);
    const avg = qs.reduce((a, q) => a + q.score / q.total, 0) / (qs.length || 1);
    const last = sessions.filter((s) => s.topic_id === t.id).map((s) => s.date).sort().pop();
    const gap = last ? Math.round((Date.now() - new Date(last)) / 864e5) : 99;
    const course = courses.find((c) => c.id === t.course_id);
    return {
      topic: t.name, course: course.name, color: course.color,
      avg_score: Math.round(avg * 100), days_since_review: gap,
      weakness_score: Math.min(95, Math.round((1 - avg) * 100 + gap * 2)),
    };
  });
  return wait(out.filter((o) => o.avg_score < 65 || o.days_since_review > 7).sort((a, b) => b.weakness_score - a.weakness_score));
}

export async function getStudyPlan() {
  if (!USE_MOCK) return http("/insights/study-plan");
  const weak = await getWeakTopics();
  const days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"];
  return days.map((day, i) => ({
    day,
    items: weak.length
      ? [0, 1].map((k) => weak[(i * 2 + k) % weak.length]).map((w, k) => ({
          topic: w.topic, color: w.color, minutes: k === 0 ? 60 : 40,
        }))
      : [],
  }));
}

// ── Overview + Rewards (بيتحسبوا من الجلسات والكويزات) ──
export function getOverview() {
  if (!USE_MOCK) return http("/stats/overview");
  const dates = new Set(sessions.map((s) => s.date));
  let streak = 0;
  for (let i = 0; dates.has(daysAgo(i)); i++) streak++;
  const last7 = new Set([...Array(7)].map((_, i) => daysAgo(i)));
  const week = sessions.filter((s) => last7.has(s.date));
  const today = sessions.filter((s) => s.date === daysAgo(0));
  const totalMin = sessions.reduce((a, s) => a + s.minutes, 0);
  const avg = Math.round((quizzes.reduce((a, q) => a + q.score / q.total, 0) / quizzes.length) * 100);
  const xp = totalMin + quizzes.length * 20;
  const level = Math.floor(xp / 1000) + 1;
  const perfect = quizzes.filter((q) => q.score === q.total).length;
  const badges = [
    ["streak3", "On a roll", "Study 3 days in a row", "Flame", streak, 3],
    ["streak7", "Week warrior", "Study 7 days in a row", "Zap", streak, 7],
    ["hours10", "10 hours in", "Study for 10 hours total", "Clock", totalMin / 60, 10],
    ["hours50", "50-hour club", "Study for 50 hours total", "Crown", totalMin / 60, 50],
    ["quiz10", "Quiz regular", "Log 10 quizzes", "Target", quizzes.length, 10],
    ["perfect", "Perfect score", "Get full marks on a quiz", "Star", perfect, 1],
    ["brain75", "Big brain", "Reach a 75% quiz average", "Brain", avg, 75],
    ["lvl5", "Level 5", "Reach level 5", "Trophy", level, 5],
  ].map(([id, title, desc, icon, value, goal]) => ({
    id, title, desc, icon, goal, value: Math.round(value), earned: value >= goal,
  }));
  return wait({
    streak, avg_score: avg, xp, level, level_pct: (xp % 1000) / 10, coins: Math.floor(xp / 50),
    week_hours: Math.round((week.reduce((a, s) => a + s.minutes, 0) / 60) * 10) / 10,
    week_sessions: week.length, today_minutes: today.reduce((a, s) => a + s.minutes, 0),
    today_sessions: today.length, badges,
  });
}

export function getConsistency(range = "Week") {
  if (!USE_MOCK) return http(`/stats/consistency?range=${range.toLowerCase()}`);
  const n = range === "Week" ? 7 : 30;
  const rows = [];
  for (let i = n - 1; i >= 0; i--) {
    const key = daysAgo(i);
    const min = sessions.filter((s) => s.date === key).reduce((a, s) => a + s.minutes, 0);
    const d = new Date(key);
    rows.push({
      label: range === "Week" ? d.toLocaleDateString("en", { weekday: "short" }) : key.slice(5),
      hours: Math.round((min / 60) * 10) / 10,
    });
  }
  return wait(rows);
}
