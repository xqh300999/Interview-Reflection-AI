"use client";

import { useRef, useState } from "react";
import {
  AlertCircle,
  AlertTriangle,
  AudioLines,
  CheckCircle2,
  LoaderCircle,
  Play,
  Sparkles,
} from "lucide-react";

import {
  applySessionAudioReview,
  reviewSessionAudioTranscript,
  sessionAudioUrl,
  type SessionResponse,
} from "@/lib/api";
import { HOME_DATA_CHANGED_EVENT } from "@/lib/home-data-events";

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

export function SessionAudio({
  session,
  onUpdated,
  onUsageChanged,
}: {
  session: SessionResponse;
  onUpdated: (session: SessionResponse) => void;
  onUsageChanged?: () => void;
}) {
  const audioRef = useRef<HTMLAudioElement>(null);
  const [currentMs, setCurrentMs] = useState(0);
  const audio = session.audio;
  const [editedTranscript, setEditedTranscript] = useState<string | null>(null);
  const [isReviewing, setIsReviewing] = useState(false);
  const [isApplying, setIsApplying] = useState(false);
  const [reviewError, setReviewError] = useState("");
  const reviewAttemptRef = useRef<{ key: string; signature: string } | null>(null);
  const applyAttemptRef = useRef<{ key: string; signature: string } | null>(null);

  if (!audio) {
    return null;
  }

  const inProgress = audio.status === "queued" || audio.status === "transcribing";
  const activeSegmentIndex = audio.segments.findLastIndex(
    (segment) => segment.start_ms <= currentMs,
  );
  const progress = Math.min(100, Math.max(0, audio.progress_percent));
  const reviewedTranscript = audio.review_cleaned_transcript ?? "";
  const displayedTranscript =
    editedTranscript ?? audio.review_cleaned_transcript ?? audio.transcript;
  const hasCurrentReview = Boolean(audio.reviewed_at && reviewedTranscript);
  const reviewIsStale =
    hasCurrentReview && displayedTranscript.trim() !== reviewedTranscript;
  const reviewQuestionCount = audio.review_question_groups.reduce(
    (count, group) => count + group.questions.length,
    0,
  );
  const reviewStatusLabel = audio.review_applied_at
    ? "已应用到问题卡"
    : reviewIsStale
      ? "文本已修改，需重新审核"
      : audio.review_is_reasonable === true
        ? "审核通过，等待应用"
        : audio.review_is_reasonable === false
          ? "需要人工整理"
          : "尚未审核";

  function jumpTo(milliseconds: number) {
    const player = audioRef.current;
    if (!player) {
      return;
    }
    player.currentTime = milliseconds / 1000;
    void player.play().catch(() => undefined);
  }

  async function handleReview() {
    const transcript = displayedTranscript.trim();
    if (!transcript) {
      setReviewError("请先补齐转写文本，再请求 AI 审核。");
      return;
    }

    setIsReviewing(true);
    setReviewError("");
    if (reviewAttemptRef.current?.signature !== transcript) {
      reviewAttemptRef.current = {
        key: crypto.randomUUID(),
        signature: transcript,
      };
    }

    try {
      const updated = await reviewSessionAudioTranscript(
        session.id,
        transcript,
        reviewAttemptRef.current.key,
      );
      reviewAttemptRef.current = null;
      applyAttemptRef.current = null;
      setEditedTranscript(null);
      onUpdated(updated);
      onUsageChanged?.();
    } catch (requestError: unknown) {
      setReviewError(
        requestError instanceof Error
          ? requestError.message
          : "AI 审核转写失败，请稍后重试。",
      );
    } finally {
      setIsReviewing(false);
    }
  }

  async function handleApply() {
    const signature = `${audio?.reviewed_at ?? ""}:${reviewedTranscript}`;
    setIsApplying(true);
    setReviewError("");
    if (applyAttemptRef.current?.signature !== signature) {
      applyAttemptRef.current = { key: crypto.randomUUID(), signature };
    }

    try {
      const updated = await applySessionAudioReview(
        session.id,
        applyAttemptRef.current.key,
      );
      applyAttemptRef.current = null;
      onUpdated(updated);
      window.dispatchEvent(new Event(HOME_DATA_CHANGED_EVENT));
    } catch (requestError: unknown) {
      setReviewError(
        requestError instanceof Error
          ? requestError.message
          : "应用审核草稿失败，请稍后重试。",
      );
    } finally {
      setIsApplying(false);
    }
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

        {audio.status === "completed" && audio.transcript && (
          <div
            className="rounded-md border border-teal-200 bg-teal-50/40 p-4"
            aria-labelledby="session-audio-review-heading"
          >
            <div className="flex flex-wrap items-start justify-between gap-2">
              <div>
                <h3
                  id="session-audio-review-heading"
                  className="flex items-center gap-2 text-sm font-semibold text-slate-900"
                >
                  <Sparkles className="size-4 text-teal-700" aria-hidden="true" />
                  AI 审核转写
                </h3>
                <p className="mt-1 max-w-3xl text-xs leading-5 text-slate-600">
                  AI 只检查和整理转写，先改可编辑文本并生成问题草稿；只有点击“应用草稿到问题卡”才会写入本场问题、回答和转写。审核会消耗一次模型调用。
                </p>
              </div>
              <span
                className={`inline-flex shrink-0 items-center gap-1 rounded-full px-2.5 py-1 text-xs font-medium ${
                  audio.review_applied_at
                    ? "bg-teal-100 text-teal-800"
                    : audio.review_is_reasonable === true && !reviewIsStale
                      ? "bg-emerald-100 text-emerald-800"
                      : audio.review_is_reasonable === false && !reviewIsStale
                        ? "bg-amber-100 text-amber-900"
                        : "bg-slate-200 text-slate-700"
                }`}
              >
                {audio.review_applied_at && (
                  <CheckCircle2 className="size-3" aria-hidden="true" />
                )}
                {reviewStatusLabel}
              </span>
            </div>

            <label
              htmlFor="session-audio-review-transcript"
              className="mt-4 block text-sm font-medium text-slate-800"
            >
              可编辑的转写文本
            </label>
            <textarea
              id="session-audio-review-transcript"
              value={displayedTranscript}
              onChange={(event) => {
                setEditedTranscript(event.target.value);
                setReviewError("");
              }}
              disabled={isReviewing || isApplying || Boolean(audio.review_applied_at)}
              rows={9}
              className="mt-1.5 w-full resize-y rounded-md border border-slate-300 bg-white px-3 py-2 text-sm leading-6 text-slate-800 outline-none focus:border-teal-500 disabled:bg-slate-100 disabled:text-slate-500"
            />
            <p className="mt-1 text-xs leading-5 text-slate-500">
              用独占一行的“用户”“AI 评审”“教授”等标签分隔发言人；评审问题下一行放问题，用户标签下一行放回答。修改文本后需要重新审核，不能直接应用旧草稿。
            </p>

            {reviewError && (
              <p
                role="alert"
                className="mt-3 flex items-start gap-2 rounded-md border border-amber-200 bg-amber-50 px-3 py-2 text-sm text-amber-800"
              >
                <AlertTriangle
                  className="mt-0.5 size-4 shrink-0"
                  aria-hidden="true"
                />
                {reviewError}
              </p>
            )}

            {hasCurrentReview && !reviewIsStale && (
              <div className="mt-3 space-y-2">
                {audio.review_issues.length > 0 && (
                  <ul className="list-disc space-y-1 rounded-md border border-amber-200 bg-amber-50 px-4 py-2 pl-8 text-xs leading-5 text-amber-900">
                    {audio.review_issues.map((issue, index) => (
                      <li key={`${issue}-${index}`}>{issue}</li>
                    ))}
                  </ul>
                )}
                {audio.review_is_reasonable && (
                  <p
                    role="status"
                    className="flex items-start gap-2 rounded-md border border-emerald-200 bg-emerald-50 px-3 py-2 text-sm text-emerald-800"
                  >
                    <CheckCircle2
                      className="mt-0.5 size-4 shrink-0"
                      aria-hidden="true"
                    />
                    <span>
                      {audio.review_applied_at
                        ? `AI 判断这份转写可以进入复盘，已将 ${audio.review_question_groups.length} 组 / ${reviewQuestionCount} 道问题草稿写入问题卡。`
                        : `AI 判断这份转写可以进入复盘，已生成 ${audio.review_question_groups.length} 组 / ${reviewQuestionCount} 道问题草稿；尚未写入问题卡。`}
                    </span>
                  </p>
                )}
                <p className="text-xs text-slate-500">
                  {audio.review_provider} / {audio.review_model_name}
                </p>
              </div>
            )}

            {!audio.review_applied_at && (
              <div className="mt-4 flex flex-wrap items-center gap-2">
                <button
                  type="button"
                  onClick={() => void handleReview()}
                  disabled={
                    isReviewing ||
                    isApplying ||
                    !displayedTranscript.trim() ||
                    audio.status !== "completed"
                  }
                  className="inline-flex items-center gap-2 rounded-md border border-teal-300 bg-white px-3 py-2 text-sm font-medium text-teal-800 transition hover:bg-teal-50 disabled:cursor-not-allowed disabled:opacity-60"
                >
                  {isReviewing ? (
                    <LoaderCircle
                      className="size-4 animate-spin"
                      aria-hidden="true"
                    />
                  ) : (
                    <Sparkles className="size-4" aria-hidden="true" />
                  )}
                  {isReviewing
                    ? "正在审核转写…"
                    : hasCurrentReview
                      ? "重新审核转写"
                      : "开始 AI 审核"}
                </button>
                {audio.review_is_reasonable === true && !reviewIsStale && (
                  <button
                    type="button"
                    onClick={() => void handleApply()}
                    disabled={isReviewing || isApplying}
                    className="inline-flex items-center gap-2 rounded-md bg-teal-700 px-3 py-2 text-sm font-medium text-white transition hover:bg-teal-800 disabled:cursor-not-allowed disabled:opacity-60"
                  >
                    {isApplying && (
                      <LoaderCircle
                        className="size-4 animate-spin"
                        aria-hidden="true"
                      />
                    )}
                    {isApplying ? "正在应用到问题卡…" : "应用草稿到问题卡"}
                  </button>
                )}
              </div>
            )}

            {audio.review_applied_at && (
              <p className="mt-3 rounded-md bg-teal-100 px-3 py-2 text-sm text-teal-900">
                审核草稿已写入问题卡。你可以继续在下方编辑问题、补充回答，或开始 AI
                诊断。
              </p>
            )}
          </div>
        )}
      </div>
    </section>
  );
}
