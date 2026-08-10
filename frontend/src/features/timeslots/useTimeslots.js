// Timeslot CRUD (the time-period columns).
import { api } from "../../lib/api";

export const useTimeslots = ({ refreshTppt, reportError }) => {
  const addTimeslot = async (start, end) => {
    try {
      await api.post("/schedule/period/", { start, end });
      await refreshTppt();
    } catch (error) {
      reportError("Add timeslot failed", error);
    }
  };

  const editTimeslot = async (number, start, end) => {
    try {
      await api.patch("/schedule/period/", { number, start, end });
      await refreshTppt();
    } catch (error) {
      reportError("Edit timeslot failed", error);
    }
  };

  const deleteTimeslot = async (number) => {
    if (!window.confirm("Delete this timeslot and every slot in that column?")) return;
    try {
      await api.delete("/schedule/period/", { data: { number } });
      await refreshTppt();
    } catch (error) {
      reportError("Delete timeslot failed", error);
    }
  };

  return { addTimeslot, editTimeslot, deleteTimeslot };
};
