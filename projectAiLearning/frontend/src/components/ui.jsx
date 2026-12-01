export function Card({ title, children, className = "", action }) {
  return (
    <section className={`rounded-3xl bg-lav p-5 ${className}`}>
      {(title || action) && (
        <div className="mb-4 flex items-center justify-between">
          {title && <h3 className="text-lg font-semibold">{title}</h3>}
          {action}
        </div>
      )}
      {children}
    </section>
  );
}

export function PageTitle({ children, hint }) {
  return (
    <header className="mb-6">
      <h2 className="text-3xl font-bold">{children}</h2>
      {hint && <p className="mt-1 text-sm text-ink/60">{hint}</p>}
    </header>
  );
}

export const Button = ({ className = "", ...p }) => (
  <button
    {...p}
    className={`rounded-lg bg-brand px-4 py-2 text-sm font-medium text-white transition hover:bg-brand/85 focus-visible:ring-2 focus-visible:ring-hl disabled:opacity-50 ${className}`}
  />
);

export function Tabs({ options, value, onChange }) {
  return (
    <div className="flex gap-3 text-sm">
      {options.map((o) => (
        <button key={o} onClick={() => onChange(o)} className={value === o ? "font-semibold text-brand" : "text-ink/40"}>
          {o}
        </button>
      ))}
    </div>
  );
}

// نص دائري/نصف دائري بسيط
export function Gauge({ value, max, color = "#7B5CFA", children }) {
  const pct = Math.min(1, value / max);
  return (
    <div className="relative mx-auto h-[70px] w-[120px]">
      <svg viewBox="0 0 120 66" className="h-full w-full">
        <path d="M10 60 A50 50 0 0 1 110 60" fill="none" stroke="#1E125914" strokeWidth="12" strokeLinecap="round" />
        <path d="M10 60 A50 50 0 0 1 110 60" fill="none" stroke={color} strokeWidth="12" strokeLinecap="round" strokeDasharray={`${pct * 157} 157`} />
      </svg>
      <div className="absolute inset-x-0 bottom-0 text-center text-xl font-bold">{children}</div>
    </div>
  );
}

export function Ring({ value, max, size = 110, stroke = 12, color = "#FFB800", children }) {
  const r = (size - stroke) / 2, c = 2 * Math.PI * r, pct = Math.min(1, value / max);
  return (
    <div className="relative mx-auto" style={{ width: size, height: size }}>
      <svg width={size} height={size} className="-rotate-90">
        <circle cx={size / 2} cy={size / 2} r={r} fill="none" stroke="#1E125914" strokeWidth={stroke} />
        <circle cx={size / 2} cy={size / 2} r={r} fill="none" stroke={color} strokeWidth={stroke} strokeLinecap="round" strokeDasharray={`${pct * c} ${c}`} />
      </svg>
      <div className="absolute inset-0 grid place-items-center text-2xl font-bold">{children}</div>
    </div>
  );
}

// الشخصية (Studi) — الـ mood بيتغير حسب أدائك
export function Mascot({ mood = "Happy", className = "" }) {
  return (
    <svg viewBox="0 0 140 160" className={className} aria-label={`Studi is ${mood}`}>
      <ellipse cx="70" cy="150" rx="38" ry="7" fill="#7B5CFA33" />
      <ellipse cx="70" cy="100" rx="42" ry="46" fill="#7B5CFA" />
      <ellipse cx="70" cy="112" rx="26" ry="30" fill="#B9A8FF" />
      <path d="M28 96 q-12 14 -2 30 M112 96 q12 14 2 30" stroke="#5B3FD6" strokeWidth="9" strokeLinecap="round" fill="none" />
      <circle cx="52" cy="82" r="14" fill="#fff" /><circle cx="88" cy="82" r="14" fill="#fff" />
      <circle cx={mood === "Sleepy" ? 52 : 54} cy={mood === "Sleepy" ? 86 : 83} r="6" fill="#1E1259" />
      <circle cx={mood === "Sleepy" ? 88 : 90} cy={mood === "Sleepy" ? 86 : 83} r="6" fill="#1E1259" />
      {mood === "Sleepy" && <><rect x="38" y="66" width="28" height="15" fill="#7B5CFA" /><rect x="74" y="66" width="28" height="15" fill="#7B5CFA" /></>}
      {mood === "Focused" && <path d="M40 66 l22 6 M100 66 l-22 6" stroke="#1E1259" strokeWidth="4" strokeLinecap="round" />}
      {mood === "Happy" && <><circle cx="40" cy="98" r="6" fill="#FF8FA3" opacity=".7" /><circle cx="100" cy="98" r="6" fill="#FF8FA3" opacity=".7" /></>}
      <path d="M62 94 L78 94 L70 106 Z" fill="#FFD84D" />
      <path d="M26 58 L70 38 L114 58 L70 76 Z" fill="#1E1259" />
      <path d="M44 66 v14 q26 12 52 0 v-14" fill="#2D1B86" />
      <path d="M110 60 v22" stroke="#FFD84D" strokeWidth="3" /><circle cx="110" cy="86" r="4" fill="#FFD84D" />
    </svg>
  );
}
