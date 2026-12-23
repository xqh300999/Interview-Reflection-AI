"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { History, LoaderCircle } from "lucide-react";

import {
  getReviewHistory,
  type ReviewHistoryEntry,
  type ReviewStatus,
} from "@/lib/api";

const STATUS_LABELS: Record<ReviewStatus, string> = {
  pending: "待复习",
  completed: "已掌握",
  skipped: "先跳过",
};

const STATUS_CLASSES: Record<ReviewStatus, string> = {
  pending: "bg-amber-50 text-amber-700",
  completed: "bg-teal-50 text-teal-700",
  skipped: "bg-slate-100 text-slate-600",
};

function parseApiDate(value: string): Date {
  return new Date(/(?:Z|[+-]\d{2}:\d{2})$/i.test(value) ? value : `${value}Z`);
}

function formatDate(value: string): string {
  const date = parseApiDate(value);
  if (Number.isNaN(date.getTime())) {
    return "时间未知";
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

type ReviewHistoryProps = {
  refreshKey?: number;
};

export function ReviewHistory({ refreshKey = 0 }: ReviewHistoryProps) {
  const [entries, setEntries] = useState<ReviewHistoryEntry[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [loadError, setLoadError] = useState("");
  const [reloadNonce, setReloadNonce] = useState(0);

  useEffect(() => {
    let ignored = false;

    getReviewHistory()
      .then((loadedEntries) => {
        if (!ignored) {
          setEntries(loadedEntries);
          setLoadError("");
        }
      })
      .catch((requestError: unknown) => {
        if (!ignored) {
          setLoadError(
            requestError instanceof Error
              ? requestError.message
              : "加载复习历史失败",
          );
        }
      })
      .finally(() => {
        if (!ignored) {
          setIsLoading(false);
        }
      });

    return () => {
      ignored = true;
    };
  }, [refreshKey, reloadNonce]);

  function reloadHistory() {
    setLoadError("");
    setIsLoading(true);
    setReloadNonce((value) => value + 1);
  }

  return (
    <section
      aria-label="复习历史"
      aria-busy={isLoading}
      className="rounded-lg border border-slate-200 bg-white"
    >
      <div className="flex flex-col gap-3 border-b border-slate-100 p-5 sm:flex-row sm:items-start sm:justify-between">
        <div>
          <h2 className="flex items-center gap-2 text-base font-semibold text-slate-950">
            <History className="size-4 text-teal-700" aria-hidden="true" />
            最近复习记录
          </h2>
          <p className="mt-1 text-xs leading-5 text-slate-500">
            每次标记已掌握、先跳过或重新待复习都会留下一条快照；被软删除的场次、问题组或问题暂不显示。
          </p>
        </div>
        <button
          type="button"
          onClick={reloadHistory}
          disabled={isLoading}
          className="inline-flex items-center justify-center gap-1.5 rounded-md border border-slate-200 px-3 py-2 text-xs font-medium text-slate-600 transition hover:bg-slate-50 disabled:cursor-not-allowed disabled:opacity-60"
        >
          {isLoading ? (
            <LoaderCircle className="size-3.5 animate-spin" aria-hidden="true" />
          ) : null}
          {isLoading ? "刷新中" : "刷新"}
        </button>
      </div>

      <div className="p-5">
        {loadError ? (
          <div
            role="alert"
            className="rounded-md border border-amber-200 bg-amber-50 px-4 py-3 text-sm text-amber-800"
          >
            <p>{loadError}</p>
            <button
              type="button"
              onClick={reloadHistory}
              className="mt-2 text-xs font-medium underline underline-offset-2"
            >
              重新加载
            </button>
          </div>
        ) : null}

        {isLoading && entries.length === 0 ? (
          <div className="flex min-h-20 items-center justify-center gap-2 text-sm text-slate-500">
            <LoaderCircle className="size-4 animate-spin" aria-hidden="true" />
            正在加载最近复习记录
          </div>
        ) : null}

        {!isLoading && !loadError && entries.length === 0 ? (
          <p className="text-sm leading-6 text-slate-500">
            还没有复习记录。对任意问题标记一次「已掌握」「先跳过」或「重新待复习」后，这里会显示这次操作。
          </p>
        ) : null}

        {entries.length > 0 ? (
          <ol className="divide-y divide-slate-100">
            {entries.map((entry) => (
              <li key={entry.id} className="py-4 first:pt-0 last:pb-0">
                <div className="flex flex-wrap items-center gap-x-3 gap-y-1 text-xs">
                  <span
                    className={`rounded-full px-2.5 py-1 font-medium ${STATUS_CLASSES[entry.result]}`}
                  >
                    {STATUS_LABELS[entry.result]}
                  </span>
                  <time className="text-slate-500" dateTime={entry.reviewed_at}>
                    {formatDate(entry.reviewed_at)}
                  </time>
                  {entry.self_rating !== null ? (
                    <span className="text-slate-500">
                      自评 {entry.self_rating}/5
                    </span>
                  ) : null}
                </div>

                <p className="mt-2 whitespace-pre-wrap text-sm leading-6 font-medium text-slate-900">
                  {entry.question.question_text}
                </p>

                <div className="mt-2 flex flex-wrap items-center gap-x-2 gap-y-1 text-xs text-slate-500">
                  <span>
                    问题组 #{entry.group.group_no} · {entry.group.title}
                  </span>
                  <span aria-hidden="true">·</span>
                  <Link
                    href={`/sessions/${entry.session.id}`}
                    className="font-medium text-teal-700 hover:text-teal-800"
                  >
                    {entry.session.title}
                  </Link>
                  <span aria-hidden="true">·</span>
                  <span>
                    安排在 {entry.interval_days} 天后到期：
                    {formatDate(entry.due_at)}
                  </span>
                </div>
              </li>
            ))}
          </ol>
        ) : null}
      </div>
    </section>
  );
}
