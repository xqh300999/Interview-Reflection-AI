"use client";

import { useRef, useState } from "react";
import { AlertCircle, AudioLines, LoaderCircle, Play } from "lucide-react";

import { sessionAudioUrl, type SessionResponse } from "@/lib/api";

function formatTime(milliseconds: number): string {
  const totalSeconds = Math.max(0, Math.floor(milliseconds / 1000));
  const hours = Math.floor(totalSeconds / 3600);
  const minutes = Math.floor((totalSeconds % 3600) / 60);
  const seconds = totalSeconds % 60;
  if (hours > 0) {
    return `${hours}:${String(minutes).padStart(2, "0")}:${String(seconds).padStart(2, "0")}`;
  }
  return `${String(minutes).padStart(2, "0")}:${String(seconds).padStart(2, "0")}`;
}

const statusLabels = {
  queued: "排队中",
  transcribing: "正在转写",
  completed: "转写完成",
  failed: "转写失败",
} as const;

export function SessionAudio({ session }: { session: SessionResponse }) {
  const audioRef = useRef<HTMLAudioElement>(null);
  const [currentMs, setCurrentMs] = useState(0);
  const audio = session.audio;
  if (!audio) {
    return null;
  }

  const inProgress = audio.status === "queued" || audio.status === "transcribing";
  const activeSegmentIndex = audio.segments.findLastIndex(
    (segment) => segment.start_ms <= currentMs,
  );
  const progress = Math.min(100, Math.max(0, audio.progress_percent));

  function jumpTo(milliseconds: number) {
    const player = audioRef.current;
    if (!player) {
      return;
    }
    player.currentTime = milliseconds / 1000;
    void player.play().catch(() => undefined);
  }

  return (
    <section
      aria-labelledby="session-audio-heading"
      className="mb-6 overflow-hidden rounded-lg border border-slate-200 bg-white"
    >
      <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-200 px-5 py-4">
        <div className="flex items-center gap-2">
          <AudioLines className="size-4 text-teal-700" aria-hidden="true" />
          <h2
            id="session-audio-heading"
            className="text-base font-semibold text-slate-900"
          >
            音频转写
          </h2>
        </div>
        <span className="inline-flex items-center gap-1 rounded-full bg-slate-100 px-2.5 py-1 text-xs font-medium text-slate-700">
          {inProgress && <LoaderCircle className="size-3 animate-spin" aria-hidden="true" />}
          {statusLabels[audio.status]}
        </span>
      </div>

      <div className="space-y-4 p-5">
        <p className="text-xs text-slate-500">
          {audio.original_filename} · {formatTime(audio.duration_ms)}
          {audio.model_name ? ` · ${audio.model_name}` : ""}
        </p>

        {audio.has_file ? (
          <audio
            ref={audioRef}
            src={sessionAudioUrl(session.id)}
            controls
            preload="metadata"
            onTimeUpdate={(event) =>
              setCurrentMs(Math.round(event.currentTarget.currentTime * 1000))
            }
            aria-label="复盘音频播放器"
            className="w-full"
          />
        ) : (
          <p className="text-sm text-slate-500">
            这份记录没有可播放的原音频，但已恢复转写文本和时间标注。
          </p>
        )}

        {inProgress && (
          <div aria-live="polite" className="rounded-md bg-teal-50 p-3">
            <div className="flex items-center justify-between gap-3 text-sm text-teal-800">
              <span>服务端后台正在转写，离开本页也会继续。</span>
              <strong>{progress}%</strong>
            </div>
            <div
              role="progressbar"
              aria-label="音频转写进度"
              aria-valuemin={0}
              aria-valuemax={100}
              aria-valuenow={progress}
              className="mt-2 h-2 overflow-hidden rounded-full bg-teal-100"
            >
              <div
                className="h-full rounded-full bg-teal-600 transition-all"
                style={{ width: `${progress}%` }}
              />
            </div>
            <p className="mt-2 text-xs text-teal-700">
              已处理 {formatTime(audio.processed_ms)} / {formatTime(audio.duration_ms)}
              。转写独立于播放位置，可以边听已转写部分边等后面的段落。
            </p>
          </div>
        )}

        {audio.status === "failed" && (
          <div
            role="alert"
            className="flex items-start gap-2 rounded-md border border-amber-200 bg-amber-50 px-4 py-3 text-sm text-amber-800"
          >
            <AlertCircle className="mt-0.5 size-4 shrink-0" aria-hidden="true" />
            <p>{audio.error_message ?? "音频转写失败，请稍后重试。"}</p>
          </div>
        )}

        {audio.segments.length > 0 && (
          <div>
            <div className="mb-2 flex flex-wrap items-center justify-between gap-2">
              <p className="text-sm font-medium text-slate-800">
                时间标注转写（{audio.segments.length} 段）
              </p>
              <p className="text-xs text-slate-500">点击任意一段，从该时间点播放</p>
            </div>
            <ol className="max-h-96 space-y-1 overflow-y-auto rounded-md border border-slate-200 bg-slate-50 p-1.5">
              {audio.segments.map((segment, index) => (
                <li key={`${segment.start_ms}-${index}`}>
                  <button
                    type="button"
                    onClick={() => jumpTo(segment.start_ms)}
                    aria-label={`从 ${formatTime(segment.start_ms)} 开始播放：${segment.text}`}
                    className={`flex w-full items-start gap-3 rounded-md px-2 py-2 text-left text-sm transition ${
                      index === activeSegmentIndex
                        ? "bg-teal-100 text-teal-950"
                        : "text-slate-700 hover:bg-white"
                    }`}
                  >
                    <span className="mt-0.5 inline-flex shrink-0 items-center gap-1 font-mono text-xs text-teal-700">
                      <Play className="size-3" aria-hidden="true" />
                      {formatTime(segment.start_ms)}
                    </span>
                    <span className="leading-6">{segment.text}</span>
                  </button>
                </li>
              ))}
            </ol>
          </div>
        )}

        {audio.transcript && audio.segments.length === 0 && (
          <div>
            <p className="text-sm font-medium text-slate-800">转写文本</p>
            <p className="mt-2 whitespace-pre-wrap text-sm leading-7 text-slate-700">
              {audio.transcript}
            </p>
          </div>
        )}
      </div>
    </section>
  );
}
