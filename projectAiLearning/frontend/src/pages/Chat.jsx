import { useState } from "react";
import { Card, PageTitle, Button, Mascot } from "../components/ui.jsx";
import { getWeakTopics, getOverview } from "../api/client.js";

// دلوقتي الردود rule-based. في مرحلة الـ LLM هتبدّل دالة reply() بنداء للـ API.
async function reply(text) {
  const t = text.toLowerCase();
  if (/weak|review|study|plan/.test(t)) {
    const w = (await getWeakTopics()).slice(0, 3);
    return w.length ? `Start with: ${w.map((x) => `${x.topic} (${x.avg_score}%)`).join(", ")}.` : "You're on track. Nothing urgent right now.";
  }
  if (/streak|days/.test(t)) return `You're on a ${(await getOverview()).streak}-day streak.`;
  if (/score|quiz|average/.test(t)) return `Your quiz average is ${(await getOverview()).avg_score}%.`;
  return "I can answer more once the LLM is connected. For now ask about weak topics, your streak, or your quiz average.";
}

export default function Chat() {
  const [msgs, setMsgs] = useState([{ from: "bot", text: "Hi, I'm Studi. What do you want to work on?" }]);
  const [input, setInput] = useState("");

  const send = async (e) => {
    e.preventDefault();
    if (!input.trim()) return;
    const q = input;
    setInput("");
    setMsgs((m) => [...m, { from: "me", text: q }]);
    const a = await reply(q);
    setMsgs((m) => [...m, { from: "bot", text: a }]);
  };

  return (
    <>
      <PageTitle hint="Placeholder for the LLM phase. It already reads your real stats.">Chat with Studi</PageTitle>
      <Card className="mx-auto max-w-2xl">
        <div className="mb-4 flex h-80 flex-col gap-2 overflow-y-auto">
          {msgs.map((m, i) => (
            <div key={i} className={`flex items-end gap-2 ${m.from === "me" ? "justify-end" : ""}`}>
              {m.from === "bot" && <Mascot className="h-10 w-9 shrink-0" />}
              <p className={`max-w-[80%] rounded-2xl px-3 py-2 text-sm ${m.from === "me" ? "bg-brand text-white" : "bg-white"}`}>{m.text}</p>
            </div>
          ))}
        </div>
        <form onSubmit={send} className="flex gap-2">
          <input value={input} onChange={(e) => setInput(e.target.value)} placeholder="Ask about your weak topics…" className="flex-1" />
          <Button type="submit">Send</Button>
        </form>
      </Card>
    </>
  );
}
