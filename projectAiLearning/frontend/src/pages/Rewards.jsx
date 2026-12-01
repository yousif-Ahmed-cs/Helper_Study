import { useEffect, useState } from "react";
import { Flame, Zap, Clock, Crown, Target, Star, Brain, Trophy, Lock } from "lucide-react";
import { Card, PageTitle } from "../components/ui.jsx";
import { getOverview } from "../api/client.js";

const ICONS = { Flame, Zap, Clock, Crown, Target, Star, Brain, Trophy };

export default function Rewards() {
  const [o, setO] = useState(null);
  useEffect(() => { getOverview().then(setO); }, []);
  if (!o) return null;

  return (
    <>
      <PageTitle hint="You earn XP for every minute you study and every quiz you log">Rewards</PageTitle>
      <Card className="mb-4">
        <div className="flex items-center justify-between">
          <div><div className="text-sm text-ink/60">Level</div><div className="text-4xl font-bold text-brand">{o.level}</div></div>
          <div className="text-right"><div className="text-sm text-ink/60">Coins</div><div className="text-4xl font-bold text-brand">{o.coins}</div></div>
        </div>
        <div className="mt-3 h-2.5 rounded-full bg-white"><div className="h-2.5 rounded-full bg-brand" style={{ width: `${o.level_pct}%` }} /></div>
      </Card>
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        {o.badges.map((b) => {
          const Icon = b.earned ? ICONS[b.icon] : Lock;
          return (
            <Card key={b.id} className={b.earned ? "" : "opacity-60"}>
              <div className={`mb-3 grid h-12 w-12 place-items-center rounded-2xl ${b.earned ? "bg-hl text-ink" : "bg-white text-ink/40"}`}><Icon size={22} /></div>
              <h3 className="font-semibold">{b.title}</h3>
              <p className="text-xs text-ink/60">{b.desc}</p>
              <div className="mt-3 h-1.5 rounded-full bg-white"><div className="h-1.5 rounded-full bg-brand" style={{ width: `${Math.min(100, (b.value / b.goal) * 100)}%` }} /></div>
              <p className="mt-1 text-xs text-ink/60">{Math.min(b.value, b.goal)} / {b.goal}</p>
            </Card>
          );
        })}
      </div>
    </>
  );
}
