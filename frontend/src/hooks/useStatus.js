// Status console state. Owned by App and passed down to the views.
import { useState } from "react";
import { getErrorMessage } from "../lib/api";

export const IDLE_STATUS = {
  type: "idle",
  title: "System Ready",
  text: "Awaiting data input for allocation sequence.",
  details: [],
};

export const useStatus = () => {
  const [status, setStatus] = useState(IDLE_STATUS);

  // Every catch block in the app reports the same shape.
  const reportError = (title, error) =>
    setStatus({ type: "error", title, text: getErrorMessage(error), details: [] });

  return { status, setStatus, reportError };
};
