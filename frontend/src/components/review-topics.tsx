"use client";

import { useEffect, useState } from "react";

import { getReviewTopics, type ReviewTopic } from "@/lib/api";

type ReviewTopicsState =
  | { kind: "loading" }
  | { kind: "error" }
  | { kind: "ready"; topics: ReviewTopic[] };

export function ReviewTopics() {
  const [state, setState] = useState<ReviewTopicsState>({ kind: "loading" });
  const [reloadNonce, setReloadNonce] = useState(0);

  useEffect(() => {
    let ignored = false;

    getReviewTopics()
      .then((topics) => {
        if (!ignored) {
          setState({ kind: "ready", topics });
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
  }, [reloadNonce]);

  function reloadTopics() {
    setState({ kind: "loading" });
    setReloadNonce((value) => value + 1);
  }

  const topics = state.kind === "ready" ? state.topics : [];
  const maxCount = Math.max(1, ...topics.map((topic) => topic.question_count));

  return (
    <section
      aria-labelledby="review-topics-title"
      className="mb-5 rounded-lg border border-slate-200 bg-white p-5"
    >
      <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
        <div>
          <h2
            id="review-topics-title"
            className="text-base font-semibold text-slate-950"
          >
            跨场次高频主题
          </h2>
          <p className="mt-1 text-sm leading-6 text-slate-500">
            按问题意图标签汇总活动问题，只展示至少出现在两个场次的主题；它表示出现频次，不是掌握度或能力评分。
          </p>
        </div>
        <button
          type="button"
          onClick={reloadTopics}
          disabled={state.kind === "loading"}
          className="shrink-0 rounded-md border border-slate-200 px-3 py-2 text-xs font-medium text-slate-700 transition hover:bg-slate-50 disabled:cursor-not-allowed disabled:opacity-60"
        >
          重新统计
        </button>
      </div>

      <div className="mt-4" aria-live="polite">
        {state.kind === "loading" ? (
          <p className="text-sm text-slate-500">正在统计活动问题主题…</p>
        ) : null}
        {state.kind === "error" ? (
          <div
            role="alert"
            className="rounded-md border border-amber-200 bg-amber-50 px-4 py-3 text-sm text-amber-800"
          >
            主题统计加载失败，请稍后重试。
          </div>
        ) : null}
        {state.kind === "ready" && topics.length === 0 ? (
          <p className="rounded-md border border-dashed border-slate-200 px-4 py-4 text-sm leading-6 text-slate-500">
            还没有跨场次的重复主题。至少保留两场活动复盘，且不同场次的问题带有相同意图标签时，这里才会出现汇总。
          </p>
        ) : null}
        {topics.length > 0 ? (
          <ol className="space-y-3">
            {topics.map((topic) => (
              <li key={topic.code}>
                <div className="flex items-baseline justify-between gap-4">
                  <span className="text-sm font-medium text-slate-800">
                    {topic.label}
                  </span>
                  <span className="shrink-0 text-xs text-slate-500">
                    {topic.question_count} 个问题 · {topic.session_count} 个场次
                  </span>
                </div>
                <div className="mt-1.5 h-1.5 overflow-hidden rounded-full bg-slate-100">
                  <div
                    className="h-full rounded-full bg-teal-600"
                    style={{
                      width: `${Math.max(
                        8,
                        Math.round(
                          (topic.question_count / maxCount) * 100,
                        ),
                      )}%`,
                    }}
                  />
                </div>
              </li>
            ))}
          </ol>
        ) : null}
      </div>
      <p className="mt-4 text-xs leading-5 text-slate-400">
        只统计未删除的场次、问题组和问题；同一题的重复标签只计一次，已掌握或跳过的任务不参与另外的扣减。
      </p>
    </section>
  );
}
