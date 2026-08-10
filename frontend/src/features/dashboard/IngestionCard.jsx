import { glassBtnPrimary, glassBtnSecondary } from "../../components/ui";

// Upload an Excel of requests, then run the allocator.
const IngestionCard = ({ file, setFile, loading, onUpload, onAllocate }) => (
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
      <button onClick={onUpload} disabled={loading !== ""} className={glassBtnPrimary}>
        <span className="material-symbols-outlined text-sm mr-2">{loading === "upload" ? "sync" : "publish"}</span>
        {loading === "upload" ? "Processing" : "Sync Data"}
      </button>
      <button onClick={onAllocate} disabled={loading !== ""} className={glassBtnSecondary}>
        <span className="material-symbols-outlined text-sm mr-2">{loading === "allocation" ? "sync" : "calculate"}</span>
        {loading === "allocation" ? "Running" : "Map Rooms"}
      </button>
    </div>
  </div>
);

export default IngestionCard;
