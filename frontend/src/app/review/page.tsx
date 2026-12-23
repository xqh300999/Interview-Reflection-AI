import Link from "next/link";
import { ArrowLeft, BookOpenCheck } from "lucide-react";

import { ReviewTopics } from "@/components/review-topics";
import { ReviewWorkspace } from "@/components/review-workspace";

export default function ReviewPage() {
  return (
    <main className="min-h-screen bg-slate-50">
      <header className="border-b border-slate-200 bg-white">
        <div className="mx-auto flex max-w-4xl items-center gap-4 px-6 py-4">
          <Link
            href="/"
            className="inline-flex size-9 items-center justify-center rounded-md border border-slate-200 text-slate-600 transition hover:bg-slate-50"
            aria-label="返回首页"
          >
            <ArrowLeft className="size-4" aria-hidden="true" />
          </Link>
          <div>
            <p className="text-xs font-semibold uppercase text-teal-700">Review</p>
            <h1 className="mt-1 text-xl font-semibold text-slate-950">复习中心</h1>
          </div>
        </div>
      </header>

      <div className="mx-auto max-w-4xl px-6 py-8">
        <div className="mb-5 flex items-start gap-3">
          <div className="flex size-10 shrink-0 items-center justify-center rounded-md bg-teal-50 text-teal-700">
            <BookOpenCheck className="size-5" aria-hidden="true" />
          </div>
          <div>
            <h2 className="text-lg font-semibold text-slate-950">
              把还没掌握的问题留下来
            </h2>
            <p className="mt-1 text-sm leading-6 text-slate-500">
              按状态和问题类型整理复习任务，标记已掌握或先跳过；打开一道题可以重新回答，并按结论、证据、边界记录前后变化。
            </p>
          </div>
        </div>
        <ReviewTopics />
        <ReviewWorkspace />
      </div>
    </main>
  );
}
