import { DAY_ORDER, CATEGORIES } from "./constants";

// ── One sequence's timetable grid (sequence = "TP" or "PT") ─────────────────
// Rows = Mon–Fri, each split into Theory / Practical (+ Tutorial where present).
// Columns = periods with a lunch break after period 4. In edit mode you can add
// or remove slots per cell (dropdown is filtered to the row's category).
const TpPtGrid = ({ title, data, sequence, editMode, slots = [], onAddSlot, onDeleteSlot }) => {
  if (!data) return null;
  const { periods, rows } = data;

  const cellMap = {};
  for (const r of rows) {
    const key = `${r.day}__${r.period}`;
    (cellMap[key] ||= []).push(r);
  }

  const columns = [];
  periods.forEach((p, i) => {
    columns.push({ kind: "period", period: p });
    const next = periods[i + 1];
    if (p.before_lunch && next && !next.before_lunch) columns.push({ kind: "lunch" });
  });

  const dayHas = (day, cat) => rows.some((r) => r.day === day && r.tp_pt === sequence && cat.keep(r));
  const rowsForDay = (day) =>
    CATEGORIES.filter((c) => c.label === "Theory" || c.label === "Practical" || dayHas(day, c));

  return (
    <div className="glass-card mb-8 overflow-hidden rounded-[2rem]">
      <div className="flex items-center justify-between border-b border-white/30 bg-white/20 px-8 py-5">
        <div className="flex items-center gap-4">
          <h2 className="text-lg font-bold text-slate-900">{title}</h2>
          <span className={`px-3 py-1 text-[10px] font-bold uppercase tracking-widest rounded-full border ${sequence === "TP" ? "bg-emerald-500/10 text-emerald-700 border-emerald-500/20" : "bg-amber-500/10 text-amber-700 border-amber-500/20"}`}>
            {sequence} Seq
          </span>
        </div>
      </div>
      <div className="overflow-x-auto">
        <table className="w-full border-collapse">
          <thead>
            <tr>
              <th colSpan={2} className="sticky left-0 z-20 border-r border-white/20 bg-white/40 px-6 py-4 text-left text-[11px] font-bold uppercase tracking-widest text-indigo-900/60 backdrop-blur-xl">
                Day / Category
              </th>
              {columns.map((c, idx) =>
                c.kind === "lunch" ? (
                  <th key={idx} className="w-10 border-x border-white/20 bg-slate-900/10 px-2 py-4">
                    <div className="[writing-mode:vertical-lr] rotate-180 text-[10px] font-bold text-slate-500 tracking-tighter opacity-50">LUNCH</div>
                  </th>
                ) : (
                  <th key={idx} className="border-r border-white/10 bg-white/30 px-4 py-4 text-center min-w-[140px]">
                    <div className="text-xs font-bold text-slate-800">P{c.period.number}</div>
                    <div className="text-[9px] text-slate-500 font-medium opacity-70">{c.period.start} – {c.period.end}</div>
                  </th>
                )
              )}
            </tr>
          </thead>
          <tbody className="text-slate-800">
            {DAY_ORDER.map((day) => {
              const groups = rowsForDay(day);
              return groups.map((kind, ki) => (
                <tr key={`${day}-${kind.label}`} className="group hover:bg-white/30 transition-all border-b border-white/10 last:border-0">
                  {ki === 0 && (
                    <td
                      rowSpan={groups.length}
                      className="sticky left-0 z-10 border-r border-white/20 bg-white/40 px-6 py-4 align-top font-bold text-indigo-900 text-sm backdrop-blur-xl"
                    >
                      {day}
                    </td>
                  )}
                  <td className="border-r border-white/10 bg-white/10 px-4 py-4 align-top text-[9px] font-bold uppercase tracking-widest text-slate-400">
                    {kind.label}
                  </td>
                  {columns.map((c, idx) => {
                    if (c.kind === "lunch") {
                      return <td key={idx} className="border-x border-white/5 bg-slate-900/5" />;
                    }
                    const items = (cellMap[`${day}__${c.period.number}`] || []).filter(
                      (it) => it.tp_pt === sequence && kind.keep(it)
                    );
                    const present = items.map((it) => it.slot);
                    // Only slots of this row's category (theory row -> theory slots, etc.)
                    const options = editMode
                      ? slots.filter((s) => kind.matchType(s.slot_type) && !present.includes(s.slot_code))
                      : [];
                    return (
                      <td key={idx} className="border-r border-white/10 p-2 align-top">
                        <div className="flex flex-wrap gap-2">
                          {items.map((it) => (
                            <span
                              key={it.slot}
                              title={`${it.type} · ${it.tp_pt}`}
                              className="inline-flex items-center rounded-lg bg-white/60 border border-white/80 px-2.5 py-1.5 text-xs font-bold text-indigo-900 shadow-sm transition-all hover:scale-105"
                            >
                              {it.slot}
                              {editMode && (
                                <button
                                  onClick={() => onDeleteSlot(day, c.period.number, it.slot)}
                                  title="Remove slot"
                                  className="ml-2 text-rose-400 hover:text-rose-600 transition-colors"
                                >
                                  <span className="material-symbols-outlined text-[16px]">close</span>
                                </button>
                              )}
                            </span>
                          ))}
                          {editMode && options.length > 0 && (
                            <select
                              defaultValue=""
                              onChange={(e) => {
                                const v = e.target.value;
                                if (v) {
                                  onAddSlot(day, c.period.number, v, sequence);
                                  e.target.value = "";
                                }
                              }}
                              className="rounded-lg border border-dashed border-indigo-200 bg-indigo-50/20 px-2 py-1 text-[11px] text-indigo-400 hover:border-indigo-400 hover:text-indigo-600 transition-all appearance-none cursor-pointer"
                            >
                              <option value="">+ Add</option>
                              {options.map((s) => (
                                <option key={s.slot_code} value={s.slot_code}>{s.slot_code}</option>
                              ))}
                            </select>
                          )}
                        </div>
                      </td>
                    );
                  })}
                </tr>
              ));
            })}
          </tbody>
        </table>
      </div>
    </div>
  );
};

export default TpPtGrid;
