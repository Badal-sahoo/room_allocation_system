import { FEATURES } from "../constants/navigation";

const AppSidebar = ({ activeView, onSelect }) => (
  <aside className="w-full border-r border-white/20 bg-white/10 lg:w-72 backdrop-blur-md">
    <div className="sticky top-20 p-8 space-y-10">
      <nav className="space-y-2">
        {FEATURES.map((f) => (
          <button
            key={f.id}
            onClick={() => onSelect(f.id)}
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
);

export default AppSidebar;
