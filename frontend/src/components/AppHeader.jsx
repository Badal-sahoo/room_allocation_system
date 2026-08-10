const AppHeader = () => (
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
);

export default AppHeader;
