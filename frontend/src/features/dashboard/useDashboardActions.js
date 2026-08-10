// Upload / allocate / export. `loading` holds the id of the action in flight
// ("upload", "allocation", "download", ...) or "" when idle.
import { useState } from "react";
import { api, saveBlob } from "../../lib/api";

export const useDashboardActions = ({ setStatus, reportError }) => {
  const [file, setFile] = useState(null);
  const [loading, setLoading] = useState("");

  const handleUpload = async () => {
    if (!file) {
      setStatus({ type: "error", title: "No Input Detected", text: "Please provide a valid .xlsx or .xls file.", details: [] });
      return;
    }
    setLoading("upload");
    setStatus({ type: "loading", title: "Parsing Data...", text: file.name, details: [] });
    try {
      const formData = new FormData();
      formData.append("file", file);
      const response = await api.post("/upload-excel/", formData);
      setStatus({
        type: response.data.failed_rows > 0 ? "warning" : "success",
        title: "Ingestion Complete",
        text: `Rows Processed: ${response.data.inserted_rows ?? 0}. Failures: ${response.data.failed_rows ?? 0}.`,
        details: response.data.errors || [],
      });
    } catch (error) {
      reportError("Ingestion Failed", error);
    } finally {
      setLoading("");
    }
  };

  const handleAllocation = async () => {
    setLoading("allocation");
    setStatus({ type: "loading", title: "Running Allocation", text: "Computing optimal room distribution...", details: [] });
    try {
      const response = await api.post("/run-allocation/");
      const unallocatedCount = response.data.unallocated?.length ?? 0;
      setStatus({
        type: unallocatedCount > 0 ? "warning" : "success",
        title: "Allocation Complete",
        text: `${response.data.allocated ?? 0} sections mapped. ${unallocatedCount} need manual review.`,
        details: response.data.unallocated || [],
      });
    } catch (error) {
      reportError("Allocation Failed", error);
    } finally {
      setLoading("");
    }
  };

  const handleDownload = async (endpoint, filename, typeId) => {
    setLoading(typeId);
    setStatus({ type: "loading", title: "Compiling Export", text: "Generating file...", details: [] });
    try {
      const response = await api.get(`/${endpoint}/`, { responseType: "blob" });
      saveBlob(response.data, filename);
      setStatus({ type: "success", title: "Export Ready", text: `Saved as ${filename}.`, details: [] });
    } catch (error) {
      reportError("Export Failed", error);
    } finally {
      setLoading("");
    }
  };

  return { file, setFile, loading, handleUpload, handleAllocation, handleDownload };
};
