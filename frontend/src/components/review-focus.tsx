"use client";

import { useEffect, useState } from "react";
import { Target } from "lucide-react";

import { getReviewFocus, type ReviewFocus as ReviewFocusItem } from "@/lib/api";

type ReviewFocusState =
  | { kind: "loading" }
  | { kind: "error" }
  | { kind: "ready"; items: ReviewFocusItem[] };

type ReviewFocusProps = {
  refreshKey?: number;
};

export function ReviewFocus({ refreshKey = 0 }: ReviewFocusProps) {
  const [state, setState] = useState<ReviewFocusState>({ kind: "loading" });
  const [reloadNonce, setReloadNonce] = useState(0);

  useEffect(() => {
    let ignored = false;

    getReviewFocus()
      .then((items) => {
        if (!ignored) {
          setState({ kind: "ready", items });
        }
      })
      .catch(() => {
        if (!ignored) {
          setState({ kind: "error" });
        }
      });

    return () => {
      ignored = true;
    };
  }, [refreshKey, reloadNonce]);

  function reloadFocus() {
    setState({ kind: "loading" });
    setReloadNonce((value) => value + 1);
  }

  const items = state.kind === "ready" ? state.items : [];
  const maxHighSeverity = Math.max(
    1,
    ...items.map((item) => item.high_severity_unmastered_count),
  );

  return (
    <section
      aria-labelledby="review-focus-title"
      className="rounded-lg border border-slate-200 bg-white p-5"
    >
      <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
        <div>
          <h2
            id="review-focus-title"
            className="flex items-center gap-2 text-base font-semibold text-slate-950"
          >
            <Target className="size-4 text-teal-700" aria-hidden="true" />
            复习重点
          </h2>
          <p className="mt-1 text-sm leading-6 text-slate-500">
            按考察方向汇总尚未掌握的问题；严重度高、未掌握多的方向排在前面。这是学习优先级，不是 AI 能力评分。
          </p>
        </div>
        <button
          type="button"
          onClick={reloadFocus}
          disabled={state.kind === "loading"}
          className="shrink-0 rounded-md border border-slate-200 px-3 py-2 text-xs font-medium text-slate-700 transition hover:bg-slate-50 disabled:cursor-not-allowed disabled:opacity-60"
        >
          刷新重点
        </button>
      </div>

      <div className="mt-4" aria-live="polite">
        {state.kind === "loading" ? (
          <p className="text-sm text-slate-500">正在汇总尚未掌握的复习重点…</p>
        ) : null}
        {state.kind === "error" ? (
          <div
            role="alert"
            className="rounded-md border border-amber-200 bg-amber-50 px-4 py-3 text-sm text-amber-800"
          >
            复习重点加载失败，请稍后重试。
          </div>
        ) : null}
        {state.kind === "ready" && items.length === 0 ? (
          <p className="rounded-md border border-dashed border-slate-200 px-4 py-4 text-sm leading-6 text-slate-500">
            目前没有仍未掌握的复习任务。导入带考察方向的问题并把它们标记为已掌握后，新的重点会出现在这里。
          </p>
        ) : null}
        {items.length > 0 ? (
          <ol className="space-y-3">
            {items.map((item) => (
              <li key={item.code}>
                <div className="flex items-baseline justify-between gap-4">
                  <span className="text-sm font-medium text-slate-800">
                    {item.label}
                  </span>
                  <span className="shrink-0 text-xs text-slate-500">
                    {item.unmastered_count} 个未掌握 ·{" "}
                    {item.high_severity_unmastered_count} 个高严重度 ·{" "}
                    {item.session_count} 个场次
                  </span>
                </div>
                <div className="mt-1.5 h-1.5 overflow-hidden rounded-full bg-slate-100">
                  <div
                    className="h-full rounded-full bg-amber-500"
                    style={{
                      width: `${Math.max(
                        8,
                        Math.round(
                          (item.high_severity_unmastered_count /
                            maxHighSeverity) *
                            100,
                        ),
                      )}%`,
                    }}
                  />
                </div>
                <p className="mt-1.5 text-xs text-slate-400">
                  待复习 {item.pending_count} · 先跳过 {item.skipped_count} ·
                  共 {item.question_count} 个问题
                </p>
              </li>
            ))}
          </ol>
        ) : null}
      </div>
      <p className="mt-4 text-xs leading-5 text-slate-400">
        “未掌握”包括待复习和先跳过；严重度 4–5 计为高严重度。只统计未删除的场次、问题组和问题。
      </p>
    </section>
  );
}
