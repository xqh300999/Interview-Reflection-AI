"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { AlertCircle, ArrowLeft, Download, LoaderCircle, Trash2 } from "lucide-react";

import {
  deleteSession,
  getSession,
  sessionExportUrl,
  type QuestionGroupResponse,
  type SessionResponse,
} from "@/lib/api";
import { SessionUsage } from "@/components/session-usage";
import { DeletedQuestionGroupRow } from "./deleted-question-group-row";
import { QuestionGroupCard } from "./question-group-card";
import { SessionAudio } from "./session-audio";
import { SessionDiagnosis } from "./session-diagnosis";

export function SessionDetail({ sessionId }: { sessionId: string }) {
  const router = useRouter();
  const [session, setSession] = useState<SessionResponse | null>(null);
  const [error, setError] = useState("");
  const [isConfirmingDelete, setIsConfirmingDelete] = useState(false);
  const [isDeleting, setIsDeleting] = useState(false);
  const [deleteError, setDeleteError] = useState("");
  const [usageRevision, setUsageRevision] = useState(0);
  const audioStatus = session?.audio?.status;

  useEffect(() => {
    getSession(sessionId, true)
      .then(setSession)
      .catch((requestError: unknown) => {
        setError(requestError instanceof Error ? requestError.message : "加载失败");
      });
  }, [sessionId]);

  useEffect(() => {
    if (audioStatus !== "queued" && audioStatus !== "transcribing") {
      return;
    }

    let cancelled = false;
    const timer = window.setInterval(() => {
      getSession(sessionId, true)
        .then((nextSession) => {
          if (!cancelled) {
            setSession(nextSession);
          }
        })
        .catch(() => undefined);
    }, 1200);

    return () => {
      cancelled = true;
      window.clearInterval(timer);
    };
  }, [audioStatus, sessionId]);

  if (error) {
    return <main className="p-8 text-sm text-amber-700">{error}</main>;
  }

  if (!session) {
    return (
      <main className="flex min-h-screen items-center justify-center gap-2 text-sm text-slate-500">
        <LoaderCircle className="size-4 animate-spin" aria-hidden="true" />
        正在加载问题组
      </main>
    );
  }

  const activeGroups = session.question_groups.filter((group) => !group.deleted_at);
  const deletedGroups = session.question_groups.filter((group) => group.deleted_at);
  const activeQuestions = activeGroups.flatMap((group) =>
    group.questions.filter((question) => !question.deleted_at),
  );
  const hasDeletedQuestions = activeGroups.some((group) =>
    group.questions.some((question) => question.deleted_at),
  );
  const questionCount = activeQuestions.length;
  const followUpCount = activeQuestions.filter(
    (question) => question.depth > 0,
  ).length;

  function replaceGroup(updatedGroup: QuestionGroupResponse) {
    setSession((current) =>
      current
        ? {
            ...current,
            question_groups: current.question_groups.map((group) =>
              group.id === updatedGroup.id ? updatedGroup : group,
            ),
          }
        : current,
    );
  }

  async function handleDeleteSession(targetSessionId: string) {
    setIsDeleting(true);
    setDeleteError("");
    try {
      await deleteSession(targetSessionId);
      router.replace("/");
    } catch (requestError: unknown) {
      setDeleteError(
        requestError instanceof Error
          ? requestError.message
          : "删除复盘场次失败，请检查后端服务后重试。",
      );
    } finally {
      setIsDeleting(false);
    }
  }

  return (
    <main className="min-h-screen bg-slate-50">
      <header className="border-b border-slate-200 bg-white">
        <div className="mx-auto flex max-w-5xl flex-wrap items-center justify-between gap-4 px-6 py-4">
          <div className="flex items-center gap-4">
            <Link
              href="/"
              className="inline-flex size-9 items-center justify-center rounded-md border border-slate-200 text-slate-600 transition hover:bg-slate-50"
              aria-label="返回首页"
            >
              <ArrowLeft className="size-4" aria-hidden="true" />
            </Link>
            <div>
              <p className="text-xs font-semibold uppercase text-teal-700">Reflection Session</p>
              <div className="mt-1 flex flex-wrap items-center gap-2">
                <h1 className="text-xl font-semibold text-slate-950">{session.title}</h1>
                <span
                  className={
                    session.diagnosis
                      ? "inline-flex rounded-full bg-teal-50 px-2.5 py-1 text-xs font-medium text-teal-700"
                      : "inline-flex rounded-full bg-slate-100 px-2.5 py-1 text-xs font-medium text-slate-600"
                  }
                >
                  {session.diagnosis ? "已 AI 诊断" : "未 AI 诊断"}
                </span>
              </div>
            </div>
          </div>
          <div className="flex flex-wrap items-center gap-2">
            <button
              type="button"
              onClick={() => {
                setDeleteError("");
                setIsConfirmingDelete(true);
              }}
              className="inline-flex items-center gap-2 rounded-md border border-red-200 bg-white px-3 py-2 text-sm font-medium text-red-700 transition hover:bg-red-50"
            >
              <Trash2 className="size-4" aria-hidden="true" />
              删除本场
            </button>
            <a
              href={sessionExportUrl(session.id)}
              download
              className="inline-flex items-center gap-2 rounded-md border border-slate-300 bg-white px-3 py-2 text-sm font-medium text-slate-700 transition hover:bg-slate-50"
            >
              <Download className="size-4" aria-hidden="true" />
              导出 Markdown
            </a>
            <a
              href={sessionExportUrl(session.id, "json")}
              download
              className="inline-flex items-center gap-2 rounded-md border border-slate-300 bg-white px-3 py-2 text-sm font-medium text-slate-700 transition hover:bg-slate-50"
            >
              <Download className="size-4" aria-hidden="true" />
              导出 JSON 备份
            </a>
          </div>
        </div>
      </header>

      {isConfirmingDelete && (
        <section
          aria-labelledby="delete-session-heading"
          className="border-b border-red-100 bg-red-50/70"
        >
          <div className="mx-auto flex max-w-5xl items-start gap-3 px-6 py-4">
            <AlertCircle
              className="mt-0.5 size-5 shrink-0 text-red-600"
              aria-hidden="true"
            />
            <div className="min-w-0 flex-1">
              <h2
                id="delete-session-heading"
                className="font-semibold text-slate-900"
              >
                删除整场复盘？
              </h2>
              <p className="mt-1 text-sm leading-6 text-slate-600">
                场次会从最近复盘、导出、复习队列和重答入口隐藏。问题、回答、原始转写、重答和复习状态都会保留，可在首页“已删除的场次”中恢复。这不是永久擦除。
              </p>
              {deleteError && (
                <p role="alert" className="mt-2 text-sm text-red-700">
                  {deleteError}
                </p>
              )}
              <div className="mt-3 flex flex-wrap gap-2">
                <button
                  type="button"
                  onClick={() => handleDeleteSession(session.id)}
                  disabled={isDeleting}
                  className="inline-flex items-center gap-2 rounded-md bg-red-700 px-3 py-2 text-sm font-medium text-white transition hover:bg-red-800 disabled:cursor-not-allowed disabled:opacity-60"
                >
                  {isDeleting && (
                    <LoaderCircle
                      className="size-4 animate-spin"
                      aria-hidden="true"
                    />
                  )}
                  {isDeleting ? "正在删除…" : "确认删除本场"}
                </button>
                <button
                  type="button"
                  onClick={() => {
                    setIsConfirmingDelete(false);
                    setDeleteError("");
                  }}
                  disabled={isDeleting}
                  className="inline-flex items-center rounded-md border border-slate-300 bg-white px-3 py-2 text-sm font-medium text-slate-600 transition hover:bg-slate-50 disabled:cursor-not-allowed disabled:opacity-60"
                >
                  取消
                </button>
              </div>
            </div>
          </div>
        </section>
      )}

      <div className="mx-auto max-w-5xl px-6 py-8">
        <p className="mb-4 text-xs text-slate-500">
          导出的 Markdown 只包含当前活动的问题组与问题；JSON 备份包含本场原始转写、全部问题（含已删除）、复习和重答记录，不包含密钥或本机配置。
        </p>
        <section className="mb-6 grid gap-4 sm:grid-cols-4">
          <div className="rounded-lg border border-slate-200 bg-white p-5">
            <p className="text-xs text-slate-500">问题组</p>
            <p className="mt-2 text-2xl font-semibold text-slate-950">{activeGroups.length}</p>
          </div>
          <div className="rounded-lg border border-slate-200 bg-white p-5">
            <p className="text-xs text-slate-500">问题总数</p>
            <p className="mt-2 text-2xl font-semibold text-slate-950">{questionCount}</p>
          </div>
          <div className="rounded-lg border border-slate-200 bg-white p-5">
            <p className="text-xs text-slate-500">追问链</p>
            <p className="mt-2 text-2xl font-semibold text-slate-950">{followUpCount}</p>
          </div>
          <div className="rounded-lg border border-slate-200 bg-white p-5">
            <p className="text-xs text-slate-500">状态</p>
            <p className="mt-2 text-sm font-medium text-teal-700">{session.status}</p>
          </div>
        </section>
        {(deletedGroups.length > 0 || hasDeletedQuestions) && (
          <p className="mb-4 text-xs text-slate-500">
            上方统计只计算当前活动问题组和活动问题，不包含已删除的问题组或单题。
          </p>
        )}

        <SessionAudio
          key={session.id}
          session={session}
          onUpdated={setSession}
          onUsageChanged={() =>
            setUsageRevision((currentRevision) => currentRevision + 1)
          }
        />
        <SessionDiagnosis session={session} onUpdated={setSession} />
        <SessionUsage key={`${session.id}-${usageRevision}`} sessionId={session.id} />

        <section className="space-y-4" aria-label="当前问题卡">
          {activeGroups.length > 0 ? (
            activeGroups.map((group) => (
              <QuestionGroupCard
                key={group.id}
                group={group}
                onSaved={replaceGroup}
                onDeleted={replaceGroup}
              />
            ))
          ) : (
            <div className="rounded-lg border border-dashed border-slate-300 bg-white px-5 py-8 text-center text-sm text-slate-500">
              {deletedGroups.length > 0
                ? "当前没有活动问题组。你可以从下方恢复已删除的问题组。"
                : "这场演练还没有问题组。"}
            </div>
          )}
        </section>

        {deletedGroups.length > 0 && (
          <section
            className="mt-8 overflow-hidden rounded-lg border border-slate-200 bg-slate-100/70"
            aria-labelledby="deleted-groups-heading"
          >
            <div className="border-b border-slate-200 px-5 py-4">
              <h2
                id="deleted-groups-heading"
                className="text-base font-semibold text-slate-800"
              >
                已删除问题组（{deletedGroups.length}）
              </h2>
              <p className="mt-1 text-sm leading-6 text-slate-500">
                这里只隐藏问题组，原问答、回答和原始转写仍会保留。恢复后会回到当前问题卡，可继续编辑。
              </p>
            </div>
            <ul className="divide-y divide-slate-200">
              {deletedGroups.map((group) => (
                <DeletedQuestionGroupRow
                  key={group.id}
                  group={group}
                  onRestored={replaceGroup}
                />
              ))}
            </ul>
          </section>
        )}
      </div>
    </main>
  );
}
