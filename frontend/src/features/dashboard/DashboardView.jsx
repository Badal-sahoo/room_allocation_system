import { useDashboardActions } from "./useDashboardActions";
import IngestionCard from "./IngestionCard";
import ExportCard from "./ExportCard";

const DashboardView = ({ setStatus, reportError }) => {
  const { file, setFile, loading, handleUpload, handleAllocation, handleDownload } =
    useDashboardActions({ setStatus, reportError });

  return (
    <div className="grid gap-10 md:grid-cols-2">
      <IngestionCard
        file={file}
        setFile={setFile}
        loading={loading}
        onUpload={handleUpload}
        onAllocate={handleAllocation}
      />
      <ExportCard loading={loading} onDownload={handleDownload} />
    </div>
  );
};

export default DashboardView;
