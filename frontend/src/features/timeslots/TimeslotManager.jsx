import { useState } from "react";
import { glassInputCls, glassBtnPrimary } from "../../components/ui";

// ── Sidebar CRUD panel for timeslots (the time-period columns) ──────────────
const TimeslotManager = ({ periods = [], onAdd, onEdit, onDelete }) => {
  const [start, setStart] = useState("");
  const [end, setEnd] = useState("");

  return (
    <div className="space-y-4">
      <div className="grid gap-3">
        {periods.map((p) => (
          <div key={p.number} className="flex items-center gap-3 rounded-2xl border border-white/40 bg-white/30 p-3 backdrop-blur-sm transition-all hover:bg-white/50">
            <span className="w-8 shrink-0 text-[10px] font-bold text-indigo-500 uppercase">P{p.number}</span>
            <input
              type="time"
              defaultValue={p.start}
              onChange={(e) => onEdit(p.number, e.target.value, p.end)}
              className="block w-full rounded-lg border-white/40 bg-transparent px-2 py-1 text-xs focus:ring-indigo-500"
            />
            <span className="text-slate-300">→</span>
            <input
              type="time"
              defaultValue={p.end}
              onChange={(e) => onEdit(p.number, p.start, e.target.value)}
              className="block w-full rounded-lg border-white/40 bg-transparent px-2 py-1 text-xs focus:ring-indigo-500"
            />
            <button
              onClick={() => onDelete(p.number)}
              title="Delete timeslot"
              className="p-1.5 rounded-full hover:bg-rose-100/50 text-rose-500 transition-colors"
            >
              <span className="material-symbols-outlined text-sm">delete</span>
            </button>
          </div>
        ))}
        {periods.length === 0 && <p className="text-xs text-slate-400 px-1">No timeslots yet.</p>}
      </div>

      <div className="flex items-center gap-2 border-t border-white/20 pt-4 mt-2">
        <input type="time" value={start} onChange={(e) => setStart(e.target.value)} className={glassInputCls} />
        <input type="time" value={end} onChange={(e) => setEnd(e.target.value)} className={glassInputCls} />
        <button
          onClick={() => {
            if (start && end) {
              onAdd(start, end);
              setStart("");
              setEnd("");
            }
          }}
          disabled={!start || !end}
          className={glassBtnPrimary}
        >
          Add
        </button>
      </div>
    </div>
  );
};

export default TimeslotManager;
