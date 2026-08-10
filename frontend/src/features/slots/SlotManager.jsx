import { useState } from "react";
import { glassInputCls, glassBtnPrimary } from "../../components/ui";
import { SLOT_TYPES } from "./constants";

// ── CRUD panel for slots (TA, TB, PA, ...) ──────────────────────────────────
const SlotManager = ({ slots = [], onAdd, onUpdate, onDelete }) => {
  const [code, setCode] = useState("");
  const [type, setType] = useState("Theory");

  return (
    <div className="space-y-6">
      <div className="grid grid-cols-2 gap-4 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 xl:grid-cols-6">
        {slots.map((s) => (
          <div key={s.slot_code} className="group relative rounded-2xl border border-white/40 bg-white/30 p-4 text-center transition-all hover:bg-white/50 hover:shadow-xl hover:shadow-indigo-500/5">
            <button
              onClick={() => onDelete(s.slot_code)}
              title="Delete slot"
              className="absolute -right-2 -top-2 hidden h-7 w-7 items-center justify-center rounded-full bg-rose-500 text-white shadow-lg group-hover:flex hover:scale-110 transition-all"
            >
              <span className="material-symbols-outlined text-xs">close</span>
            </button>
            <div className="text-sm font-bold text-indigo-900 tracking-tight">{s.slot_code}</div>
            <select
              value={s.slot_type}
              onChange={(e) => onUpdate(s.slot_code, e.target.value)}
              className="mt-3 w-full rounded-lg border-white/40 bg-white/40 px-1.5 py-1 text-[11px] text-slate-600 focus:ring-indigo-500 appearance-none"
            >
              {SLOT_TYPES.map((t) => (
                <option key={t} value={t}>{t}</option>
              ))}
            </select>
          </div>
        ))}
        {slots.length === 0 && <p className="col-span-full text-xs text-slate-400 px-1">No slots yet.</p>}
      </div>

      <div className="flex flex-col sm:flex-row items-center gap-3 border-t border-white/20 pt-6">
        <div className="w-full sm:w-48">
          <input
            value={code}
            onChange={(e) => setCode(e.target.value.toUpperCase())}
            placeholder="Code (e.g. TA)"
            className={glassInputCls}
          />
        </div>
        <div className="w-full sm:flex-1">
          <select value={type} onChange={(e) => setType(e.target.value)} className={glassInputCls}>
            {SLOT_TYPES.map((t) => (
              <option key={t} value={t}>{t}</option>
            ))}
          </select>
        </div>
        <button
          onClick={() => {
            const c = code.trim();
            if (c) {
              onAdd(c, type);
              setCode("");
            }
          }}
          disabled={!code.trim()}
          className={glassBtnPrimary + " w-full sm:w-auto"}
        >
          Create Slot
        </button>
      </div>
    </div>
  );
};

export default SlotManager;
