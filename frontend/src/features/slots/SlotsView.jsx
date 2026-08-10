import { useSlotDefs } from "./useSlotDefs";
import SlotManager from "./SlotManager";

// Slots: CRUD for slot definitions (TA, TB, ...)
const SlotsView = ({ slots, refreshSlots, refreshTppt, reportError }) => {
  const { addSlotDef, updateSlotDef, deleteSlotDef } = useSlotDefs({
    refreshSlots,
    refreshTppt,
    reportError,
  });

  return (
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
  );
};

export default SlotsView;
