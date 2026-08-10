import { useState } from "react";

import AppHeader from "./components/AppHeader";
import AppSidebar from "./components/AppSidebar";
import StatusConsole from "./components/StatusConsole";
import { useStatus } from "./hooks/useStatus";
import { useSchedule } from "./hooks/useSchedule";

import DashboardView from "./features/dashboard/DashboardView";
import TimetableView from "./features/timetable/TimetableView";
import SlotsView from "./features/slots/SlotsView";
import TimeslotsView from "./features/timeslots/TimeslotsView";

const App = () => {
  const [activeView, setActiveView] = useState("dashboard");
  const { status, setStatus, reportError } = useStatus();
  const { tppt, slots, refreshTppt, refreshSlots } = useSchedule();

  return (
    <div className="mesh-gradient flex flex-col min-h-screen text-slate-900">
      <AppHeader />

      <div className="flex flex-1 flex-col lg:flex-row">
        <AppSidebar activeView={activeView} onSelect={setActiveView} />

        {/* Content */}
        <main className="flex-1 px-8 py-10 max-w-[1600px] mx-auto w-full">
          {/* Status console (shown across features) */}
          <StatusConsole statusPrompt={status} />

          {activeView === "dashboard" && (
            <DashboardView setStatus={setStatus} reportError={reportError} />
          )}

          {activeView === "timetable" && (
            <TimetableView
              tppt={tppt}
              slots={slots}
              refreshTppt={refreshTppt}
              reportError={reportError}
            />
          )}

          {activeView === "slots" && (
            <SlotsView
              slots={slots}
              refreshSlots={refreshSlots}
              refreshTppt={refreshTppt}
              reportError={reportError}
            />
          )}

          {activeView === "timeslots" && (
            <TimeslotsView
              tppt={tppt}
              refreshTppt={refreshTppt}
              reportError={reportError}
            />
          )}
        </main>
      </div>
    </div>
  );
};

export default App;
