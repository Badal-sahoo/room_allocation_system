// Slot CRUD (TA, TB, ... via the DRF ViewSet).
import { api } from "../../lib/api";

export const useSlotDefs = ({ refreshSlots, refreshTppt, reportError }) => {
  const addSlotDef = async (slot_code, slot_type) => {
    try {
      await api.post("/slots/", { slot_code, slot_type });
      await refreshSlots();
    } catch (error) {
      reportError("Add slot failed", error);
    }
  };

  const updateSlotDef = async (slot_code, slot_type) => {
    try {
      await api.patch(`/slots/${slot_code}/`, { slot_type });
      await refreshSlots();
    } catch (error) {
      reportError("Update slot failed", error);
    }
  };

  const deleteSlotDef = async (slot_code) => {
    if (!window.confirm(`Delete slot ${slot_code}? It is also removed from the timetable and any requests.`)) return;
    try {
      await api.delete(`/slots/${slot_code}/`);
      await refreshSlots();
      await refreshTppt();
    } catch (error) {
      reportError("Delete slot failed", error);
    }
  };

  return { addSlotDef, updateSlotDef, deleteSlotDef };
};
