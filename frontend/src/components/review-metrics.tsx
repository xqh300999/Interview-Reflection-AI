"use client";

import { useEffect, useState } from "react";

import {
  getReviewTasks,
  getSessions,
  getSessionUsage,
  type SessionUsageResponse,
} from "@/lib/api";
import { HOME_DATA_CHANGED_EVENT } from "@/lib/home-data-events";

type ReviewMetricsState = {
  pending: number;
  masteredThisWeek: number;
};

type UsageState =
  | { kind: "loading" }
  | { kind: "empty" }
  | { kind: "error" }
  | { kind: "ready"; usage: SessionUsageResponse };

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

function parseApiDate(value: string): Date {
  return new Date(/(?:Z|[+-]\d{2}:\d{2})$/i.test(value) ? value : `${value}Z`);
}

function startOfCurrentWeek(now: Date): Date {
  const start = new Date(now);
  start.setHours(0, 0, 0, 0);
  start.setDate(start.getDate() - ((start.getDay() + 6) % 7));
  return start;
}

export function ReviewMetrics() {
  const [metrics, setMetrics] = useState<ReviewMetricsState | null>(null);
  const [hasError, setHasError] = useState(false);
  const [usageState, setUsageState] = useState<UsageState>({ kind: "loading" });
  const [refreshKey, setRefreshKey] = useState(0);

  useEffect(() => {
    let ignored = false;

    getReviewTasks()
      .then((tasks) => {
        if (ignored) {
          return;
        }
        const now = new Date();
        const weekStart = startOfCurrentWeek(now);
        setMetrics({
          pending: tasks.filter((task) => task.status === "pending").length,
          masteredThisWeek: tasks.filter(
            (task) =>
              task.status === "completed" &&
              task.last_reviewed_at !== null &&
              parseApiDate(task.last_reviewed_at) >= weekStart,
          ).length,
        });
      })
      .catch(() => {
        if (!ignored) {
          setHasError(true);
        }
      });

    return () => {
      ignored = true;
    };
  }, [refreshKey]);

  useEffect(() => {
    let ignored = false;

    getSessions()
      .then(async (sessions) => {
        if (ignored) {
          return;
        }
        const latest = sessions[0];
        if (!latest) {
          setUsageState({ kind: "empty" });
          return;
        }
        try {
          const usage = await getSessionUsage(latest.id);
          if (!ignored) {
            setUsageState({ kind: "ready", usage });
          }
        } catch {
          if (!ignored) {
            setUsageState({ kind: "error" });
          }
        }
      })
      .catch(() => {
        if (!ignored) {
          setUsageState({ kind: "error" });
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

  const usageValue =
    usageState.kind === "ready" ? String(usageState.usage.call_count) : "--";
  const usageDetail =
    usageState.kind === "loading"
      ? "正在读取最近场次"
      : usageState.kind === "empty"
        ? "尚无复盘场次"
        : usageState.kind === "error"
          ? "调用记录加载失败"
          : usageState.usage.call_count === 0
            ? "该场次暂无调用记录"
            : `输入 ${usageState.usage.input_tokens} / 输出 ${usageState.usage.output_tokens} token · ${formatDuration(usageState.usage.total_latency_ms)} · 估算费用 ${formatCost(usageState.usage.estimated_cost)}`;

  const cards = [
    {
      label: "待复习问题",
      value: metrics ? String(metrics.pending) : "--",
      detail: hasError
        ? "复习任务加载失败"
        : metrics
          ? "来自当前活跃问题卡"
          : "正在读取复习任务",
    },
    {
      label: "本周已掌握",
      value: metrics ? String(metrics.masteredThisWeek) : "--",
      detail: hasError
        ? "复习任务加载失败"
        : metrics
          ? "自本周一以来的已掌握标记"
          : "正在读取复习任务",
    },
    {
      label: "最近场次模型调用",
      value: usageValue,
      detail: usageDetail,
    },
  ];

  return (
    <div className="grid gap-4 md:grid-cols-3">
      {cards.map((card) => (
        <div
          key={card.label}
          className="rounded-lg border border-slate-200 bg-white p-5"
        >
          <p className="text-sm text-slate-500">{card.label}</p>
          <p className="mt-3 text-3xl font-semibold text-slate-950">{card.value}</p>
          <p className="mt-2 text-xs text-slate-400">{card.detail}</p>
        </div>
      ))}
    </div>
  );
}
