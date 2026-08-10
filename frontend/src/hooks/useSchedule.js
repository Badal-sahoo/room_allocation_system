// Shared schedule data: the TP/PT matrix (`tppt`) and the slot definitions.
//
// Three features read these and they stay coupled — deleting a slot definition
// must also refresh the timetable that referenced it — so App fetches them once
// and passes them down.
import { useEffect, useState } from "react";
import { api } from "../lib/api";

export const useSchedule = () => {
  const [tppt, setTppt] = useState(null);
  const [slots, setSlots] = useState([]);

  const refreshTppt = () =>
    api.get("/tp-pt/").then((res) => setTppt(res.data)).catch(() => {});
  const refreshSlots = () =>
    api.get("/slots/").then((res) => setSlots(res.data)).catch(() => {});

  useEffect(() => {
    refreshTppt();
    refreshSlots();
  }, []);

  return { tppt, slots, refreshTppt, refreshSlots };
};
