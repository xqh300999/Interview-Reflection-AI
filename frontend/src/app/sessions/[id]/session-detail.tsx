"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { ArrowLeft, BookOpenCheck, LoaderCircle } from "lucide-react";

import { getSession, type SessionResponse } from "@/lib/api";

const intentNames: Record<string, string> = {
  decision_basis: "决策依据",
  evidence: "证据核验",
  ownership: "个人贡献",
  operations: "运维责任",
  failure_boundary: "容灾边界",
  theory: "架构理论",
  general: "综合追问",
};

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
          {session.question_groups.map((group) => {
            const mainQuestion = group.questions[0];
            return (
              <article key={group.id} className="rounded-lg border border-slate-200 bg-white">
                <div className="flex items-start justify-between gap-4 border-b border-slate-100 px-5 py-4">
                  <div>
                    <p className="text-xs font-medium text-slate-400">
                      Q{group.group_no.toString().padStart(2, "0")}
                    </p>
                    <h2 className="mt-2 text-base font-semibold leading-6 text-slate-900">
                      {mainQuestion.question_text}
                    </h2>
                  </div>
                  <span className="shrink-0 rounded-md bg-slate-100 px-2 py-1 text-xs font-medium text-slate-600">
                    优先级 {group.severity}
                  </span>
                </div>
                <div className="divide-y divide-slate-100">
                  {group.questions.map((question, questionIndex) => (
                    <div key={question.id} className="px-5 py-4">
                      <div className="flex flex-wrap items-center gap-2">
                        <span className="text-xs font-medium text-slate-400">
                          {questionIndex === 0 ? "主问题" : `追问 ${questionIndex}`}
                        </span>
                        {question.intent_codes.map((code) => (
                          <span
                            key={code}
                            className="rounded-md bg-teal-50 px-2 py-1 text-xs font-medium text-teal-700"
                          >
                            {intentNames[code] ?? code}
                          </span>
                        ))}
                      </div>
                      {questionIndex > 0 && (
                        <p className="mt-3 text-sm font-medium leading-6 text-slate-800">
                          {question.question_text}
                        </p>
                      )}
                      <p className="mt-3 flex items-center gap-2 text-xs text-slate-500">
                        <BookOpenCheck className="size-3.5" aria-hidden="true" />
                        原始回答
                      </p>
                      <p className="mt-2 whitespace-pre-wrap text-sm leading-6 text-slate-700">
                        {question.answer?.answer_text ?? "没有识别到对应回答"}
                      </p>
                    </div>
                  ))}
                </div>
              </article>
            );
          })}
        </section>
      </div>
    </main>
  );
}
