"use client";

import { useEffect, useState, type FormEvent } from "react";
import { LoaderCircle } from "lucide-react";

import {
  getSessionUsage,
  updateSessionBudget,
  type ModelUsageRecord,
  type SessionUsageResponse,
} from "@/lib/api";

function formatDuration(milliseconds: number): string {
  if (milliseconds < 1000) {
    return `${milliseconds} ms`;
  }
  return `${(milliseconds / 1000).toFixed(2)} s`;
}

function formatCost(value: string): string {
  const parsed = Number(value);
  return Number.isFinite(parsed) ? parsed.toFixed(6) : value;
}

function formatApiDate(value: string): string {
  const date = new Date(
    /(?:Z|[+-]\d{2}:\d{2})$/i.test(value) ? value : `${value}Z`,
  );
  return date.toLocaleString("zh-CN", {
    month: "2-digit",
    day: "2-digit",
    hour: "2-digit",
    minute: "2-digit",
    hour12: false,
  });
}

function usageStatusLabel(status: ModelUsageRecord["status"]): string {
  if (status === "success") {
    return "成功";
  }
  if (status === "failed") {
    return "失败";
  }
  return status;
}

const TASK_TYPE_LABELS: Record<string, string> = {
  extraction: "问题提取",
  asr_transcription: "语音转写",
  transcript_review: "转写审核",
  comparison: "答案对比",
  diagnosis: "复盘诊断",
};

