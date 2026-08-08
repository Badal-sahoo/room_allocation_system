import { useState, useEffect } from "react";
import axios from "axios";

const API = "http://localhost:8000/api";
const DAY_ORDER = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"];

const FEATURES = [
  { id: "dashboard", label: "Dashboard", icon: "dashboard" },
  { id: "timetable", label: "Timetable", icon: "calendar_view_month" },
  { id: "slots", label: "Slots", icon: "view_module" },
  { id: "timeslots", label: "Timeslots", icon: "schedule" },
];

// The category (sub-row) a slot belongs to, decided by its slot type.
// `matchType` filters the add-slot dropdown; `keep` filters what shows in the row.
const CATEGORIES = [
  { label: "Theory", keep: (it) => it.type === "Theory", matchType: (t) => t === "Theory" },
  { label: "Practical", keep: (it) => it.type.startsWith("Practical"), matchType: (t) => t.startsWith("Practical") },
  { label: "Tutorial", keep: (it) => it.type === "Tutorial", matchType: (t) => t === "Tutorial" },
];

const SLOT_TYPES = ["Theory", "Practical_2Hr", "Practical_3Hr", "Tutorial"];

// Glass UI styles
const glassInputCls = "block w-full rounded-xl border border-white/60 bg-white/40 px-3 py-2 text-sm text-slate-900 placeholder-slate-400 backdrop-blur-sm focus:border-indigo-500 focus:outline-none focus:ring-1 focus:ring-indigo-500 transition-all";
const glassBtnPrimary = "inline-flex items-center justify-center rounded-xl bg-indigo-600 px-4 py-2.5 text-sm font-semibold text-white shadow-lg shadow-indigo-500/20 hover:bg-indigo-700 focus:outline-none focus:ring-2 focus:ring-indigo-500 transition-all disabled:opacity-50";
const glassBtnSecondary = "inline-flex items-center justify-center rounded-xl bg-white/40 border border-white/60 px-4 py-2.5 text-sm font-semibold text-slate-700 shadow-sm backdrop-blur hover:bg-white/60 transition-all disabled:opacity-50";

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

