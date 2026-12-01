import { useState } from "react";
import { LayoutDashboard, ListChecks, BookOpen, ClipboardCheck, Lightbulb, Timer, Trophy, MessageCircle } from "lucide-react";
import Dashboard from "./pages/Dashboard.jsx";
import StudyLog from "./pages/StudyLog.jsx";
import Quizzes from "./pages/Quizzes.jsx";
import Plan from "./pages/Plan.jsx";
import Insights from "./pages/Insights.jsx";
import Focus from "./pages/Focus.jsx";
import Rewards from "./pages/Rewards.jsx";
import Chat from "./pages/Chat.jsx";
import { Mascot } from "./components/ui.jsx";

const PAGES = [
  { id: "dashboard", label: "Dashboard", icon: LayoutDashboard, view: Dashboard },
  { id: "plan", label: "Study plans", icon: ListChecks, view: Plan },
  { id: "log", label: "Study log", icon: BookOpen, view: StudyLog },
  { id: "quizzes", label: "Quizzes", icon: ClipboardCheck, view: Quizzes },
  { id: "insights", label: "Insights", icon: Lightbulb, view: Insights },
  { id: "focus", label: "Focus timer", icon: Timer, view: Focus },
  { id: "rewards", label: "Rewards", icon: Trophy, view: Rewards },
  { id: "chat", label: "Chat with Studi", icon: MessageCircle, view: Chat },
];

export default function App() {
  const [page, setPage] = useState("dashboard");
  const Current = PAGES.find((p) => p.id === page).view;

  return (
    <div className="min-h-screen md:flex">
      <aside className="flex flex-col bg-ink px-4 py-6 text-white md:sticky md:top-0 md:h-screen md:w-64 md:shrink-0">
        <h1 className="mb-6 px-3 text-2xl font-bold">Smart Study <span className="text-hl">AI</span></h1>
        <nav className="flex gap-1 overflow-x-auto md:flex-col">
          {PAGES.map(({ id, label, icon: Icon }) => (
            <button
              key={id}
              onClick={() => setPage(id)}
              className={`flex items-center gap-3 whitespace-nowrap rounded-xl px-3 py-2.5 text-sm transition focus-visible:ring-2 focus-visible:ring-hl ${
                page === id ? "font-semibold text-hl" : "text-white/80 hover:bg-white/10"
              }`}
            >
              <Icon size={18} /> {label}
              {page === id && <span className="ml-auto hidden h-1.5 w-1.5 rounded-full bg-hl md:block" />}
            </button>
          ))}
        </nav>
        <div className="mt-auto hidden items-end gap-2 md:flex">
          <Mascot mood="Focused" className="h-28" />
          <p className="mb-6 rounded-2xl rounded-bl-none bg-brand p-2 text-[11px] leading-snug">Keep studying, or I'm telling your brain you gave up.</p>
        </div>
      </aside>
      <main className="min-w-0 flex-1 p-5 md:p-8">
        <Current go={setPage} />
      </main>
    </div>
  );
}
