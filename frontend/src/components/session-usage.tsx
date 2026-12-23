"use client";

import { useEffect, useState } from "react";
import { LoaderCircle } from "lucide-react";

import {
  getSessionUsage,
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

export function SessionUsage({ sessionId }: { sessionId: string }) {
  const [usage, setUsage] = useState<SessionUsageResponse | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    let ignored = false;

    getSessionUsage(sessionId)
      .then((response) => {
        if (!ignored) {
          setUsage(response);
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
        <span className="rounded-full bg-slate-100 px-3 py-1 text-xs text-slate-600">
          预算：{budgetLabel}
        </span>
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
          <p className="mt-1 text-xs text-slate-500">字符启发式估算</p>
        </div>
        <div className="rounded-md border border-slate-200 p-4">
          <p className="text-xs text-slate-500">累计耗时</p>
          <p className="mt-2 text-2xl font-semibold text-slate-950">
            {formatDuration(usage.total_latency_ms)}
          </p>
          <p className="mt-1 text-xs text-slate-500">仅统计 Mock 提取函数</p>
        </div>
        <div className="rounded-md border border-slate-200 p-4">
          <p className="text-xs text-slate-500">估算费用（记账单位）</p>
          <p className="mt-2 text-2xl font-semibold text-slate-950">
            {formatCost(usage.estimated_cost)}
          </p>
          <p className="mt-1 text-xs text-slate-500">Mock 调用未产生费用</p>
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
                    <p className="font-medium text-slate-800">{call.task_type}</p>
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
        当前调用来自 Mock 规则提取（mock-rule-v1）。Token
        按字符启发式估算，不是供应商 tokenizer 的精确计数；估算费用固定为
        0.000000，未产生真实扣费。预算设置与真实供应商计费尚未接入。
      </p>
    </section>
  );
}
