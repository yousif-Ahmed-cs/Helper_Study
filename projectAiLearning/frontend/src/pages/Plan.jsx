import { useEffect, useState } from "react";
import { PageTitle } from "../components/ui.jsx";
import { getStudyPlan } from "../api/client.js";

export default function Plan() {
  const [plan, setPlan] = useState([]);
  useEffect(() => { getStudyPlan().then(setPlan); }, []);

  return (
    <>
      <PageTitle hint="Built from your weakest topics. Today it's rule-based; later the model decides.">This week's plan</PageTitle>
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
