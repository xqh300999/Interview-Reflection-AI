"use client";

import { useEffect, useState } from "react";

import { getReviewTasks } from "@/lib/api";

type ReviewMetricsState = {
  pending: number;
  masteredThisWeek: number;
};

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
  }, []);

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
      label: "本次模型调用",
      value: "--",
      detail: "接入分析后显示",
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
