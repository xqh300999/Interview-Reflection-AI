"use client";

import { useRef, useState, type FormEvent } from "react";
import { useRouter } from "next/navigation";
import { AlertCircle, FileText, LoaderCircle, Save } from "lucide-react";

import { importSession } from "@/lib/api";

const sampleText = `用户
本项目采用模块化单体架构。

AI 评审
为什么没有选择微服务？

用户
因为团队规模较小，当前更重要的是稳定交付和本地事务一致性。`;

export function ImportForm() {
  const router = useRouter();
  const [title, setTitle] = useState("");
  const [rawText, setRawText] = useState("");
  const [error, setError] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const submissionRef = useRef<{
    key: string;
    title: string;
    rawText: string;
  } | null>(null);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");
    setIsLoading(true);

    try {
      const cleanTitle = title.trim();
      const previous = submissionRef.current;
      const key =
        previous?.title === cleanTitle && previous.rawText === rawText
          ? previous.key
          : crypto.randomUUID();
      submissionRef.current = { key, title: cleanTitle, rawText };
      const session = await importSession(cleanTitle, rawText, key);
      router.push(`/sessions/${session.id}`);
    } catch (requestError) {
      setError(
        requestError instanceof Error ? requestError.message : "解析失败，请稍后重试。",
      );
    } finally {
      setIsLoading(false);
    }
  }

  function fillSample() {
    setRawText(sampleText);
    setTitle("模块化单体答辩复盘");
    setError("");
  }

  return (
    <div className="space-y-5">
      <form onSubmit={handleSubmit} className="rounded-lg border border-slate-200 bg-white">
        <div className="flex items-center justify-between border-b border-slate-200 px-5 py-4">
          <div className="flex items-center gap-2">
            <FileText className="size-4 text-slate-500" aria-hidden="true" />
            <label htmlFor="raw-text" className="text-sm font-medium text-slate-800">
              问答文字记录
            </label>
          </div>
          <button
            type="button"
            onClick={fillSample}
            className="text-sm font-medium text-teal-700 hover:text-teal-800"
          >
            填入示例
          </button>
        </div>
        <div className="p-5">
          <label htmlFor="session-title" className="mb-2 block text-sm font-medium text-slate-700">
            复盘名称
          </label>
          <input
            id="session-title"
            value={title}
            onChange={(event) => setTitle(event.target.value)}
            placeholder="例如：AI Green 项目答辩复盘"
            className="mb-5 w-full rounded-md border border-slate-200 bg-slate-50 px-4 py-3 text-sm text-slate-900 outline-none transition focus:border-teal-500 focus:bg-white"
          />
          <textarea
            id="raw-text"
            value={rawText}
            onChange={(event) => setRawText(event.target.value)}
            placeholder={"用户\n这里填写发言内容\n\nAI 评审\n这里填写提问内容"}
            className="min-h-72 w-full resize-y rounded-md border border-slate-200 bg-slate-50 p-4 text-sm leading-6 text-slate-900 outline-none transition focus:border-teal-500 focus:bg-white"
          />
          <div className="mt-3 flex flex-wrap items-center justify-between gap-3">
            <p className="text-xs text-slate-500">支持标签：用户、AI 评审、教授、专家、评审、面试官</p>
            <p className="text-xs text-slate-400">{rawText.length.toLocaleString()} 字符</p>
          </div>
        </div>
        <div className="flex items-center justify-between border-t border-slate-200 px-5 py-4">
          <p className="text-xs text-slate-500">使用 MockLLM 提取问题组，不调用真实模型</p>
          <button
            type="submit"
            disabled={isLoading || !rawText.trim() || !title.trim()}
            className="inline-flex items-center gap-2 rounded-md bg-teal-700 px-4 py-2 text-sm font-medium text-white transition hover:bg-teal-800 disabled:cursor-not-allowed disabled:bg-slate-300"
          >
            {isLoading ? (
              <LoaderCircle className="size-4 animate-spin" aria-hidden="true" />
            ) : (
              <Save className="size-4" aria-hidden="true" />
            )}
            创建复盘
          </button>
        </div>
      </form>

      {error && (
        <div
          role="alert"
          className="flex items-start gap-2 rounded-md border border-amber-200 bg-amber-50 px-4 py-3 text-sm text-amber-800"
        >
          <AlertCircle className="mt-0.5 size-4 shrink-0" aria-hidden="true" />
          {error}
        </div>
      )}

    </div>
  );
}
