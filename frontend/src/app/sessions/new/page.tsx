import Link from "next/link";
import { ArrowLeft } from "lucide-react";

import { AudioImportForm } from "./audio-import-form";
import { ImportForm } from "./import-form";

export default function NewSessionPage() {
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
            <p className="text-xs font-semibold uppercase text-teal-700">New Session</p>
            <h1 className="mt-1 text-xl font-semibold text-slate-950">新建复盘</h1>
          </div>
        </div>
      </header>

      <div className="mx-auto max-w-4xl px-6 py-8">
        <div className="mb-6">
          <h2 className="text-2xl font-semibold text-slate-950">导入一场答辩或面试</h2>
          <p className="mt-2 text-sm leading-6 text-slate-600">
            已有的问答文字可以直接整理后导入；如果是完整音频，也可以上传后在服务端后台转写。
            两种方式都会先生成一场新的复盘场次。
          </p>
        </div>
        <section aria-labelledby="text-import-heading">
          <h3 id="text-import-heading" className="mb-3 text-lg font-semibold text-slate-900">
            文字导入
          </h3>
          <p className="mb-4 text-sm leading-6 text-slate-600">
            使用“用户 / AI 评审 / 教授 / 专家”作为发言标签，每个标签下一行开始写内容。
          </p>
          <ImportForm />
        </section>

        <section
          aria-labelledby="audio-import-heading"
          className="mt-10 border-t border-slate-200 pt-8"
        >
          <h3 id="audio-import-heading" className="mb-3 text-lg font-semibold text-slate-900">
            音频导入
          </h3>
          <p className="mb-4 text-sm leading-6 text-slate-600">
            上传完整音频，系统会在后台逐段转写并保留时间标注。进入复盘后可以边播放边等待转写，
            也可以离开页面稍后回来查看。
          </p>
          <AudioImportForm />
        </section>
      </div>
    </main>
  );
}
