import { useState } from "react";
import { glassBtnPrimary, glassBtnSecondary } from "../../components/ui";
import { useScheduleCells } from "./useScheduleCells";
import TpPtGrid from "./TpPtGrid";

const TimetableView = ({ tppt, slots, refreshTppt, reportError }) => {
  const [editMode, setEditMode] = useState(false);
  const { addSlot, deleteSlot } = useScheduleCells({ refreshTppt, reportError });

  return (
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
  );
};

export default TimetableView;
