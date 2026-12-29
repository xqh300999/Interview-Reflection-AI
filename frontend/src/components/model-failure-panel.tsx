"use client";

import { useEffect, useState } from "react";
import { AlertTriangle, LoaderCircle } from "lucide-react";

import {
  getModelUsageFailures,
  type ModelUsageFailureListResponse,
  type ModelUsageRecord,
} from "@/lib/api";

type FailureState =
  | { kind: "loading" }
  | { kind: "ready"; data: ModelUsageFailureListResponse }
  | { kind: "error"; message: string };

const TASK_TYPE_LABELS: Record<string, string> = {
  extraction: "问题提取",
  asr_transcription: "语音转写",
  transcript_review: "转写审核",
  comparison: "答案对比",
  diagnosis: "复盘诊断",
};

function taskTypeLabel(taskType: string): string {
  return TASK_TYPE_LABELS[taskType] ?? taskType;
}

function formatCreatedAt(value: string): string {
  const date = new Date(
    /(?:Z|[+-]\d{2}:\d{2})$/i.test(value) ? value : `${value}Z`,
  );
  if (Number.isNaN(date.getTime())) {
    return value;
  }
  return date.toLocaleString("zh-CN", {
    month: "2-digit",
    day: "2-digit",
    hour: "2-digit",
    minute: "2-digit",
    hour12: false,
  });
}

function failureSummary(failure: ModelUsageRecord): string {
  const target = failure.session_id
    ? `场次 ${failure.session_id.slice(0, 8)}`
    : "未创建场次";
  return `${taskTypeLabel(failure.task_type)} · ${failure.provider} / ${failure.model_name} · ${target}`;
}

export function ModelFailurePanel() {
  const [state, setState] = useState<FailureState>({ kind: "loading" });

  useEffect(() => {
    let ignored = false;

    getModelUsageFailures(5)
      .then((data) => {
        if (!ignored) {
          setState({ kind: "ready", data });
        }
      })
      .catch((error: unknown) => {
        if (!ignored) {
          setState({
            kind: "error",
            message:
              error instanceof Error
                ? error.message
                : "加载模型调用失败记录失败",
          });
        }
      });

    return () => {
      ignored = true;
    };
  }, []);

  return (
    <section
      aria-labelledby="model-failure-heading"
      className="rounded-lg border border-slate-200 bg-white p-5"
    >
      <div className="flex items-center justify-between">
        <div>
          <h3 id="model-failure-heading" className="font-semibold text-slate-950">
            最近模型调用失败
          </h3>
          <p className="mt-1 text-xs text-slate-500">
            进入模型服务后的提取或转写失败会保留在这里；未发起调用的校验错误不计入。
          </p>
        </div>
        <AlertTriangle className="size-5 text-amber-500" aria-hidden="true" />
      </div>

      {state.kind === "loading" && (
        <div className="mt-4 flex items-center gap-2 text-sm text-slate-500">
          <LoaderCircle className="size-4 animate-spin" aria-hidden="true" />
          正在加载失败记录
        </div>
      )}

      {state.kind === "error" && (
        <p role="alert" className="mt-4 text-sm text-amber-700">
          {state.message}
        </p>
      )}

      {state.kind === "ready" &&
        (state.data.failures.length === 0 ? (
          <p className="mt-4 text-sm text-slate-500">暂无失败调用。</p>
        ) : (
          <>
            <p className="mt-3 text-xs text-slate-500">
              显示最近 {state.data.failures.length} 条，共 {state.data.total} 条
            </p>
            <ul className="mt-4 space-y-3">
              {state.data.failures.map((failure) => (
                <li
                  key={failure.id}
                  className="border-t border-slate-100 pt-3 first:border-t-0 first:pt-0"
                >
                  <div className="flex flex-wrap items-center justify-between gap-2 text-xs text-slate-500">
                    <span>{failureSummary(failure)}</span>
                    <time dateTime={failure.created_at}>
                      {formatCreatedAt(failure.created_at)}
                    </time>
                  </div>
                  <p
                    className="mt-1 line-clamp-2 text-sm text-slate-800"
                    title={failure.error_message ?? undefined}
                  >
                    {failure.error_message ?? "未提供失败原因"}
                  </p>
                  <p className="mt-1 text-xs text-slate-400">
                    耗时 {failure.latency_ms} ms · 失败调用不估算 tokens 或费用
                  </p>
                </li>
              ))}
            </ul>
          </>
        ))}
    </section>
  );
}
