"use client";

import { useState, type FormEvent } from "react";
import { useRouter } from "next/navigation";
import { AlertCircle, AudioLines, LoaderCircle, Upload } from "lucide-react";

import { importAudioSession } from "@/lib/api";

const ACCEPTED_AUDIO = ".mp3,.m4a,.wav,.ogg,.webm,.aac,.flac,.amr,.opus,.mp4,audio/*";
const MAX_AUDIO_BYTES = 100_000_000;

export function AudioImportForm() {
  const router = useRouter();
  const [title, setTitle] = useState("");
  const [file, setFile] = useState<File | null>(null);
  const [error, setError] = useState("");
  const [isLoading, setIsLoading] = useState(false);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!file) {
      return;
    }
    if (file.size > MAX_AUDIO_BYTES) {
      setError("音频文件不能超过 100 MB，请先压缩或截短后再上传。");
      return;
    }

    setError("");
    setIsLoading(true);
    try {
      const session = await importAudioSession(title.trim(), file);
      router.push(`/sessions/${session.id}`);
    } catch (requestError) {
      setError(
        requestError instanceof Error
          ? requestError.message
          : "音频导入失败，请稍后重试。",
      );
    } finally {
      setIsLoading(false);
    }
  }

  return (
    <div className="space-y-5">
      <form onSubmit={handleSubmit} className="rounded-lg border border-slate-200 bg-white">
        <div className="flex items-center justify-between border-b border-slate-200 px-5 py-4">
          <div className="flex items-center gap-2">
            <AudioLines className="size-4 text-slate-500" aria-hidden="true" />
            <label htmlFor="audio-file" className="text-sm font-medium text-slate-800">
              答辩或面试音频
            </label>
          </div>
          <span className="rounded-full bg-amber-50 px-2.5 py-1 text-xs font-medium text-amber-700">
            真实语音识别
          </span>
        </div>
        <div className="p-5">
          <label
            htmlFor="audio-session-title"
            className="mb-2 block text-sm font-medium text-slate-700"
          >
            复盘名称（可选）
          </label>
          <input
            id="audio-session-title"
            value={title}
            onChange={(event) => setTitle(event.target.value)}
            placeholder="不填时使用音频文件名"
            className="mb-5 w-full rounded-md border border-slate-200 bg-slate-50 px-4 py-3 text-sm text-slate-900 outline-none transition focus:border-teal-500 focus:bg-white"
          />

          <label
            htmlFor="audio-file"
            className="mb-2 block text-sm font-medium text-slate-700"
          >
            选择音频文件
          </label>
          <input
            id="audio-file"
            type="file"
            accept={ACCEPTED_AUDIO}
            onChange={(event) => {
              setFile(event.target.files?.[0] ?? null);
              setError("");
            }}
            className="block w-full cursor-pointer rounded-md border border-slate-200 bg-slate-50 text-sm text-slate-700 file:mr-4 file:cursor-pointer file:border-0 file:bg-teal-50 file:px-4 file:py-3 file:text-sm file:font-medium file:text-teal-800 hover:file:bg-teal-100"
          />
          <p className="mt-3 text-xs leading-5 text-slate-500">
            支持 mp3、m4a、wav、ogg、webm、aac、flac、amr、opus 等常见音频。单个文件最大
            100 MB，音频时长最长约 13 分钟。
          </p>
        </div>
        <div className="flex flex-wrap items-center justify-between gap-3 border-t border-slate-200 px-5 py-4">
          <p className="max-w-xl text-xs leading-5 text-slate-500">
            上传后会立即进入复盘页并在服务端后台转写；离开页面也会继续。音频会随复盘留存供回放，整场永久擦除时一并删除。真实识别调用计入调用次数和估算费用。
          </p>
          <button
            type="submit"
            disabled={isLoading || !file}
            className="inline-flex items-center gap-2 rounded-md bg-teal-700 px-4 py-2 text-sm font-medium text-white transition hover:bg-teal-800 disabled:cursor-not-allowed disabled:bg-slate-300"
          >
            {isLoading ? (
              <LoaderCircle className="size-4 animate-spin" aria-hidden="true" />
            ) : (
              <Upload className="size-4" aria-hidden="true" />
            )}
            {isLoading ? "正在上传…" : "上传音频并开始转写"}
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
