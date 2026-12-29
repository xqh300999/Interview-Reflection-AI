"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { ArrowRight, FileText, LoaderCircle } from "lucide-react";

import { getSessions, type SessionListItem } from "@/lib/api";
import { HOME_DATA_CHANGED_EVENT } from "@/lib/home-data-events";

export function RecentSessions() {
  const [sessions, setSessions] = useState<SessionListItem[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let cancelled = false;

    function loadSessions() {
      getSessions()
        .then((data) => {
          if (!cancelled) {
            setSessions(data);
            setError("");
          }
        })
        .catch((requestError: unknown) => {
          if (!cancelled) {
            setError(
              requestError instanceof Error ? requestError.message : "加载失败",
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

  if (isLoading) {
    return (
      <div className="flex min-h-56 items-center justify-center gap-2 text-sm text-slate-500">
        <LoaderCircle className="size-4 animate-spin" aria-hidden="true" />
        正在加载复盘记录
      </div>
    );
  }

  if (error) {
    return <div className="flex min-h-56 items-center justify-center text-sm text-amber-700">{error}</div>;
  }

  if (sessions.length === 0) {
    return (
      <div className="flex min-h-56 flex-col items-center justify-center px-6 py-10 text-center">
        <div className="flex size-11 items-center justify-center rounded-md bg-teal-50 text-teal-700">
          <FileText className="size-5" aria-hidden="true" />
        </div>
        <h4 className="mt-4 font-medium text-slate-900">从一次真实问答开始</h4>
        <p className="mt-2 max-w-sm text-sm leading-6 text-slate-500">
          粘贴转写文本，生成第一组问题卡和回答记录。
        </p>
        <Link
          href="/sessions/new"
          className="mt-5 inline-flex items-center gap-2 text-sm font-medium text-teal-700 hover:text-teal-800"
        >
          创建第一场复盘
          <ArrowRight className="size-4" aria-hidden="true" />
        </Link>
      </div>
    );
  }

  return (
    <div className="divide-y divide-slate-100">
      {sessions.map((session) => (
        <Link
          key={session.id}
          href={`/sessions/${session.id}`}
          className="group flex min-w-0 items-center justify-between gap-4 px-5 py-4 transition hover:bg-slate-50"
        >
          <div className="min-w-0">
            <div className="flex flex-wrap items-center gap-2">
              <p className="break-words font-medium text-slate-900">{session.title}</p>
              <span
                className={
                  session.diagnosis
                    ? "inline-flex rounded-full bg-teal-50 px-2 py-0.5 text-[11px] font-medium text-teal-700"
                    : "inline-flex rounded-full bg-slate-100 px-2 py-0.5 text-[11px] font-medium text-slate-500"
                }
              >
                {session.diagnosis ? "已 AI 诊断" : "未 AI 诊断"}
              </span>
            </div>
            <p className="mt-1 text-xs text-slate-500">
              {new Date(session.created_at).toLocaleString("zh-CN")} · {session.status}
            </p>
          </div>
          <ArrowRight className="size-4 text-slate-400 transition group-hover:text-teal-600" aria-hidden="true" />
        </Link>
      ))}
    </div>
  );
}
