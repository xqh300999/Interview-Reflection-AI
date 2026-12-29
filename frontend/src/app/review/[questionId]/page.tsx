import { RetryWorkspace } from "@/components/retry-workspace";

export const instant = false;

export default async function RetryPage({
  params,
}: {
  params: Promise<{ questionId: string }>;
}) {
  const { questionId } = await params;
  return <RetryWorkspace key={questionId} questionId={questionId} />;
}
