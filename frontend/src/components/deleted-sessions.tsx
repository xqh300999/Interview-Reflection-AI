"use client";

import { useEffect, useState } from "react";
import { AlertCircle, LoaderCircle, RotateCcw } from "lucide-react";

import { getSessions, restoreSession, type SessionListItem } from "@/lib/api";

export function DeletedSessions() {
  const [sessions, setSessions] = useState<SessionListItem[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState("");
  const [restoringId, setRestoringId] = useState<string | null>(null);
  const [actionError, setActionError] = useState("");

  useEffect(() => {
    let cancelled = false;

    getSessions(true)
      .then((allSessions) => {
        if (!cancelled) {
          setSessions(allSessions.filter((session) => session.deleted_at));
        }
      })
      .catch((requestError: unknown) => {
        if (!cancelled) {
          setError(
            requestError instanceof Error
              ? requestError.message
              : "加载已删除的场次失败",
          );
        }
      })
      .finally(() => {
        if (!cancelled) {
          setIsLoading(false);
        }
      });

    return () => {
      cancelled = true;
    };
  }, []);

  async function handleRestore(sessionId: string) {
    setRestoringId(sessionId);
    setActionError("");
    try {
      await restoreSession(sessionId);
      setSessions((current) =>
        current.filter((session) => session.id !== sessionId),
      );
    } catch (requestError: unknown) {
      setActionError(
        requestError instanceof Error
          ? requestError.message
          : "恢复复盘场次失败，请检查后端服务后重试。",
      );
    } finally {
      setRestoringId(null);
    }
  }

  if (isLoading) {
    return null;
  }

  if (error) {
    return (
      <p role="alert" className="mt-6 text-sm text-amber-700">
        无法读取已删除的场次：{error}
      </p>
    );
  }

  if (sessions.length === 0) {
    return null;
  }

  return (
    <section
      className="mt-6 overflow-hidden rounded-lg border border-slate-200 bg-slate-100/70"
      aria-labelledby="deleted-sessions-heading"
    >
      <div className="border-b border-slate-200 px-5 py-4">
        <h2
          id="deleted-sessions-heading"
          className="text-base font-semibold text-slate-800"
        >
          已删除的场次（{sessions.length}）
        </h2>
        <p className="mt-1 text-sm leading-6 text-slate-500">
          整场删除只会从复盘和练习入口隐藏，原始内容仍然保留。恢复场次后，之前单独删除的问题组或问题不会自动恢复。
        </p>
      </div>
      {actionError && (
        <p
          role="alert"
          className="mx-5 mt-4 flex items-start gap-2 rounded-md bg-red-50 px-3 py-2 text-sm text-red-700"
        >
          <AlertCircle className="mt-0.5 size-4 shrink-0" aria-hidden="true" />
          {actionError}
        </p>
      )}
      <ul className="divide-y divide-slate-200">
        {sessions.map((session) => {
          const deletedAt = session.deleted_at
            ? new Date(session.deleted_at).toLocaleString("zh-CN", {
                hour12: false,
              })
            : "";
          const createdAt = new Date(session.created_at).toLocaleString("zh-CN", {
            hour12: false,
          });

          return (
            <li key={session.id} className="px-5 py-4">
              <div className="flex flex-wrap items-start justify-between gap-3">
                <div className="min-w-0 flex-1">
                  <div className="flex flex-wrap items-center gap-2">
                    <span className="font-medium text-slate-800">
                      {session.title}
                    </span>
                    <span className="rounded-md bg-slate-100 px-2 py-1 text-xs font-medium text-slate-500">
                      已删除
                    </span>
                  </div>
                  <p className="mt-1 text-xs text-slate-500">
                    创建于 {createdAt}
                    {deletedAt ? ` · 删除于 ${deletedAt}` : ""}
                  </p>
                </div>
                <button
                  type="button"
                  onClick={() => handleRestore(session.id)}
                  disabled={restoringId !== null}
                  className="inline-flex items-center gap-1.5 rounded-md border border-slate-300 bg-white px-3 py-2 text-xs font-medium text-slate-600 transition hover:bg-slate-50 hover:text-slate-900 disabled:cursor-not-allowed disabled:opacity-60"
                >
                  {restoringId === session.id ? (
                    <LoaderCircle
                      className="size-3.5 animate-spin"
                      aria-hidden="true"
                    />
                  ) : (
                    <RotateCcw className="size-3.5" aria-hidden="true" />
                  )}
                  {restoringId === session.id ? "正在恢复…" : "恢复场次"}
                </button>
              </div>
            </li>
          );
        })}
      </ul>
    </section>
  );
}
