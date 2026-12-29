"use client";

import { useEffect, useState, type FormEvent } from "react";
import { AlertCircle, LoaderCircle, RotateCcw, Trash2 } from "lucide-react";

import {
  getSessions,
  purgeSession,
  restoreSession,
  type SessionListItem,
} from "@/lib/api";
import { HOME_DATA_CHANGED_EVENT } from "@/lib/home-data-events";

export function DeletedSessions() {
  const [sessions, setSessions] = useState<SessionListItem[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState("");
  const [restoringId, setRestoringId] = useState<string | null>(null);
  const [purgingId, setPurgingId] = useState<string | null>(null);
  const [purgeTargetId, setPurgeTargetId] = useState<string | null>(null);
  const [purgeTitle, setPurgeTitle] = useState("");
  const [actionError, setActionError] = useState("");

  useEffect(() => {
    let cancelled = false;

    function loadSessions() {
      setError("");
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
    }

    loadSessions();
    window.addEventListener(HOME_DATA_CHANGED_EVENT, loadSessions);

    return () => {
      cancelled = true;
      window.removeEventListener(HOME_DATA_CHANGED_EVENT, loadSessions);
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
      setPurgeTargetId(null);
      setPurgeTitle("");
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

  async function handlePurge(
    event: FormEvent<HTMLFormElement>,
    session: SessionListItem,
  ) {
    event.preventDefault();
    if (purgeTitle !== session.title) {
      return;
    }

    setPurgingId(session.id);
    setActionError("");
    try {
      await purgeSession(session.id, purgeTitle);
      setSessions((current) =>
        current.filter((item) => item.id !== session.id),
      );
      setPurgeTargetId(null);
      setPurgeTitle("");
    } catch (requestError: unknown) {
      setActionError(
        requestError instanceof Error
          ? requestError.message
          : "永久擦除复盘场次失败，请检查后端服务后重试。",
      );
    } finally {
      setPurgingId(null);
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
          整场删除会从复盘和练习入口隐藏，仍可恢复。永久擦除会移除转写、问题卡、回答、反思、重答和复习历史，且无法恢复；调用与估算费用记录只保留为不再关联场次的统计。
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
                <div className="flex flex-wrap items-center gap-2">
                  <button
                    type="button"
                    onClick={() => handleRestore(session.id)}
                    disabled={
                      restoringId !== null ||
                      purgingId !== null ||
                      purgeTargetId !== null
                    }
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
                  {purgeTargetId !== session.id && (
                    <button
                      type="button"
                      onClick={() => {
                        setActionError("");
                        setPurgeTargetId(session.id);
                        setPurgeTitle("");
                      }}
                      disabled={restoringId !== null || purgingId !== null}
                      className="inline-flex items-center gap-1.5 rounded-md border border-red-200 bg-white px-3 py-2 text-xs font-medium text-red-700 transition hover:bg-red-50 disabled:cursor-not-allowed disabled:opacity-60"
                    >
                      <Trash2 className="size-3.5" aria-hidden="true" />
                      永久擦除
                    </button>
                  )}
                </div>
              </div>
              {purgeTargetId === session.id && (
                <div className="mt-3 rounded-lg border border-red-200 bg-red-50 p-4">
                  <p className="flex items-start gap-2 text-sm font-semibold text-red-800">
                    <AlertCircle
                      className="mt-0.5 size-4 shrink-0"
                      aria-hidden="true"
                    />
                    此操作不可恢复
                  </p>
                  <p className="mt-2 text-sm leading-6 text-red-700">
                    永久擦除会移除原始转写、问题卡、回答、反思、重答和复习历史，但会保留脱钩后的调用与估算费用统计。
                  </p>
                  <form
                    onSubmit={(event) => void handlePurge(event, session)}
                    className="mt-3 space-y-2"
                  >
                    <label
                      htmlFor={`purge-title-${session.id}`}
                      className="block text-xs font-medium text-red-800"
                    >
                      输入上方场次标题以确认（{session.title}）
                    </label>
                    <input
                      id={`purge-title-${session.id}`}
                      type="text"
                      value={purgeTitle}
                      onChange={(event) => setPurgeTitle(event.target.value)}
                      disabled={purgingId !== null}
                      autoComplete="off"
                      placeholder="请输入完整标题"
                      className="w-full rounded-md border border-red-300 bg-white px-3 py-2 text-sm text-slate-800 outline-none placeholder:text-slate-400 focus:border-red-500 focus:ring-2 focus:ring-red-200 disabled:cursor-not-allowed disabled:opacity-60"
                    />
                    <div className="flex flex-wrap items-center gap-2">
                      <button
                        type="submit"
                        disabled={
                          purgeTitle !== session.title ||
                          purgingId !== null ||
                          restoringId !== null
                        }
                        className="inline-flex items-center gap-1.5 rounded-md border border-red-600 bg-red-600 px-3 py-2 text-xs font-medium text-white transition hover:bg-red-700 disabled:cursor-not-allowed disabled:opacity-50"
                      >
                        {purgingId === session.id ? (
                          <LoaderCircle
                            className="size-3.5 animate-spin"
                            aria-hidden="true"
                          />
                        ) : (
                          <Trash2 className="size-3.5" aria-hidden="true" />
                        )}
                        {purgingId === session.id
                          ? "正在永久擦除…"
                          : "确认永久擦除"}
                      </button>
                      <button
                        type="button"
                        onClick={() => {
                          setPurgeTargetId(null);
                          setPurgeTitle("");
                        }}
                        disabled={purgingId !== null}
                        className="rounded-md border border-slate-300 bg-white px-3 py-2 text-xs font-medium text-slate-600 transition hover:bg-slate-50 disabled:cursor-not-allowed disabled:opacity-60"
                      >
                        取消
                      </button>
                    </div>
                  </form>
                </div>
              )}
            </li>
          );
        })}
      </ul>
    </section>
  );
}
