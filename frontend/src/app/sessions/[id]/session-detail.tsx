"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { ArrowLeft, LoaderCircle } from "lucide-react";

import {
  getSession,
  type QuestionGroupResponse,
  type SessionResponse,
} from "@/lib/api";
import { QuestionGroupCard } from "./question-group-card";

export function SessionDetail({ sessionId }: { sessionId: string }) {
  const [session, setSession] = useState<SessionResponse | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    getSession(sessionId)
      .then(setSession)
      .catch((requestError: unknown) => {
        setError(requestError instanceof Error ? requestError.message : "加载失败");
      });
  }, [sessionId]);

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

  const questionCount = session.question_groups.reduce(
    (total, group) => total + group.questions.length,
    0,
  );
  const followUpCount = session.question_groups.reduce(
    (total, group) =>
      total + group.questions.filter((question) => question.depth > 0).length,
    0,
  );

  function handleGroupSaved(updatedGroup: QuestionGroupResponse) {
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

  return (
    <main className="min-h-screen bg-slate-50">
      <header className="border-b border-slate-200 bg-white">
        <div className="mx-auto flex max-w-5xl items-center gap-4 px-6 py-4">
          <Link
            href="/"
            className="inline-flex size-9 items-center justify-center rounded-md border border-slate-200 text-slate-600 transition hover:bg-slate-50"
            aria-label="返回首页"
          >
            <ArrowLeft className="size-4" aria-hidden="true" />
          </Link>
          <div>
            <p className="text-xs font-semibold uppercase text-teal-700">Reflection Session</p>
            <h1 className="mt-1 text-xl font-semibold text-slate-950">{session.title}</h1>
          </div>
        </div>
      </header>

      <div className="mx-auto max-w-5xl px-6 py-8">
        <section className="mb-6 grid gap-4 sm:grid-cols-4">
          <div className="rounded-lg border border-slate-200 bg-white p-5">
            <p className="text-xs text-slate-500">问题组</p>
            <p className="mt-2 text-2xl font-semibold text-slate-950">{session.question_groups.length}</p>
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

        <section className="space-y-4">
          {session.question_groups.map((group) => (
            <QuestionGroupCard
              key={group.id}
              group={group}
              onSaved={handleGroupSaved}
            />
          ))}
        </section>
      </div>
    </main>
  );
}