export function SessionUsage({ sessionId }: { sessionId: string }) {
  const [usage, setUsage] = useState<SessionUsageResponse | null>(null);
  const [error, setError] = useState("");
  const [budgetInput, setBudgetInput] = useState("");
  const [budgetBusy, setBudgetBusy] = useState(false);
  const [budgetError, setBudgetError] = useState("");
  const [budgetNotice, setBudgetNotice] = useState("");

  useEffect(() => {
    let ignored = false;

    getSessionUsage(sessionId)
      .then((response) => {
        if (!ignored) {
          setUsage(response);
          setBudgetInput(response.budget_limit ?? "");
        }
      })
      .catch((requestError: unknown) => {
        if (!ignored) {
          setError(
            requestError instanceof Error
              ? requestError.message
              : "加载模型调用记录失败",
          );
        }
      });

    return () => {
      ignored = true;
    };
  }, [sessionId]);

  async function saveBudget(budgetLimit: string | null) {
    setBudgetBusy(true);
    setBudgetError("");
    setBudgetNotice("");
    try {
      const updated = await updateSessionBudget(sessionId, budgetLimit);
      setUsage(updated);
      setBudgetInput(updated.budget_limit ?? "");
      setBudgetNotice(
        budgetLimit === null ? "预算上限已清除。" : "预算上限已保存。",
      );
    } catch (requestError: unknown) {
      setBudgetError(
        requestError instanceof Error
          ? requestError.message
          : "保存预算上限失败",
      );
    } finally {
      setBudgetBusy(false);
    }
  }

  function handleBudgetSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const trimmed = budgetInput.trim();
    if (!/^\d{1,6}(?:\.\d{1,6})?$/.test(trimmed)) {
      setBudgetNotice("");
      setBudgetError("请输入 0 到 999999.999999 之间、最多 6 位小数的金额。");
      return;
    }
    void saveBudget(trimmed);
  }

  if (error) {
    return (
      <section
        aria-labelledby="session-usage-heading"
        className="mb-6 rounded-lg border border-amber-200 bg-amber-50 p-5"
      >
        <h2
          id="session-usage-heading"
          className="text-base font-semibold text-slate-900"
        >
          模型调用与估算
        </h2>
        <p role="alert" className="mt-2 text-sm text-amber-800">
          {error}
        </p>
      </section>
    );
  }

  if (!usage) {
    return (
      <section
        aria-labelledby="session-usage-heading"
        className="mb-6 flex items-center gap-2 rounded-lg border border-slate-200 bg-white p-5 text-sm text-slate-500"
      >
        <LoaderCircle className="size-4 animate-spin" aria-hidden="true" />
        <h2 id="session-usage-heading">模型调用与估算</h2>
        <span>正在读取调用记录…</span>
      </section>
    );
  }

  const budgetLabel =
    usage.budget_limit === null
      ? "未配置，不计算预算状态"
      : `${formatCost(usage.budget_limit)}（${
          usage.budget_exceeded ? "已超出" : "未超出"
        }）`;

  return (
    <section
      aria-labelledby="session-usage-heading"
      className="mb-6 rounded-lg border border-slate-200 bg-white p-5"
    >
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div>
          <h2
            id="session-usage-heading"
            className="text-base font-semibold text-slate-900"
          >
            模型调用与估算
          </h2>
          <p className="mt-1 text-sm text-slate-500">
            记录每次调用的 token、耗时和估算费用，不保存提示词、转写原文或模型原始输出。
          </p>
        </div>
        <div className="flex flex-wrap gap-2">
          <span className="rounded-full bg-slate-100 px-3 py-1 text-xs text-slate-600">
            预算：{budgetLabel}
          </span>
          <span
            className={`rounded-full px-3 py-1 text-xs ${
              usage.next_model_call_allowed
                ? "bg-teal-50 text-teal-700"
                : "bg-red-50 text-red-700"
            }`}
          >
            下一次调用：{usage.next_model_call_allowed ? "允许" : "已阻止"}
          </span>
        </div>
      </div>

      <form
        onSubmit={handleBudgetSubmit}
        aria-label="设置单场预算上限"
        className="mt-4 rounded-md border border-slate-200 bg-slate-50 p-4"
      >
        <label
          htmlFor="session-budget-input"
          className="text-sm font-medium text-slate-800"
        >
          单场估算预算上限
        </label>
        <div className="mt-2 flex flex-wrap items-center gap-2">
          <input
            id="session-budget-input"
            type="text"
            inputMode="decimal"
            autoComplete="off"
            value={budgetInput}
            onChange={(event) => setBudgetInput(event.target.value)}
            placeholder="例如 0.01"
            disabled={budgetBusy}
            aria-describedby="session-budget-help"
            className="w-44 rounded-md border border-slate-300 bg-white px-3 py-1.5 text-sm text-slate-900 outline-none focus:border-teal-500 disabled:opacity-60"
          />
          <button
            type="submit"
            disabled={budgetBusy}
            className="rounded-md bg-slate-900 px-3 py-1.5 text-sm font-medium text-white disabled:opacity-60"
          >
            {budgetBusy ? "保存中…" : "保存预算"}
          </button>
          {usage.budget_limit !== null && (
            <button
              type="button"
              disabled={budgetBusy}
              onClick={() => void saveBudget(null)}
              className="rounded-md border border-slate-300 bg-white px-3 py-1.5 text-sm font-medium text-slate-700 disabled:opacity-60"
            >
              清除上限
            </button>
          )}
        </div>
        <p
          id="session-budget-help"
          className="mt-2 text-xs leading-5 text-slate-500"
        >
          按已记录调用的估算费用（记账单位）比较，严格大于上限才标记“已超出”。这是手动观测阈值，不参与调用前硬性拦截；调用前硬上限见下方。
        </p>
        {budgetError && (
          <p role="alert" className="mt-2 text-xs text-red-700">
            {budgetError}
          </p>
        )}
        {budgetNotice && (
          <p role="status" className="mt-2 text-xs text-teal-700">
            {budgetNotice}
          </p>
        )}
      </form>

      <div className="mt-4 rounded-md border border-slate-200 bg-slate-50 px-4 py-3 text-sm text-slate-700">
        <p className="font-medium text-slate-900">调用前硬上限</p>
        <p className="mt-1 text-xs leading-5 text-slate-600">
          本场调用 {usage.call_count} / {usage.model_call_limit} 次；本场估算费用{" "}
          {formatCost(usage.estimated_cost)} / {formatCost(usage.model_cost_limit)}
          ；演示累计 {formatCost(usage.total_demo_estimated_cost)} /{" "}
          {formatCost(usage.total_demo_budget)}。
        </p>
        {!usage.next_model_call_allowed &&
          usage.next_model_call_block_reason && (
            <p
              role="status"
              className="mt-2 text-xs font-medium text-red-700"
            >
              {usage.next_model_call_block_reason}
            </p>
          )}
      </div>

      <div className="mt-4 grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
        <div className="rounded-md border border-slate-200 p-4">
          <p className="text-xs text-slate-500">调用次数</p>
          <p className="mt-2 text-2xl font-semibold text-slate-950">
            {usage.call_count}
          </p>
          <p className="mt-1 text-xs text-slate-500">
            成功 {usage.success_count} · 失败 {usage.failed_count}
          </p>
        </div>
        <div className="rounded-md border border-slate-200 p-4">
          <p className="text-xs text-slate-500">Token（输入 / 输出）</p>
          <p className="mt-2 text-2xl font-semibold text-slate-950">
            {usage.input_tokens} / {usage.output_tokens}
          </p>
          <p className="mt-1 text-xs text-slate-500">按调用来源记录</p>
        </div>
        <div className="rounded-md border border-slate-200 p-4">
          <p className="text-xs text-slate-500">累计耗时</p>
          <p className="mt-2 text-2xl font-semibold text-slate-950">
            {formatDuration(usage.total_latency_ms)}
          </p>
          <p className="mt-1 text-xs text-slate-500">问题提取与转写记录</p>
        </div>
        <div className="rounded-md border border-slate-200 p-4">
          <p className="text-xs text-slate-500">估算费用（记账单位）</p>
          <p className="mt-2 text-2xl font-semibold text-slate-950">
            {formatCost(usage.estimated_cost)}
          </p>
          <p className="mt-1 text-xs text-slate-500">按本地单价估算，非账单</p>
        </div>
      </div>

      {usage.calls.length === 0 ? (
        <p className="mt-4 rounded-md bg-slate-50 px-4 py-3 text-sm text-slate-500">
          这场复盘尚无模型调用记录。历史场次不会回填或伪造用量。
        </p>
      ) : (
        <div className="mt-4 overflow-x-auto">
          <table className="w-full min-w-[720px] text-left text-sm">
            <caption className="sr-only">每次模型调用记录</caption>
            <thead className="border-b border-slate-200 text-xs text-slate-500">
              <tr>
                <th className="px-2 py-2 font-medium">时间</th>
                <th className="px-2 py-2 font-medium">任务 / 模型</th>
                <th className="px-2 py-2 font-medium">Token（输入 / 输出）</th>
                <th className="px-2 py-2 font-medium">耗时</th>
                <th className="px-2 py-2 font-medium">估算费用</th>
                <th className="px-2 py-2 font-medium">状态</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {usage.calls.map((call) => (
                <tr key={call.id} className="align-top">
                  <td className="whitespace-nowrap px-2 py-3 text-xs text-slate-500">
                    {formatApiDate(call.created_at)}
                  </td>
                  <td className="px-2 py-3">
                    <p className="font-medium text-slate-800">
                      {TASK_TYPE_LABELS[call.task_type] ?? call.task_type}
                    </p>
                    <p className="mt-0.5 text-xs text-slate-500">
                      {call.provider} / {call.model_name}
                    </p>
                  </td>
                  <td className="whitespace-nowrap px-2 py-3 text-slate-700">
                    {call.input_tokens} / {call.output_tokens}
                  </td>
                  <td className="whitespace-nowrap px-2 py-3 text-slate-700">
                    {formatDuration(call.latency_ms)}
                  </td>
                  <td className="whitespace-nowrap px-2 py-3 text-slate-700">
                    {formatCost(call.estimated_cost)}
                  </td>
                  <td className="px-2 py-3">
                    <p
                      className={
                        call.status === "failed"
                          ? "font-medium text-red-700"
                          : "font-medium text-teal-700"
                      }
                    >
                      {usageStatusLabel(call.status)}
                    </p>
                    {call.error_message && (
                      <p className="mt-1 max-w-xs text-xs text-red-700">
                        {call.error_message}
                      </p>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      <p className="mt-4 text-xs leading-5 text-slate-500">
        调用记录包含问题提取和语音反思转写。真实调用 token 取上游 usage，
        ASR 暂无单价故费用记 0；Mock 提取为字符启发式估算。触发硬上限后，
        下一次问题提取或转写会在调用前收到 429。估算费用不是供应商账单。
      </p>
    </section>
  );
}
