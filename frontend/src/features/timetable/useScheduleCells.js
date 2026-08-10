// Cell editing on the TP/PT grid (persists to the database).
import { api } from "../../lib/api";

export const useScheduleCells = ({ refreshTppt, reportError }) => {
  const addSlot = async (day, period, slot, tp_pt) => {
    try {
      await api.post("/schedule/cell/", { slot, day, period, tp_pt });
      await refreshTppt();
    } catch (error) {
      reportError("Add slot failed", error);
    }
  };

  const deleteSlot = async (day, period, slot) => {
    try {
      await api.delete("/schedule/cell/", { data: { slot, day, period } });
      await refreshTppt();
    } catch (error) {
      reportError("Remove slot failed", error);
    }
  };

  return { addSlot, deleteSlot };
};
