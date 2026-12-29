"use client";

import { useEffect, useState } from "react";
import { LoaderCircle, RotateCcw } from "lucide-react";

import {
  getModelUsageSummary,
  type ModelUsageSummaryResponse,
} from "@/lib/api";
import { HOME_DATA_CHANGED_EVENT } from "@/lib/home-data-events";

type SummaryState =
  | { kind: "loading" }
  | { kind: "ready"; data: ModelUsageSummaryResponse }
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

function formatCost(value: string): string {
  const parsed = Number(value);
  return Number.isFinite(parsed) ? parsed.toFixed(6) : value;
}

function formatInteger(value: number): string {
  return value.toLocaleString("zh-CN");
}

function formatDuration(milliseconds: number): string {
  if (milliseconds < 1000) {
    return `${milliseconds} ms`;
  }
  return `${(milliseconds / 1000).toFixed(2)} s`;
}

export function ModelUsageSummary() {
  const [state, setState] = useState<SummaryState>({ kind: "loading" });
  const [refreshKey, setRefreshKey] = useState(0);

  useEffect(() => {
    let ignored = false;

    getModelUsageSummary()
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
              error instanceof Error ? error.message : "加载模型调用总览失败",
          });
        }
      });

    return () => {
      ignored = true;
    };
  }, [refreshKey]);

  useEffect(() => {
    function handleHomeDataChanged() {
      setRefreshKey((value) => value + 1);
    }

    window.addEventListener(HOME_DATA_CHANGED_EVENT, handleHomeDataChanged);
    return () => {
      window.removeEventListener(HOME_DATA_CHANGED_EVENT, handleHomeDataChanged);
    };
  }, []);

  function refresh() {
    setState({ kind: "loading" });
    setRefreshKey((value) => value + 1);
  }

  const summary = state.kind === "ready" ? state.data : null;
  const spent = summary ? Number(summary.estimated_cost) : 0;
  const budget = summary ? Number(summary.total_demo_budget) : 0;
  const usagePercent = summary
    ? budget > 0
      ? Math.min(100, (spent / budget) * 100)
      : summary.demo_budget_reached
        ? 100
        : 0
    : 0;

  return (
    <section
      aria-labelledby="model-usage-summary-heading"
      className="rounded-lg border border-slate-200 bg-white p-5"
    >
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div>
          <h3
            id="model-usage-summary-heading"
            className="font-semibold text-slate-950"
          >
            模型调用总览
          </h3>
          <p className="mt-1 text-xs leading-5 text-slate-500">
            跨场次累计的调用、token 与估算费用；与全局预算使用同一账本。
          </p>
        </div>
        <button
          type="button"
          onClick={refresh}
          disabled={state.kind === "loading"}
          className="inline-flex items-center gap-1.5 rounded-md border border-slate-200 px-2.5 py-1.5 text-xs font-medium text-slate-600 transition hover:border-teal-300 hover:text-teal-800 disabled:cursor-wait disabled:opacity-60"
        >
          <RotateCcw
            className={`size-3.5 ${state.kind === "loading" ? "animate-spin" : ""}`}
            aria-hidden="true"
          />
          刷新
        </button>
      </div>

      {state.kind === "loading" && (
        <div className="mt-4 flex items-center gap-2 text-sm text-slate-500">
          <LoaderCircle className="size-4 animate-spin" aria-hidden="true" />
          正在汇总模型调用
        </div>
      )}

      {state.kind === "error" && (
        <p role="alert" className="mt-4 text-sm text-amber-700">
          {state.message}
        </p>
      )}

      {summary && (
        <>
          <div className="mt-5 grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
            <div className="rounded-md bg-slate-50 p-3">
              <p className="text-xs text-slate-500">累计调用</p>
              <p className="mt-1 text-2xl font-semibold text-slate-950">
                {formatInteger(summary.call_count)}
              </p>
              <p className="mt-1 text-xs text-slate-400">
                成功 {summary.success_count} / 失败 {summary.failed_count} ·{" "}
                {summary.session_count} 个场次
              </p>
            </div>
            <div className="rounded-md bg-slate-50 p-3">
              <p className="text-xs text-slate-500">Token 用量</p>
              <p className="mt-1 text-2xl font-semibold text-slate-950">
                {formatInteger(summary.input_tokens)} /{" "}
                {formatInteger(summary.output_tokens)}
              </p>
              <p className="mt-1 text-xs text-slate-400">输入 / 输出</p>
            </div>
            <div className="rounded-md bg-slate-50 p-3">
              <p className="text-xs text-slate-500">估算费用</p>
              <p className="mt-1 text-2xl font-semibold text-slate-950">
                {formatCost(summary.estimated_cost)}
              </p>
              <p className="mt-1 text-xs text-slate-400">
                总耗时 {formatDuration(summary.total_latency_ms)}
              </p>
            </div>
            <div className="rounded-md bg-slate-50 p-3">
              <p className="text-xs text-slate-500">演示预算余额</p>
              <p className="mt-1 text-2xl font-semibold text-slate-950">
                {formatCost(summary.remaining_demo_budget)}
              </p>
              <p className="mt-1 text-xs text-slate-400">
                总预算 {formatCost(summary.total_demo_budget)}
              </p>
            </div>
          </div>

          <div
            className="mt-4 h-2 overflow-hidden rounded-full bg-slate-100"
            role="progressbar"
            aria-label="演示预算使用进度"
            aria-valuemin={0}
            aria-valuemax={100}
            aria-valuenow={Math.round(usagePercent)}
          >
            <div
              className={`h-full rounded-full ${
                summary.demo_budget_reached ? "bg-amber-500" : "bg-teal-600"
              }`}
              style={{ width: `${usagePercent}%` }}
            />
          </div>
          <p className="mt-1.5 text-xs text-slate-500">
            {summary.demo_budget_reached
              ? "已到达总预算上限，后续模型调用会在发起前被拦截。"
              : `已使用 ${usagePercent.toFixed(1)}%，尚未到达总预算上限。`}
          </p>

          {summary.by_task_type.length === 0 ? (
            <p className="mt-4 text-sm text-slate-500">暂无模型调用记录。</p>
          ) : (
            <div className="mt-4 overflow-x-auto">
              <table className="w-full min-w-[520px] text-left text-sm">
                <caption className="sr-only">按任务类型汇总的模型调用</caption>
                <thead>
                  <tr className="text-xs text-slate-500">
                    <th scope="col" className="pb-2 font-medium">
                      任务类型
                    </th>
                    <th scope="col" className="pb-2 text-right font-medium">
                      调用（成功 / 失败）
                    </th>
                    <th scope="col" className="pb-2 text-right font-medium">
                      输入 / 输出 token
                    </th>
                    <th scope="col" className="pb-2 text-right font-medium">
                      估算费用
                    </th>
                    <th scope="col" className="pb-2 text-right font-medium">
                      耗时
                    </th>
                  </tr>
                </thead>
                <tbody>
                  {summary.by_task_type.map((group) => (
                    <tr
                      key={group.task_type}
                      className="border-t border-slate-100 text-slate-700"
                    >
                      <th scope="row" className="py-2 font-medium text-slate-800">
                        {taskTypeLabel(group.task_type)}
                      </th>
                      <td className="py-2 text-right">
                        {group.call_count}（{group.success_count} /{" "}
                        {group.failed_count}）
                      </td>
                      <td className="py-2 text-right">
                        {formatInteger(group.input_tokens)} /{" "}
                        {formatInteger(group.output_tokens)}
                      </td>
                      <td className="py-2 text-right">
                        {formatCost(group.estimated_cost)}
                      </td>
                      <td className="py-2 text-right">
                        {formatDuration(group.total_latency_ms)}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}

          <p className="mt-3 text-xs leading-5 text-slate-400">
            包含已软删除场次的调用，以及未创建场次的失败调用；费用只汇总已记录的估算值，不是供应商账单。
          </p>
        </>
      )}
    </section>
  );
}
