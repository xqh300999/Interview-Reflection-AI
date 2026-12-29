"use client";

import { useState } from "react";
import { AlertCircle, LoaderCircle, RotateCcw } from "lucide-react";

import {
  restoreQuestionGroup,
  type QuestionGroupResponse,
} from "@/lib/api";

export function DeletedQuestionGroupRow({
  group,
  onRestored,
}: {
  group: QuestionGroupResponse;
  onRestored: (group: QuestionGroupResponse) => void;
}) {
  const [restoring, setRestoring] = useState(false);
  const [error, setError] = useState("");

  const deletedAt = group.deleted_at
    ? new Date(group.deleted_at).toLocaleString("zh-CN", { hour12: false })
    : "";

  async function handleRestore() {
    setRestoring(true);
    setError("");
    try {
      const restored = await restoreQuestionGroup(group.id);
      onRestored(restored);
    } catch (requestError: unknown) {
      setError(
        requestError instanceof Error
          ? requestError.message
          : "恢复问题组失败，请检查后端服务后重试。",
      );
    } finally {
      setRestoring(false);
    }
  }

  return (
    <li className="px-5 py-4">
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div className="min-w-0 flex-1">
          <div className="flex flex-wrap items-center gap-2">
            <span className="text-xs font-medium text-slate-400">
              Q{group.group_no.toString().padStart(2, "0")}
            </span>
            <span className="rounded-md bg-slate-100 px-2 py-1 text-xs font-medium text-slate-500">
              已删除
            </span>
          </div>
          <p className="mt-2 text-sm font-medium leading-6 text-slate-700">
            {group.title}
          </p>
          <p className="mt-1 text-xs text-slate-500">
            {group.questions.length} 个问题
            {deletedAt ? ` · 删除于 ${deletedAt}` : ""}
          </p>
        </div>
        <button
          type="button"
          onClick={handleRestore}
          disabled={restoring}
          className="inline-flex items-center gap-1.5 rounded-md border border-slate-300 bg-white px-3 py-2 text-xs font-medium text-slate-600 transition hover:bg-slate-50 hover:text-slate-900 disabled:cursor-not-allowed disabled:opacity-60"
        >
          {restoring ? (
            <LoaderCircle className="size-3.5 animate-spin" aria-hidden="true" />
          ) : (
            <RotateCcw className="size-3.5" aria-hidden="true" />
          )}
          {restoring ? "正在恢复…" : "恢复问题组"}
        </button>
      </div>
      {error && (
        <p
          role="alert"
          className="mt-3 flex items-start gap-2 rounded-md bg-red-50 px-3 py-2 text-sm text-red-700"
        >
          <AlertCircle className="mt-0.5 size-4 shrink-0" aria-hidden="true" />
          {error}
        </p>
      )}
    </li>
  );
}