const App = () => {
  const [file, setFile] = useState(null);
  const [loading, setLoading] = useState("");
  const [tppt, setTppt] = useState(null);
  const [slots, setSlots] = useState([]);
  const [editMode, setEditMode] = useState(false);
  const [activeView, setActiveView] = useState("dashboard");
  const [statusPrompt, setStatusPrompt] = useState({
    type: "idle",
    title: "System Ready",
    text: "Awaiting data input for allocation sequence.",
    details: [],
  });

  const getErrorMessage = (error) => {
    if (error.response?.data?.error) return error.response.data.error;
    if (error.response?.data) return JSON.stringify(error.response.data);
    return error.message || "Unknown system failure.";
  };

  const refreshTppt = () =>
    axios.get(`${API}/tp-pt/`).then((res) => setTppt(res.data)).catch(() => {});
  const refreshSlots = () =>
    axios.get(`${API}/slots/`).then((res) => setSlots(res.data)).catch(() => {});

  useEffect(() => {
    refreshTppt();
    refreshSlots();
  }, []);

  // ── Slot CRUD (TA, TB, ... via the DRF ViewSet) ──
  const addSlotDef = async (slot_code, slot_type) => {
    try {
      await axios.post(`${API}/slots/`, { slot_code, slot_type });
      await refreshSlots();
    } catch (error) {
      setStatusPrompt({ type: "error", title: "Add slot failed", text: getErrorMessage(error), details: [] });
    }
  };
  const updateSlotDef = async (slot_code, slot_type) => {
    try {
      await axios.patch(`${API}/slots/${slot_code}/`, { slot_type });
      await refreshSlots();
    } catch (error) {
      setStatusPrompt({ type: "error", title: "Update slot failed", text: getErrorMessage(error), details: [] });
    }
  };
  const deleteSlotDef = async (slot_code) => {
    if (!window.confirm(`Delete slot ${slot_code}? It is also removed from the timetable and any requests.`)) return;
    try {
      await axios.delete(`${API}/slots/${slot_code}/`);
      await refreshSlots();
      await refreshTppt();
    } catch (error) {
      setStatusPrompt({ type: "error", title: "Delete slot failed", text: getErrorMessage(error), details: [] });
    }
  };

  // ── Cell editing (persists to the database) ──
  const addSlot = async (day, period, slot, tp_pt) => {
    try {
      await axios.post(`${API}/schedule/cell/`, { slot, day, period, tp_pt });
      await refreshTppt();
    } catch (error) {
      setStatusPrompt({ type: "error", title: "Add slot failed", text: getErrorMessage(error), details: [] });
    }
  };
  const deleteSlot = async (day, period, slot) => {
    try {
      await axios.delete(`${API}/schedule/cell/`, { data: { slot, day, period } });
      await refreshTppt();
    } catch (error) {
      setStatusPrompt({ type: "error", title: "Remove slot failed", text: getErrorMessage(error), details: [] });
    }
  };

  // ── Timeslot CRUD (the time-period columns) ──
  const addTimeslot = async (start, end) => {
    try {
      await axios.post(`${API}/schedule/period/`, { start, end });
      await refreshTppt();
    } catch (error) {
      setStatusPrompt({ type: "error", title: "Add timeslot failed", text: getErrorMessage(error), details: [] });
    }
  };
  const editTimeslot = async (number, start, end) => {
    try {
      await axios.patch(`${API}/schedule/period/`, { number, start, end });
      await refreshTppt();
    } catch (error) {
      setStatusPrompt({ type: "error", title: "Edit timeslot failed", text: getErrorMessage(error), details: [] });
    }
  };
  const deleteTimeslot = async (number) => {
    if (!window.confirm("Delete this timeslot and every slot in that column?")) return;
    try {
      await axios.delete(`${API}/schedule/period/`, { data: { number } });
      await refreshTppt();
    } catch (error) {
      setStatusPrompt({ type: "error", title: "Delete timeslot failed", text: getErrorMessage(error), details: [] });
    }
  };

  const handleUpload = async () => {
    if (!file) {
      setStatusPrompt({ type: "error", title: "No Input Detected", text: "Please provide a valid .xlsx or .xls file.", details: [] });
      return;
    }
    setLoading("upload");
    setStatusPrompt({ type: "loading", title: "Parsing Data...", text: file.name, details: [] });
    try {
      const formData = new FormData();
      formData.append("file", file);
      const response = await axios.post(`${API}/upload-excel/`, formData);
      setStatusPrompt({
        type: response.data.failed_rows > 0 ? "warning" : "success",
        title: "Ingestion Complete",
        text: `Rows Processed: ${response.data.inserted_rows ?? 0}. Failures: ${response.data.failed_rows ?? 0}.`,
        details: response.data.errors || [],
      });
    } catch (error) {
      setStatusPrompt({ type: "error", title: "Ingestion Failed", text: getErrorMessage(error), details: [] });
    } finally {
      setLoading("");
    }
  };

  const handleAllocation = async () => {
    setLoading("allocation");
    setStatusPrompt({ type: "loading", title: "Running Allocation", text: "Computing optimal room distribution...", details: [] });
    try {
      const response = await axios.post(`${API}/run-allocation/`);
      const unallocatedCount = response.data.unallocated?.length ?? 0;
      setStatusPrompt({
        type: unallocatedCount > 0 ? "warning" : "success",
        title: "Allocation Complete",
        text: `${response.data.allocated ?? 0} sections mapped. ${unallocatedCount} need manual review.`,
        details: response.data.unallocated || [],
      });
    } catch (error) {
      setStatusPrompt({ type: "error", title: "Allocation Failed", text: getErrorMessage(error), details: [] });
    } finally {
      setLoading("");
    }
  };

  const handleDownload = async (endpoint, filename, typeId) => {
    setLoading(typeId);
    setStatusPrompt({ type: "loading", title: "Compiling Export", text: "Generating file...", details: [] });
    try {
      const response = await axios.get(`${API}/${endpoint}/`, { responseType: "blob" });
      const url = window.URL.createObjectURL(new Blob([response.data]));
      const link = document.createElement("a");
      link.href = url;
      link.download = filename;
      document.body.appendChild(link);
      link.click();
      link.remove();
      URL.revokeObjectURL(url);
      setStatusPrompt({ type: "success", title: "Export Ready", text: `Saved as ${filename}.`, details: [] });
    } catch (error) {
      setStatusPrompt({ type: "error", title: "Export Failed", text: getErrorMessage(error), details: [] });
    } finally {
      setLoading("");
    }
  };

  const statusThemes = {
    idle: "border-white/40 text-slate-600 bg-white/20 shadow-sm",
    loading: "border-indigo-400/40 text-indigo-700 bg-indigo-400/10 shadow-indigo-500/10",
    success: "border-emerald-400/40 text-emerald-700 bg-emerald-400/10 shadow-emerald-500/10",
    warning: "border-amber-400/40 text-amber-700 bg-amber-400/10 shadow-amber-500/10",
    error: "border-rose-400/40 text-rose-700 bg-rose-400/10 shadow-rose-500/10",
  };

  return (
    <div className="mesh-gradient flex flex-col min-h-screen text-slate-900">
      {/* Header */}
      <header className="sticky top-0 z-50 flex h-20 items-center justify-between glass-nav px-8">
        <div className="flex items-center gap-5">
          <div className="flex h-12 w-12 items-center justify-center rounded-[1rem] bg-indigo-600 text-white shadow-xl shadow-indigo-600/30">
            <span className="material-symbols-outlined text-2xl">account_balance</span>
          </div>
          <div>
            <h1 className="text-xl font-bold text-slate-900 tracking-tight leading-none mb-1">Room Allocator</h1>
            <div className="flex items-center gap-2">
              <span className="h-2 w-2 rounded-full bg-emerald-500"></span>
              <p className="text-[10px] font-bold text-slate-400 uppercase tracking-[0.2em]">Core Scheduler v2.1</p>
            </div>
          </div>
        </div>

      </header>

      <div className="flex flex-1 flex-col lg:flex-row">
        {/* Sidebar */}
        <aside className="w-full border-r border-white/20 bg-white/10 lg:w-72 backdrop-blur-md">
          <div className="sticky top-20 p-8 space-y-10">
            <nav className="space-y-2">
              {FEATURES.map((f) => (
                <button
                  key={f.id}
                  onClick={() => setActiveView(f.id)}
                  className={`group flex w-full items-center gap-4 rounded-2xl px-5 py-3.5 text-sm font-bold transition-all ${
                    activeView === f.id
                      ? "bg-indigo-600 text-white shadow-lg shadow-indigo-600/30 -translate-y-0.5"
                      : "text-indigo-900/60 hover:bg-white/40 hover:text-indigo-600"
                  }`}
                >
                  <span className={`material-symbols-outlined text-xl transition-colors ${activeView === f.id ? "text-white" : "text-indigo-400/60 group-hover:text-indigo-600"}`}>
                    {f.icon}
                  </span>
                  {f.label}
                </button>
              ))}
            </nav>


          </div>
        </aside>

        {/* Content */}
        <main className="flex-1 px-8 py-10 max-w-[1600px] mx-auto w-full">
          {/* Status console (shown across features) */}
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

          {/* Dashboard: upload / allocate / export */}
          {activeView === "dashboard" && (
            <div className="grid gap-10 md:grid-cols-2">
              <div className="glass-card p-8 rounded-[2.5rem]">
                <div className="flex items-center gap-3 mb-8">
                  <span className="material-symbols-outlined text-indigo-600">dataset</span>
                  <h2 className="text-sm font-bold text-indigo-900 uppercase tracking-widest">Ingestion Module</h2>
                </div>

                <div className="group relative mb-8 cursor-pointer rounded-3xl border-2 border-dashed border-indigo-200 bg-white/20 p-12 text-center transition-all hover:border-indigo-500 hover:bg-white/40">
                  <input
                    type="file"
                    accept=".xlsx,.xls"
                    onChange={(e) => setFile(e.target.files[0])}
                    className="absolute inset-0 z-10 opacity-0 cursor-pointer"
                  />
                  <div className="mx-auto w-16 h-16 rounded-full bg-indigo-50 flex items-center justify-center mb-4 group-hover:scale-110 transition-transform">
                    <span className="material-symbols-outlined text-3xl text-indigo-500">upload_file</span>
                  </div>
                  <p className="text-sm font-bold text-slate-700">{file ? file.name : "Select Input Matrix"}</p>
                  <p className="mt-1 text-[11px] text-slate-400 font-medium">Excel (.xlsx) format supported</p>
                </div>

                <div className="grid grid-cols-2 gap-4">
                  <button onClick={handleUpload} disabled={loading !== ""} className={glassBtnPrimary}>
                    <span className="material-symbols-outlined text-sm mr-2">{loading === "upload" ? "sync" : "publish"}</span>
                    {loading === "upload" ? "Processing" : "Sync Data"}
                  </button>
                  <button onClick={handleAllocation} disabled={loading !== ""} className={glassBtnSecondary}>
                    <span className="material-symbols-outlined text-sm mr-2">{loading === "allocation" ? "sync" : "calculate"}</span>
                    {loading === "allocation" ? "Running" : "Map Rooms"}
                  </button>
                </div>
              </div>

              <div className="glass-card p-8 rounded-[2.5rem]">
                <div className="flex items-center gap-3 mb-8">
                  <span className="material-symbols-outlined text-indigo-600">output</span>
                  <h2 className="text-sm font-bold text-indigo-900 uppercase tracking-widest">Export Suite</h2>
                </div>
                <div className="space-y-4">
                  <button onClick={() => handleDownload("download-timetable", "room_allocation.xlsx", "download")} disabled={loading !== ""} className="group flex w-full items-center justify-between rounded-2xl border border-white/50 bg-white/30 p-5 hover:bg-white/60 transition-all disabled:opacity-50">
                    <div className="flex items-center gap-4">
                      <div className="h-10 w-10 rounded-xl bg-indigo-100 flex items-center justify-center text-indigo-600">
                        <span className="material-symbols-outlined">table_chart</span>
                      </div>
                      <div className="text-left">
                        <p className="text-sm font-bold text-slate-800">{loading === "download" ? "Extracting..." : "Timetable Matrix"}</p>
                        <p className="text-[10px] text-slate-500 font-medium uppercase tracking-tighter">Full Allocation Grid</p>
                      </div>
                    </div>
                    <span className="material-symbols-outlined text-slate-300 group-hover:text-indigo-600 transition-colors">arrow_forward</span>
                  </button>

                  <button onClick={() => handleDownload("download-timetable2", "allocation_list.xlsx", "download2")} disabled={loading !== ""} className="group flex w-full items-center justify-between rounded-2xl border border-white/50 bg-white/30 p-5 hover:bg-white/60 transition-all disabled:opacity-50">
                    <div className="flex items-center gap-4">
                      <div className="h-10 w-10 rounded-xl bg-emerald-100 flex items-center justify-center text-emerald-600">
                        <span className="material-symbols-outlined">list_alt</span>
                      </div>
                      <div className="text-left">
                        <p className="text-sm font-bold text-slate-800">{loading === "download2" ? "Extracting..." : "Allocation Registry"}</p>
                        <p className="text-[10px] text-slate-500 font-medium uppercase tracking-tighter">Section-wise Detail</p>
                      </div>
                    </div>
                    <span className="material-symbols-outlined text-slate-300 group-hover:text-emerald-600 transition-colors">arrow_forward</span>
                  </button>

                  <button onClick={() => handleDownload("download-timetable3", "rooms_by_slot.xlsx", "download3")} disabled={loading !== ""} className="group flex w-full items-center justify-between rounded-2xl border border-white/50 bg-white/30 p-5 hover:bg-white/60 transition-all disabled:opacity-50">
                    <div className="flex items-center gap-4">
                      <div className="h-10 w-10 rounded-xl bg-amber-100 flex items-center justify-center text-amber-600">
                        <span className="material-symbols-outlined">grid_on</span>
                      </div>
                      <div className="text-left">
                        <p className="text-sm font-bold text-slate-800">{loading === "download3" ? "Extracting..." : "Spatial Map"}</p>
                        <p className="text-[10px] text-slate-500 font-medium uppercase tracking-tighter">Rooms x Slots Cross-join</p>
                      </div>
                    </div>
                    <span className="material-symbols-outlined text-slate-300 group-hover:text-amber-600 transition-colors">arrow_forward</span>
                  </button>
                </div>
              </div>
            </div>
          )}

          {/* Timetable: the two sequence grids */}
          {activeView === "timetable" && (
            <div className="space-y-8">
              <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-4">
                <div>
                  <h2 className="text-3xl font-black text-indigo-950 tracking-tight">Academic Matrix</h2>
                  <p className="text-sm font-medium text-indigo-400/80">Spatial-temporal mapping of academic sessions</p>
                </div>
                <button
                  onClick={() => setEditMode((m) => !m)}
                  className={editMode ? glassBtnPrimary : glassBtnSecondary}
                >
                  <span className="material-symbols-outlined mr-2 text-sm">{editMode ? "done_all" : "edit_calendar"}</span>
                  {editMode ? "Confirm Changes" : "Modifier Access"}
                </button>
              </div>
              {tppt ? (
                <div className="space-y-12">
                  <TpPtGrid title="TP Sequence (Theory-Practical)" data={tppt} sequence="TP" editMode={editMode} slots={slots} onAddSlot={addSlot} onDeleteSlot={deleteSlot} />
                  <TpPtGrid title="PT Sequence (Practical-Theory)" data={tppt} sequence="PT" editMode={editMode} slots={slots} onAddSlot={addSlot} onDeleteSlot={deleteSlot} />
                </div>
              ) : (
                <div className="flex h-96 items-center justify-center rounded-[3rem] border border-white/40 bg-white/20 backdrop-blur-xl">
                  <div className="text-center space-y-4">
                    <div className="relative inline-block">
                      <div className="w-16 h-16 border-4 border-indigo-100 border-t-indigo-600 rounded-full animate-spin"></div>
                    </div>
                    <p className="text-sm font-bold text-indigo-900/40 uppercase tracking-widest">Fetching Master Matrix...</p>
                  </div>
                </div>
              )}
            </div>
          )}

          {/* Slots: CRUD for slot definitions (TA, TB, ...) */}
          {activeView === "slots" && (
            <div className="glass-card p-10 rounded-[2.5rem]">
              <div className="flex items-center gap-4 mb-8">
                <div className="h-10 w-10 bg-indigo-600 rounded-xl flex items-center justify-center text-white shadow-lg">
                  <span className="material-symbols-outlined">inventory_2</span>
                </div>
                <div>
                  <h2 className="text-xl font-bold text-indigo-950">Slot Definitions</h2>
                  <p className="text-xs text-slate-500 font-medium">Manage master slot codes and types</p>
                </div>
              </div>
              <SlotManager slots={slots} onAdd={addSlotDef} onUpdate={updateSlotDef} onDelete={deleteSlotDef} />
            </div>
          )}

          {/* Timeslots: CRUD for the time-period columns */}
          {activeView === "timeslots" && (
            <div className="max-w-3xl">
              <div className="glass-card p-10 rounded-[2.5rem]">
                <div className="flex items-center gap-4 mb-8">
                  <div className="h-10 w-10 bg-indigo-600 rounded-xl flex items-center justify-center text-white shadow-lg">
                    <span className="material-symbols-outlined">more_time</span>
                  </div>
                  <div>
                    <h2 className="text-xl font-bold text-indigo-950">Clock Configuration</h2>
                    <p className="text-xs text-slate-500 font-medium">Adjust start/end markers for academic periods</p>
                  </div>
                </div>
                <TimeslotManager periods={tppt?.periods || []} onAdd={addTimeslot} onEdit={editTimeslot} onDelete={deleteTimeslot} />
              </div>
            </div>
          )}
        </main>
      </div>
    </div>
  );
};

export default App;
