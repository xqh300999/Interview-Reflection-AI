"use client";

import { useRef, useState } from "react";
import { AlertTriangle, LoaderCircle, RefreshCw, Sparkles } from "lucide-react";

import { diagnoseSession, type SessionResponse } from "@/lib/api";
import { HOME_DATA_CHANGED_EVENT } from "@/lib/home-data-events";

const GAP_KIND_LABELS: Record<string, string> = {
  missing_conclusion: "缺少结论",
  missing_evidence: "缺少证据",
  missing_tradeoff: "缺少取舍",
  missing_boundary: "缺少边界",
  missing_ownership: "缺少个人贡献",
  missing_operations: "缺少运维视角",
  missing_theory: "缺少理论联系",
  other: "表达不够具体",
};

function formatAnalyzedAt(value: string): string {
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) {
    return value;
  }
  return date.toLocaleString("zh-CN", {
    year: "numeric",
    month: "2-digit",
    day: "2-digit",
    hour: "2-digit",
    minute: "2-digit",
    hour12: false,
  });
}

function formatDuration(milliseconds: number): string {
  if (milliseconds < 1000) {
    return `${milliseconds} ms`;
  }
  return `${(milliseconds / 1000).toFixed(2)} s`;
}

export function SessionDiagnosis({
  session,
  onUpdated,
}: {
  session: SessionResponse;
  onUpdated: (session: SessionResponse) => void;
}) {
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [error, setError] = useState("");
  const attemptRef = useRef<{ key: string; signature: string } | null>(null);
  const diagnosis = session.diagnosis;

  const activeQuestionCount = session.question_groups.reduce(
    (count, group) =>
      count + (group.deleted_at ? 0 : group.questions.filter((question) => !question.deleted_at).length),
    0,
  );

  async function handleAnalyze() {
    setIsAnalyzing(true);
    setError("");

    const signature = JSON.stringify({
      title: session.title,
      question_groups: session.question_groups,
    });
    if (attemptRef.current?.signature !== signature) {
      attemptRef.current = { key: crypto.randomUUID(), signature };
    }

    try {
      const updated = await diagnoseSession(session.id, attemptRef.current.key);
      attemptRef.current = null;
      onUpdated(updated);
      window.dispatchEvent(new Event(HOME_DATA_CHANGED_EVENT));
    } catch (requestError: unknown) {
      setError(
        requestError instanceof Error
          ? requestError.message
          : "AI 分析复盘失败，请稍后重试。",
      );
    } finally {
      setIsAnalyzing(false);
    }
  }

  return (
    <section
      aria-labelledby="session-diagnosis-heading"
      className="mb-6 rounded-lg border border-slate-200 bg-white p-5"
    >
      <div className="flex flex-wrap items-start justify-between gap-4">
        <div>
          <div className="flex flex-wrap items-center gap-2">
            <h2
              id="session-diagnosis-heading"
              className="inline-flex items-center gap-2 text-base font-semibold text-slate-900"
            >
              <Sparkles className="size-4 text-teal-700" aria-hidden="true" />
              AI 复盘诊断
            </h2>
            <span
              className={
                diagnosis
                  ? "inline-flex rounded-full bg-teal-50 px-2.5 py-1 text-xs font-medium text-teal-700"
                  : "inline-flex rounded-full bg-slate-100 px-2.5 py-1 text-xs font-medium text-slate-600"
              }
            >
              {diagnosis ? "已 AI 诊断" : "未 AI 诊断"}
            </span>
          </div>
          <p className="mt-2 max-w-2xl text-sm leading-6 text-slate-500">
            基于这场复盘的活动问题作答，总结做得好的地方、优先缺口和下一步练法；第一次诊断会把全部活动问题加入复习队列，不覆盖已有复习进度。
          </p>
        </div>
        <button
          type="button"
          onClick={handleAnalyze}
          disabled={isAnalyzing || activeQuestionCount === 0}
          className="inline-flex shrink-0 items-center gap-2 rounded-md bg-teal-700 px-3 py-2 text-sm font-medium text-white transition hover:bg-teal-800 disabled:cursor-not-allowed disabled:opacity-60"
        >
          {isAnalyzing ? (
            <LoaderCircle className="size-4 animate-spin" aria-hidden="true" />
          ) : diagnosis ? (
            <RefreshCw className="size-4" aria-hidden="true" />
          ) : (
            <Sparkles className="size-4" aria-hidden="true" />
          )}
          {isAnalyzing
            ? "正在分析复盘…"
            : diagnosis
              ? "重新进行 AI 诊断"
              : "开始 AI 诊断"}
        </button>
      </div>

      {error && (
        <p
          role="alert"
          className="mt-4 flex items-start gap-2 rounded-md border border-amber-200 bg-amber-50 px-3 py-2 text-sm text-amber-800"
        >
          <AlertTriangle className="mt-0.5 size-4 shrink-0" aria-hidden="true" />
          {error}
        </p>
      )}

      {!diagnosis ? (
        <p className="mt-4 rounded-md bg-slate-50 px-3 py-2 text-sm text-slate-600">
          {activeQuestionCount > 0
            ? "点击“开始 AI 诊断”生成整场诊断，并把这场的活动问题加入待复习队列。"
            : "当前没有可诊断的活动问题，请先恢复或编辑问题卡。"}
        </p>
      ) : (
        <div className="mt-5 space-y-5 border-t border-slate-100 pt-5">
          <div>
            <h3 className="text-sm font-semibold text-slate-800">整体判断</h3>
            <p className="mt-2 text-sm leading-7 text-slate-700">
              {diagnosis.summary}
            </p>
          </div>

          {diagnosis.strengths.length > 0 && (
            <div>
              <h3 className="text-sm font-semibold text-slate-800">做得好的地方</h3>
              <ul className="mt-2 list-disc space-y-1 pl-5 text-sm leading-6 text-slate-700">
                {diagnosis.strengths.map((item) => (
                  <li key={item}>{item}</li>
                ))}
              </ul>
            </div>
          )}

          <div className="grid gap-4 md:grid-cols-2">
            <div className="rounded-md border border-amber-100 bg-amber-50/60 p-4">
              <h3 className="text-sm font-semibold text-amber-900">优先缺口</h3>
              <ul className="mt-2 list-disc space-y-1 pl-5 text-sm leading-6 text-amber-900">
                {diagnosis.priority_gaps.map((item) => (
                  <li key={item}>{item}</li>
                ))}
              </ul>
            </div>
            <div className="rounded-md border border-teal-100 bg-teal-50/60 p-4">
              <h3 className="text-sm font-semibold text-teal-900">下一步练法</h3>
              <ul className="mt-2 list-disc space-y-1 pl-5 text-sm leading-6 text-teal-900">
                {diagnosis.next_actions.map((item) => (
                  <li key={item}>{item}</li>
                ))}
              </ul>
            </div>
          </div>

          {diagnosis.question_findings.length > 0 && (
            <div>
              <h3 className="text-sm font-semibold text-slate-800">
                逐题诊断（{diagnosis.question_findings.length}）
              </h3>
              <div className="mt-3 space-y-3">
                {diagnosis.question_findings.map((finding, index) => (
                  <div
                    key={`${finding.question_id}-${index}`}
                    className="rounded-md border border-slate-200 p-4"
                  >
                    <div className="flex flex-wrap items-start justify-between gap-2">
                      <div className="min-w-0">
                        <p className="text-xs text-slate-500">{finding.group_title}</p>
                        <h4 className="mt-1 break-words text-sm font-semibold text-slate-900">
                          {finding.question_text}
                        </h4>
                      </div>
                      <span className="inline-flex shrink-0 rounded-full bg-amber-100 px-2.5 py-1 text-xs font-medium text-amber-900">
                        {GAP_KIND_LABELS[finding.gap_kind] ?? finding.gap_kind}
                      </span>
                    </div>
                    <p className="mt-3 text-sm leading-6 text-slate-700">
                      {finding.gap}
                    </p>
                    <p className="mt-2 text-sm leading-6 text-teal-800">
                      下一步：{finding.next_step}
                    </p>
                  </div>
                ))}
              </div>
            </div>
          )}

          <p className="text-xs leading-5 text-slate-500">
            {formatAnalyzedAt(diagnosis.analyzed_at)} · {diagnosis.provider} /{" "}
            {diagnosis.model_name} · 输入 {diagnosis.input_tokens} / 输出{" "}
            {diagnosis.output_tokens} token · 估算费用 {diagnosis.estimated_cost} ·
            耗时 {formatDuration(diagnosis.latency_ms)} · 本次新增{" "}
            {diagnosis.review_tasks_created} 个复习任务
          </p>
        </div>
      )}
    </section>
  );
}
