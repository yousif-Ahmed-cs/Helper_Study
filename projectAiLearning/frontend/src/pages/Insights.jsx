import { useEffect, useState } from "react";
import { Card, PageTitle } from "../components/ui.jsx";
import { getWeakTopics } from "../api/client.js";

export default function Insights() {
  const [items, setItems] = useState(null);
  useEffect(() => { getWeakTopics().then(setItems); }, []);

  return (
    <>
      <PageTitle hint="Topics to review next, ranked by how likely you are to struggle">Insights</PageTitle>
      {items?.length === 0 && <Card>You're on track. Log a new quiz to refresh this list.</Card>}
      <div className="grid gap-4 md:grid-cols-2">
        {(items ?? []).map((it) => (
          <Card key={it.topic}>
            <div className="flex items-start justify-between gap-3">
              <div>
                <h3 className="text-lg font-semibold">{it.topic}</h3>
                <p className="text-sm text-ink/60">{it.course}</p>
              </div>
              <span className="rounded-full px-2.5 py-1 text-xs font-bold text-white" style={{ background: it.color }}>
                {it.weakness_score}% sure
              </span>
            </div>
            <div className="mt-4 h-2 rounded-full bg-ink/10">
              <div className="h-2 rounded-full bg-coral" style={{ width: `${it.weakness_score}%` }} />
            </div>
            <p className="mt-3 text-sm">
              Average score {it.avg_score}% · last reviewed {it.days_since_review} days ago
            </p>
          </Card>
        ))}
      </div>
    </>
  );
}
