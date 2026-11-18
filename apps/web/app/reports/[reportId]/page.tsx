import ReportViewer from "../../../components/report-viewer";
export default async function Page({
  params,
}: {
  params: Promise<{ reportId: string }>;
}) {
  const { reportId } = await params;
  return <ReportViewer reportId={reportId} />;
}
