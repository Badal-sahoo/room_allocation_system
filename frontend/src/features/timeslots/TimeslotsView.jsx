import { useTimeslots } from "./useTimeslots";
import TimeslotManager from "./TimeslotManager";

// Timeslots: CRUD for the time-period columns
const TimeslotsView = ({ tppt, refreshTppt, reportError }) => {
  const { addTimeslot, editTimeslot, deleteTimeslot } = useTimeslots({
    refreshTppt,
    reportError,
  });

  return (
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
  );
};

export default TimeslotsView;
