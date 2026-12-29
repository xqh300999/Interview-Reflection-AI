import Link from "next/link";
import {
  BookOpenCheck,
  Download,
  FileText,
  Plus,
  RotateCcw,
} from "lucide-react";

import { apiBaseUrl } from "@/lib/api";
import { SystemHealth } from "@/components/system-health";
import { RecentSessions } from "@/components/recent-sessions";
import { ReviewMetrics } from "@/components/review-metrics";
import { DeletedSessions } from "@/components/deleted-sessions";
import { ModelFailurePanel } from "@/components/model-failure-panel";
import { ModelUsageSummary } from "@/components/model-usage-summary";
import { LibraryBackupImport } from "@/components/library-backup-import";
import { SessionBackupImport } from "@/components/session-backup-import";

export default function Home() {
  return (
    <main className="min-h-screen bg-slate-50">
      <header className="border-b border-slate-200 bg-white">
        <div className="mx-auto flex max-w-6xl items-center justify-between px-6 py-4">
          <div>
            <p className="text-xs font-semibold uppercase text-teal-700">
              Interview Reflection AI
            </p>
            <h1 className="mt-1 text-xl font-semibold text-slate-950">答辩错题本</h1>
          </div>
          <Link
            href="/sessions/new"
            className="inline-flex items-center gap-2 rounded-md bg-teal-700 px-4 py-2 text-sm font-medium text-white transition hover:bg-teal-800"
          >
            <Plus className="size-4" aria-hidden="true" />
            新建复盘
          </Link>
        </div>
      </header>

      <div className="mx-auto max-w-6xl px-6 py-8">
        <section className="flex flex-col gap-4 border-b border-slate-200 pb-8 md:flex-row md:items-end md:justify-between">
          <div className="max-w-2xl">
            <p className="text-sm font-medium text-teal-700">把真实问题留下来</p>
            <h2 className="mt-2 text-3xl font-semibold text-slate-950">
              面试和答辩结束后，知道下一次该练什么。
            </h2>
            <p className="mt-3 text-sm leading-6 text-slate-600">
              导入问答记录，提取问题、追问和回答缺口，再用文字重答和复习巩固。
            </p>
          </div>
          <div className="flex shrink-0 items-center gap-2 text-sm text-slate-500">
            <span className="size-2 rounded-full bg-teal-500" aria-hidden="true" />
            Sprint 1 工程骨架
          </div>
        </section>

        <section className="py-8" aria-label="学习概览">
          <ReviewMetrics />
        </section>

        <section className="pb-8" aria-label="模型调用总览">
          <ModelUsageSummary />
        </section>

        <section className="grid min-w-0 gap-6 lg:grid-cols-[1.4fr_0.8fr]">
          <div className="min-w-0 rounded-lg border border-slate-200 bg-white">
            <div className="flex items-center justify-between border-b border-slate-200 px-5 py-4">
              <div>
                <h3 className="font-semibold text-slate-950">最近复盘</h3>
                <p className="mt-1 text-xs text-slate-500">最近导入的场次会显示在这里</p>
              </div>
              <FileText className="size-5 text-slate-400" aria-hidden="true" />
            </div>
            <RecentSessions />
          </div>

          <div className="flex min-w-0 flex-col gap-4">
            <div className="rounded-lg border border-slate-200 bg-white p-5">
              <div className="flex items-center justify-between">
                <h3 className="font-semibold text-slate-950">系统状态</h3>
                <BookOpenCheck className="size-5 text-teal-600" aria-hidden="true" />
              </div>
              <div className="mt-5">
                <SystemHealth />
              </div>
            </div>
            <div className="rounded-lg border border-slate-200 bg-white p-5">
              <div className="flex items-center justify-between">
                <h3 className="font-semibold text-slate-950">数据备份</h3>
                <Download className="size-5 text-teal-600" aria-hidden="true" />
              </div>
              <p className="mt-2 text-xs leading-5 text-slate-500">
                下载全部复盘场次的 JSON，包含原始发言和已软删除内容，仅用于本地存档。
              </p>
              <div className="mt-4 flex flex-wrap items-center gap-3 text-sm">
                <a
                  href={`${apiBaseUrl}/export`}
                  className="font-medium text-teal-700 underline underline-offset-2 hover:text-teal-900"
                >
                  导出全库 JSON 备份
                </a>
                <a
                  href={`${apiBaseUrl}/export?include_deleted=false`}
                  className="text-slate-600 underline underline-offset-2 hover:text-slate-900"
                >
                  仅活动场次
                </a>
              </div>
              <SessionBackupImport />
              <LibraryBackupImport />
            </div>
            <ModelFailurePanel />
            <Link
              href="/review"
              className="group flex items-center justify-between rounded-lg border border-slate-200 bg-white p-5 transition hover:border-teal-300"
            >
              <div>
                <p className="font-semibold text-slate-950">复习中心</p>
                <p className="mt-1 text-xs text-slate-500">按状态整理问题，标记已掌握或先跳过</p>
              </div>
              <RotateCcw className="size-5 text-slate-400 transition group-hover:text-teal-600" aria-hidden="true" />
            </Link>
          </div>
        </section>

        <DeletedSessions />
      </div>
    </main>
  );
}
