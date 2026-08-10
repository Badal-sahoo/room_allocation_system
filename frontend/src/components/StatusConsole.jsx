const statusThemes = {
  idle: "border-white/40 text-slate-600 bg-white/20 shadow-sm",
  loading: "border-indigo-400/40 text-indigo-700 bg-indigo-400/10 shadow-indigo-500/10",
  success: "border-emerald-400/40 text-emerald-700 bg-emerald-400/10 shadow-emerald-500/10",
  warning: "border-amber-400/40 text-amber-700 bg-amber-400/10 shadow-amber-500/10",
  error: "border-rose-400/40 text-rose-700 bg-rose-400/10 shadow-rose-500/10",
};

// Shown across every feature.
const StatusConsole = ({ statusPrompt }) => (
  <div className={`mb-10 flex flex-col gap-1 rounded-[2rem] border p-6 ${statusThemes[statusPrompt.type]} transition-all backdrop-blur-xl`}>
    <div className="flex items-start gap-4">
      <div className="mt-1">
        {statusPrompt.type === "loading" && <span className="material-symbols-outlined animate-spin text-indigo-600">sync</span>}
        {statusPrompt.type === "success" && <span className="material-symbols-outlined text-emerald-500 text-3xl">check_circle</span>}
        {statusPrompt.type === "error" && <span className="material-symbols-outlined text-rose-500 text-3xl">report</span>}
        {statusPrompt.type === "warning" && <span className="material-symbols-outlined text-amber-500 text-3xl">warning</span>}
        {statusPrompt.type === "idle" && <span className="material-symbols-outlined text-indigo-400 text-3xl">info</span>}
      </div>
      <div className="flex-1">
        <h3 className="text-xs font-bold uppercase tracking-widest mb-1">{statusPrompt.title}</h3>
        <p className="text-sm font-semibold opacity-80">{statusPrompt.text}</p>
      </div>
    </div>
    {statusPrompt.details && statusPrompt.details.length > 0 && (
      <div className="mt-5 max-h-48 overflow-y-auto rounded-2xl border border-white/40 bg-white/50 p-4 font-mono text-[11px] leading-relaxed shadow-inner">
        {statusPrompt.details.map((item, idx) => (
          <div key={idx} className="mb-2 last:mb-0 pb-2 border-b border-indigo-100/50 last:border-0">
            {item.row && <span className="font-bold text-rose-600">Row {item.row}: {item.message}</span>}
            {item.course && (
              <span className="font-bold text-indigo-900">
                {item.course} (Sec {item.section}) · Slot {item.slot}
                {item.strength != null && <span className="text-indigo-600 font-semibold"> · {item.strength} seats</span>}
                <span className="text-slate-600 font-normal"> — {item.reason || "unallocated"}</span>
              </span>
            )}
          </div>
        ))}
      </div>
    )}
  </div>
);

export default StatusConsole;
