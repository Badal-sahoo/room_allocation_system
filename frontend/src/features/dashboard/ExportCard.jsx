// The three exports differ only in endpoint / filename / accent colour, so they
// are described as data. Class strings are kept whole (never built by string
// interpolation) so Tailwind's scanner still sees every utility it must emit.
const EXPORTS = [
  {
    id: "download",
    endpoint: "download-timetable",
    filename: "room_allocation.xlsx",
    icon: "table_chart",
    title: "Timetable Matrix",
    subtitle: "Full Allocation Grid",
    iconCls: "h-10 w-10 rounded-xl bg-indigo-100 flex items-center justify-center text-indigo-600",
    arrowCls: "material-symbols-outlined text-slate-300 group-hover:text-indigo-600 transition-colors",
  },
  {
    id: "download2",
    endpoint: "download-timetable2",
    filename: "allocation_list.xlsx",
    icon: "list_alt",
    title: "Allocation Registry",
    subtitle: "Section-wise Detail",
    iconCls: "h-10 w-10 rounded-xl bg-emerald-100 flex items-center justify-center text-emerald-600",
    arrowCls: "material-symbols-outlined text-slate-300 group-hover:text-emerald-600 transition-colors",
  },
  {
    id: "download3",
    endpoint: "download-timetable3",
    filename: "rooms_by_slot.xlsx",
    icon: "grid_on",
    title: "Spatial Map",
    subtitle: "Rooms x Slots Cross-join",
    iconCls: "h-10 w-10 rounded-xl bg-amber-100 flex items-center justify-center text-amber-600",
    arrowCls: "material-symbols-outlined text-slate-300 group-hover:text-amber-600 transition-colors",
  },
];

const ExportCard = ({ loading, onDownload }) => (
  <div className="glass-card p-8 rounded-[2.5rem]">
    <div className="flex items-center gap-3 mb-8">
      <span className="material-symbols-outlined text-indigo-600">output</span>
      <h2 className="text-sm font-bold text-indigo-900 uppercase tracking-widest">Export Suite</h2>
    </div>
    <div className="space-y-4">
      {EXPORTS.map((e) => (
        <button
          key={e.id}
          onClick={() => onDownload(e.endpoint, e.filename, e.id)}
          disabled={loading !== ""}
          className="group flex w-full items-center justify-between rounded-2xl border border-white/50 bg-white/30 p-5 hover:bg-white/60 transition-all disabled:opacity-50"
        >
          <div className="flex items-center gap-4">
            <div className={e.iconCls}>
              <span className="material-symbols-outlined">{e.icon}</span>
            </div>
            <div className="text-left">
              <p className="text-sm font-bold text-slate-800">{loading === e.id ? "Extracting..." : e.title}</p>
              <p className="text-[10px] text-slate-500 font-medium uppercase tracking-tighter">{e.subtitle}</p>
            </div>
          </div>
          <span className={e.arrowCls}>arrow_forward</span>
        </button>
      ))}
    </div>
  </div>
);

export default ExportCard;
