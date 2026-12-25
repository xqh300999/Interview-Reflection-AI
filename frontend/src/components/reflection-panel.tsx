"use client";

import {
  type ChangeEvent,
  type FormEvent,
  useEffect,
  useId,
  useRef,
  useState,
} from "react";
import {
  AlertCircle,
  AudioLines,
  CheckCircle2,
  LoaderCircle,
  Mic,
  Pause,
  Play,
  RotateCcw,
  Save,
  Square,
  Trash2,
  X,
} from "lucide-react";

import {
  ApiRequestError,
  deleteReflection,
  getReflection,
  saveReflection,
  transcribeReflection,
  type ReflectionRecord,
} from "@/lib/api";

const MAX_AUDIO_BYTES = 10_000_000;
const fieldClass =
  "mt-1.5 w-full rounded-md border border-slate-300 bg-white px-3 py-2 text-sm text-slate-900 shadow-sm outline-none transition focus:border-teal-500 focus:ring-2 focus:ring-teal-100 disabled:bg-slate-100 disabled:text-slate-500";

function messageOf(error: unknown, fallback: string): string {
  return error instanceof Error && error.message ? error.message : fallback;
}

function formatDate(value: string): string {
  const date = new Date(/(?:Z|[+-]\d{2}:\d{2})$/i.test(value) ? value : `${value}Z`);
  if (Number.isNaN(date.getTime())) {
    return "时间未知";
  }
  return date.toLocaleString("zh-CN", {
    year: "numeric",
    month: "2-digit",
    day: "2-digit",
    hour: "2-digit",
    minute: "2-digit",
    hour12: false,
  });
}

type RecorderPhase = "idle" | "requesting" | "recording" | "paused" | "stopping";

type FailedTranscription = {
  audio: File;
  source: "upload" | "recording";
};

function formatRecordingDuration(seconds: number): string {
  const minutes = Math.floor(seconds / 60)
    .toString()
    .padStart(2, "0");
  const remainder = (seconds % 60).toString().padStart(2, "0");
  return `${minutes}:${remainder}`;
}

function preferredRecorderMimeType(): string | null {
  const candidates = [
    "audio/webm;codecs=opus",
    "audio/webm",
    "audio/mp4",
    "audio/ogg;codecs=opus",
  ];
  return candidates.find((candidate) => MediaRecorder.isTypeSupported(candidate)) ?? null;
}

function recordingAudioFile(blob: Blob): File {
  const mediaType = blob.type.split(";", 1)[0].trim().toLowerCase() || "audio/webm";
  const extensions: Record<string, string> = {
    "audio/mp4": "m4a",
    "audio/ogg": "ogg",
    "audio/wav": "wav",
    "audio/webm": "webm",
  };
  const extension = extensions[mediaType] ?? "webm";
  return new File([blob], `reflection-recording-${Date.now()}.${extension}`, {
    type: mediaType,
  });
}

function microphoneErrorMessage(failure: unknown): string {
  if (failure instanceof DOMException) {
    if (failure.name === "NotAllowedError" || failure.name === "PermissionDeniedError") {
      return "未获得麦克风权限。请在浏览器地址栏允许麦克风权限后重试，或上传已有音频。";
    }
    if (failure.name === "NotFoundError" || failure.name === "DevicesNotFoundError") {
      return "未找到可用的麦克风。请连接麦克风后重试，或上传已有音频。";
    }
    if (failure.name === "NotReadableError" || failure.name === "TrackStartError") {
      return "麦克风当前无法使用，可能被其他程序占用。请关闭占用后重试，或上传已有音频。";
    }
    if (failure.name === "SecurityError") {
      return "当前页面不安全，浏览器不允许使用麦克风。请通过 localhost 或 HTTPS 访问，或上传已有音频。";
    }
  }
  return "无法打开麦克风。请检查浏览器和系统的麦克风权限后重试，或上传已有音频。";
}

function recorderStatusText(phase: RecorderPhase): string {
  switch (phase) {
    case "requesting":
      return "正在请求麦克风权限，请在浏览器提示中允许；如拒绝，可稍后重试或上传已有音频。";
    case "recording":
      return "正在录音。完成后点击“停止并转写”；录音不保存，也不提供回放。";
    case "paused":
      return "录音已暂停。点击“继续录音”接着录；“重录”会放弃本次录音并立即重新开始。";
    case "stopping":
      return "正在结束录音并准备转写…";
    case "idle":
      return "点击“开始录音”时才会请求麦克风权限。录音不保存，也可直接上传已有音频。";
  }
}

export default function ReflectionPanel({ questionId }: { questionId: string }) {
  const formId = useId();
  const [reflection, setReflection] = useState<ReflectionRecord | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [loadError, setLoadError] = useState("");
  const [reloadKey, setReloadKey] = useState(0);
  const [transcript, setTranscript] = useState("");
  const [selfRating, setSelfRating] = useState("");
  const [keyReason, setKeyReason] = useState("");
  const [nextAction, setNextAction] = useState("");
  const [isSaving, setIsSaving] = useState(false);
  const [isDeleting, setIsDeleting] = useState(false);
  const [isTranscribing, setIsTranscribing] = useState(false);
  const [isConfirmingDelete, setIsConfirmingDelete] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [recorderPhase, setRecorderPhase] = useState<RecorderPhase>("idle");
  const [recordingSeconds, setRecordingSeconds] = useState(0);
  const [failedTranscription, setFailedTranscription] =
    useState<FailedTranscription | null>(null);
  const isMountedRef = useRef(true);
  const recorderRef = useRef<MediaRecorder | null>(null);
  const mediaStreamRef = useRef<MediaStream | null>(null);
  const audioChunksRef = useRef<Blob[]>([]);
  const recordingTimerRef = useRef<number | null>(null);
  const transcriptionAttemptRef = useRef<{ signature: string; key: string } | null>(
    null,
  );

  useEffect(() => {
    isMountedRef.current = true;
    return () => {
      isMountedRef.current = false;
      const recorder = recorderRef.current;
      if (recorder) {
        recorder.ondataavailable = null;
        recorder.onerror = null;
        recorder.onstop = null;
        if (recorder.state !== "inactive") {
          recorder.stop();
        }
      }
      mediaStreamRef.current?.getTracks().forEach((track) => track.stop());
      mediaStreamRef.current = null;
      recorderRef.current = null;
      if (recordingTimerRef.current !== null) {
        window.clearInterval(recordingTimerRef.current);
        recordingTimerRef.current = null;
      }
    };
  }, []);

  useEffect(() => {
    let cancelled = false;

    getReflection(questionId)
      .then((item) => {
        if (cancelled) {
          return;
        }
        setReflection(item);
        setTranscript(item?.transcript ?? "");
        setSelfRating(item?.self_rating?.toString() ?? "");
        setKeyReason(item?.key_reason ?? "");
        setNextAction(item?.next_action ?? "");
        setLoadError("");
      })
      .catch((loadFailure: unknown) => {
        if (!cancelled) {
          setLoadError(messageOf(loadFailure, "加载反思记录失败"));
        }
      })
      .finally(() => {
        if (!cancelled) {
          setIsLoading(false);
        }
      });

    return () => {
      cancelled = true;
    };
  }, [questionId, reloadKey]);

  function clearRecordingTimer() {
    if (recordingTimerRef.current !== null) {
      window.clearInterval(recordingTimerRef.current);
      recordingTimerRef.current = null;
    }
  }

  function startRecordingTimer() {
    clearRecordingTimer();
    recordingTimerRef.current = window.setInterval(() => {
      setRecordingSeconds((seconds) => seconds + 1);
    }, 1000);
  }

  function releaseMicrophone() {
    mediaStreamRef.current?.getTracks().forEach((track) => track.stop());
    mediaStreamRef.current = null;
  }

  function discardActiveRecording() {
    const recorder = recorderRef.current;
    if (recorder) {
      recorder.ondataavailable = null;
      recorder.onerror = null;
      recorder.onstop = null;
      if (recorder.state !== "inactive") {
        recorder.stop();
      }
    }
    recorderRef.current = null;
    audioChunksRef.current = [];
    clearRecordingTimer();
    releaseMicrophone();
    setRecorderPhase("idle");
    setRecordingSeconds(0);
  }

  async function transcribeAudioFile(
    audio: File,
    source: "upload" | "recording",
  ) {
    setError("");
    setNotice("");
    setIsTranscribing(true);
    setFailedTranscription(null);
    const signature = `${questionId}:${source}:${audio.name}:${audio.size}:${audio.lastModified}`;
    if (transcriptionAttemptRef.current?.signature !== signature) {
      transcriptionAttemptRef.current = {
        signature,
        key: crypto.randomUUID(),
      };
    }
    const idempotencyKey = transcriptionAttemptRef.current.key;
    try {
      const result = await transcribeReflection(questionId, audio, idempotencyKey);
      setTranscript(result.transcript);
      const seconds = (result.latency_ms / 1000).toFixed(1);
      const sourceLabel = source === "recording" ? "录音" : "上传的音频";
      setNotice(`${sourceLabel}转写完成（${result.model_name}，${seconds} 秒）。请先核对文字，再点击保存。`);
      transcriptionAttemptRef.current = null;
    } catch (transcribeFailure: unknown) {
      const isClientError =
        transcribeFailure instanceof ApiRequestError &&
        transcribeFailure.status >= 400 &&
        transcribeFailure.status < 500 &&
        transcribeFailure.status !== 408 &&
        transcribeFailure.status !== 429;
      if (isClientError) {
        transcriptionAttemptRef.current = null;
        setFailedTranscription(null);
      } else {
        setFailedTranscription({ audio, source });
      }
      setError(messageOf(transcribeFailure, "语音转写失败"));
    } finally {
      setIsTranscribing(false);
    }
  }

  async function beginRecording() {
    if (
      typeof navigator === "undefined" ||
      typeof navigator.mediaDevices?.getUserMedia !== "function" ||
      typeof MediaRecorder === "undefined"
    ) {
      setError("当前浏览器不支持麦克风录音。请使用最新版 Edge 或 Chrome，或上传已有音频。");
      return;
    }

    setError("");
    setNotice("");
    setFailedTranscription(null);
    transcriptionAttemptRef.current = null;
    setRecordingSeconds(0);
    setRecorderPhase("requesting");
    let stream: MediaStream | null = null;
    try {
      stream = await navigator.mediaDevices.getUserMedia({
        audio: true,
        video: false,
      });
      if (!isMountedRef.current) {
        stream.getTracks().forEach((track) => track.stop());
        return;
      }

      const mimeType = preferredRecorderMimeType();
      const recorder = mimeType
        ? new MediaRecorder(stream, { mimeType })
        : new MediaRecorder(stream);
      mediaStreamRef.current = stream;
      recorderRef.current = recorder;
      audioChunksRef.current = [];

      recorder.ondataavailable = (event) => {
        if (event.data.size > 0) {
          audioChunksRef.current.push(event.data);
        }
      };
      recorder.onerror = () => {
        recorder.ondataavailable = null;
        recorder.onerror = null;
        recorder.onstop = null;
        recorderRef.current = null;
        audioChunksRef.current = [];
        clearRecordingTimer();
        releaseMicrophone();
        if (isMountedRef.current) {
          setRecorderPhase("idle");
          setNotice("");
          setError("录音中断，请检查麦克风后重试，或上传已有音频。");
        }
      };
      recorder.onstop = () => {
        const chunks = audioChunksRef.current;
        const recorded = new Blob(chunks, {
          type: recorder.mimeType || chunks[0]?.type || "audio/webm",
        });
        audioChunksRef.current = [];
        recorderRef.current = null;
        clearRecordingTimer();
        releaseMicrophone();
        if (!isMountedRef.current) {
          return;
        }
        setRecorderPhase("idle");
        setRecordingSeconds(0);
        if (recorded.size === 0) {
          setError("没有录到音频，请检查麦克风后重试，或上传已有音频。");
          return;
        }
        if (recorded.size > MAX_AUDIO_BYTES) {
          setError("录音超过 10MB 限制，未发送转写。请缩短录音后重试。");
          return;
        }
        void transcribeAudioFile(recordingAudioFile(recorded), "recording");
      };

      recorder.start();
      setRecorderPhase("recording");
      startRecordingTimer();
      setNotice("录音中。录音只在浏览器内存中用于转写，不会保存；完成后请点击“停止并转写”。");
    } catch (startFailure: unknown) {
      const recorder = recorderRef.current;
      if (recorder) {
        recorder.ondataavailable = null;
        recorder.onerror = null;
        recorder.onstop = null;
      }
      recorderRef.current = null;
      audioChunksRef.current = [];
      clearRecordingTimer();
      releaseMicrophone();
      if (isMountedRef.current) {
        setRecorderPhase("idle");
        setError(microphoneErrorMessage(startFailure));
      }
    }
  }

  function handlePauseRecording() {
    const recorder = recorderRef.current;
    if (!recorder || recorder.state !== "recording") {
      return;
    }
    recorder.pause();
    clearRecordingTimer();
    setRecorderPhase("paused");
    setNotice("录音已暂停。点击“继续录音”接着录，或停止并转写。");
  }

  function handleResumeRecording() {
    const recorder = recorderRef.current;
    if (!recorder || recorder.state !== "paused") {
      return;
    }
    recorder.resume();
    setRecorderPhase("recording");
    startRecordingTimer();
    setNotice("录音中。完成后请点击“停止并转写”。");
  }

  function handleStopRecording() {
    const recorder = recorderRef.current;
    if (!recorder || recorder.state === "inactive") {
      return;
    }
    clearRecordingTimer();
    setRecorderPhase("stopping");
    setNotice("已停止录音，正在准备转写…");
    recorder.stop();
  }

  function handleReRecord() {
    discardActiveRecording();
    void beginRecording();
  }

  async function handleTranscribe(event: ChangeEvent<HTMLInputElement>) {
    const file = event.currentTarget.files?.[0];
    event.currentTarget.value = "";
    if (!file) {
      return;
    }
    if (file.size > MAX_AUDIO_BYTES) {
      setFailedTranscription(null);
      transcriptionAttemptRef.current = null;
      setError("音频文件超过 10MB 限制。");
      return;
    }

    await transcribeAudioFile(file, "upload");
  }

  async function handleSave(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const cleaned = transcript.trim();
    if (!cleaned) {
      setError("请先填写反思文字。");
      return;
    }

    setError("");
    setNotice("");
    setIsSaving(true);
    try {
      const saved = await saveReflection(questionId, {
        transcript: cleaned,
        self_rating: selfRating === "" ? null : Number(selfRating),
        key_reason: keyReason.trim() || null,
        next_action: nextAction.trim() || null,
      });
      setReflection(saved);
      setTranscript(saved.transcript);
      setSelfRating(saved.self_rating?.toString() ?? "");
      setKeyReason(saved.key_reason ?? "");
      setNextAction(saved.next_action ?? "");
      setIsConfirmingDelete(false);
      setNotice("反思已保存。");
    } catch (saveFailure: unknown) {
      setError(messageOf(saveFailure, "保存反思失败"));
    } finally {
      setIsSaving(false);
    }
  }

  async function handleDelete() {
    if (!isConfirmingDelete) {
      setIsConfirmingDelete(true);
      setError("");
      setNotice("");
      return;
    }

    setError("");
    setNotice("");
    setIsDeleting(true);
    try {
      await deleteReflection(questionId);
      setReflection(null);
      setTranscript("");
      setSelfRating("");
      setKeyReason("");
      setNextAction("");
      setIsConfirmingDelete(false);
      setNotice("反思已删除。音频只在转写时使用，没有保存。");
    } catch (deleteFailure: unknown) {
      setError(messageOf(deleteFailure, "删除反思失败"));
    } finally {
      setIsDeleting(false);
    }
  }

  if (isLoading) {
    return (
      <section
        aria-label="语音反思"
        className="mt-5 rounded-lg border border-slate-200 bg-slate-50 p-4"
      >
        <div className="flex items-center gap-2 text-xs text-slate-500" role="status">
          <LoaderCircle className="size-4 animate-spin" aria-hidden="true" />
          正在读取反思记录…
        </div>
      </section>
    );
  }

  if (loadError) {
    return (
      <section
        aria-label="语音反思"
        className="mt-5 rounded-lg border border-amber-200 bg-amber-50 p-4"
      >
        <p className="flex items-start gap-2 text-xs leading-5 text-amber-800" role="alert">
          <AlertCircle className="mt-0.5 size-3.5 shrink-0" aria-hidden="true" />
          {loadError}
        </p>
        <button
          type="button"
          onClick={() => {
            setIsLoading(true);
            setLoadError("");
            setReloadKey((key) => key + 1);
          }}
          className="mt-2 rounded-md border border-amber-300 bg-white px-3 py-1.5 text-xs font-medium text-amber-800 hover:bg-amber-100"
        >
          重试
        </button>
      </section>
    );
  }

  const controlsBusy = isSaving || isDeleting || isTranscribing;
  const busy = controlsBusy || recorderPhase !== "idle";

  return (
    <section
      aria-label="语音反思"
      className="mt-5 rounded-lg border border-slate-200 bg-slate-50 p-4"
    >
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div>
          <p className="flex items-center gap-2 text-sm font-semibold text-slate-900">
            <AudioLines className="size-4 text-teal-700" aria-hidden="true" />
            语音反思
          </p>
          <p className="mt-1 text-xs leading-5 text-slate-500">
            点击开始录音（可暂停、重录），或上传已有音频转成文字，再自行修改。音频只在本次转写请求中使用，不保存。
          </p>
        </div>
        {reflection && (
          <span className="rounded-full bg-teal-50 px-2.5 py-1 text-xs font-medium text-teal-800">
            已保存 · {formatDate(reflection.updated_at)}
          </span>
        )}
      </div>

      <div className="mt-4 rounded-md border border-slate-200 bg-white p-3">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <p className="flex items-center gap-2 text-xs font-medium text-slate-700">
            <Mic className="size-3.5 text-teal-700" aria-hidden="true" />
            直接录音
          </p>
          {(recorderPhase === "recording" || recorderPhase === "paused") && (
            <span
              role="timer"
              aria-label={`已录制 ${formatRecordingDuration(recordingSeconds)}`}
              className="font-mono text-base font-semibold tabular-nums text-teal-800"
            >
              {formatRecordingDuration(recordingSeconds)}
            </span>
          )}
        </div>

        <div className="mt-2 flex flex-wrap items-center gap-2">
          {recorderPhase === "idle" && (
            <button
              type="button"
              onClick={() => void beginRecording()}
              disabled={controlsBusy}
              className="inline-flex items-center gap-1.5 rounded-md bg-teal-700 px-3 py-2 text-sm font-medium text-white transition hover:bg-teal-800 disabled:cursor-not-allowed disabled:opacity-60"
            >
              <Mic className="size-4" aria-hidden="true" />
              开始录音
            </button>
          )}

          {recorderPhase === "requesting" && (
            <button
              type="button"
              disabled
              className="inline-flex items-center gap-1.5 rounded-md bg-teal-700 px-3 py-2 text-sm font-medium text-white opacity-60"
            >
              <LoaderCircle className="size-4 animate-spin" aria-hidden="true" />
              等待麦克风权限…
            </button>
          )}

          {recorderPhase === "recording" && (
            <>
              <button
                type="button"
                onClick={handlePauseRecording}
                disabled={controlsBusy}
                className="inline-flex items-center gap-1.5 rounded-md border border-slate-300 bg-white px-3 py-2 text-sm font-medium text-slate-700 transition hover:bg-slate-50 disabled:cursor-not-allowed disabled:opacity-60"
              >
                <Pause className="size-4" aria-hidden="true" />
                暂停
              </button>
              <button
                type="button"
                onClick={handleStopRecording}
                disabled={controlsBusy}
                className="inline-flex items-center gap-1.5 rounded-md border border-teal-700 bg-white px-3 py-2 text-sm font-medium text-teal-800 transition hover:bg-teal-50 disabled:cursor-not-allowed disabled:opacity-60"
              >
                <Square className="size-4" aria-hidden="true" />
                停止并转写
              </button>
              <button
                type="button"
                onClick={handleReRecord}
                disabled={controlsBusy}
                className="inline-flex items-center gap-1.5 rounded-md border border-amber-300 bg-white px-3 py-2 text-sm font-medium text-amber-800 transition hover:bg-amber-50 disabled:cursor-not-allowed disabled:opacity-60"
              >
                <RotateCcw className="size-4" aria-hidden="true" />
                重录
              </button>
            </>
          )}

          {recorderPhase === "paused" && (
            <>
              <button
                type="button"
                onClick={handleResumeRecording}
                disabled={controlsBusy}
                className="inline-flex items-center gap-1.5 rounded-md bg-teal-700 px-3 py-2 text-sm font-medium text-white transition hover:bg-teal-800 disabled:cursor-not-allowed disabled:opacity-60"
              >
                <Play className="size-4" aria-hidden="true" />
                继续录音
              </button>
              <button
                type="button"
                onClick={handleStopRecording}
                disabled={controlsBusy}
                className="inline-flex items-center gap-1.5 rounded-md border border-teal-700 bg-white px-3 py-2 text-sm font-medium text-teal-800 transition hover:bg-teal-50 disabled:cursor-not-allowed disabled:opacity-60"
              >
                <Square className="size-4" aria-hidden="true" />
                停止并转写
              </button>
              <button
                type="button"
                onClick={handleReRecord}
                disabled={controlsBusy}
                className="inline-flex items-center gap-1.5 rounded-md border border-amber-300 bg-white px-3 py-2 text-sm font-medium text-amber-800 transition hover:bg-amber-50 disabled:cursor-not-allowed disabled:opacity-60"
              >
                <RotateCcw className="size-4" aria-hidden="true" />
                重录
              </button>
            </>
          )}

          {recorderPhase === "stopping" && (
            <button
              type="button"
              disabled
              className="inline-flex items-center gap-1.5 rounded-md bg-teal-700 px-3 py-2 text-sm font-medium text-white opacity-60"
            >
              <LoaderCircle className="size-4 animate-spin" aria-hidden="true" />
              正在准备转写…
            </button>
          )}
        </div>

        <p className="mt-2 text-xs leading-5 text-slate-500" role="status">
          {recorderStatusText(recorderPhase)}
        </p>
      </div>

      <div className="mt-4">
        <label
          htmlFor={`${formId}-audio`}
          className="block text-xs font-medium text-slate-600"
        >
          选择音频并转写
        </label>
        <input
          id={`${formId}-audio`}
          type="file"
          accept="audio/*,.webm,.wav,.mp3,.m4a,.ogg,.flac"
          onChange={handleTranscribe}
          disabled={busy}
          className="mt-1.5 block w-full text-xs text-slate-600 file:mr-3 file:rounded-md file:border-0 file:bg-teal-50 file:px-3 file:py-2 file:text-sm file:font-medium file:text-teal-700 hover:file:bg-teal-100 disabled:cursor-not-allowed disabled:opacity-60"
        />
        <p className="mt-1.5 text-xs leading-5 text-slate-500">
          支持常见音频格式，单文件不超过 10MB；转写结果会填入下方，保存前可修改。
        </p>
        {isTranscribing && (
          <p className="mt-2 flex items-center gap-2 text-xs text-slate-500" role="status">
            <LoaderCircle className="size-3.5 animate-spin" aria-hidden="true" />
            正在转写，请稍候…
          </p>
        )}
      </div>

      <form onSubmit={handleSave} className="mt-4 space-y-3">
        <div>
          <label
            htmlFor={`${formId}-transcript`}
            className="block text-xs font-medium text-slate-600"
          >
            反思文字
          </label>
          <textarea
            id={`${formId}-transcript`}
            value={transcript}
            onChange={(event) => setTranscript(event.target.value)}
            disabled={busy}
            maxLength={50_000}
            rows={5}
            placeholder="转写后的文字会出现在这里，可以补充、删改。"
            className={`${fieldClass} resize-y leading-6`}
          />
        </div>

        <div className="grid gap-3 sm:grid-cols-2">
          <div>
            <label
              htmlFor={`${formId}-rating`}
              className="block text-xs font-medium text-slate-600"
            >
              这次回答自评
            </label>
            <select
              id={`${formId}-rating`}
              value={selfRating}
              onChange={(event) => setSelfRating(event.target.value)}
              disabled={busy}
              className={fieldClass}
            >
              <option value="">暂不评分</option>
              <option value="1">1 分 · 还没讲清</option>
              <option value="2">2 分 · 有基本轮廓</option>
              <option value="3">3 分 · 基本说清</option>
              <option value="4">4 分 · 比较扎实</option>
              <option value="5">5 分 · 能经得起追问</option>
            </select>
          </div>
          <div>
            <label
              htmlFor={`${formId}-reason`}
              className="block text-xs font-medium text-slate-600"
            >
              主要原因（可选）
            </label>
            <input
              id={`${formId}-reason`}
              value={keyReason}
              onChange={(event) => setKeyReason(event.target.value)}
              disabled={busy}
              maxLength={2_000}
              placeholder="比如：漏讲了故障边界。"
              className={fieldClass}
            />
          </div>
        </div>

        <div>
          <label
            htmlFor={`${formId}-next`}
            className="block text-xs font-medium text-slate-600"
          >
            下一次先改什么（可选）
          </label>
          <input
            id={`${formId}-next`}
            value={nextAction}
            onChange={(event) => setNextAction(event.target.value)}
            disabled={busy}
            maxLength={2_000}
            placeholder="写一个下次回答时能直接执行的动作。"
            className={fieldClass}
          />
        </div>

        {error && (
          <p
            role="alert"
            className="flex items-start gap-2 rounded-md border border-red-200 bg-red-50 px-3 py-2 text-xs leading-5 text-red-800"
          >
            <AlertCircle className="mt-0.5 size-3.5 shrink-0" aria-hidden="true" />
            {error}
          </p>
        )}
        {failedTranscription && (
          <button
            type="button"
            onClick={() =>
              void transcribeAudioFile(
                failedTranscription.audio,
                failedTranscription.source,
              )
            }
            disabled={busy}
            className="inline-flex items-center gap-1.5 rounded-md border border-amber-300 bg-amber-50 px-3 py-1.5 text-xs font-medium text-amber-900 transition hover:bg-amber-100 disabled:cursor-not-allowed disabled:opacity-60"
          >
            <RotateCcw className="size-3.5" aria-hidden="true" />
            {isTranscribing ? "正在重试…" : "重试同一段音频"}
          </button>
        )}
        {notice && (
          <p
            role="status"
            className="flex items-start gap-2 rounded-md border border-teal-200 bg-teal-50 px-3 py-2 text-xs leading-5 text-teal-800"
          >
            <CheckCircle2 className="mt-0.5 size-3.5 shrink-0" aria-hidden="true" />
            {notice}
          </p>
        )}

        <div className="flex flex-wrap items-center gap-2">
          <button
            type="submit"
            disabled={busy || !transcript.trim()}
            className="inline-flex items-center gap-1.5 rounded-md bg-teal-700 px-4 py-2 text-sm font-medium text-white transition hover:bg-teal-800 disabled:cursor-not-allowed disabled:opacity-60"
          >
            {isSaving ? (
              <LoaderCircle className="size-4 animate-spin" aria-hidden="true" />
            ) : (
              <Save className="size-4" aria-hidden="true" />
            )}
            {isSaving ? "正在保存…" : reflection ? "保存修改" : "保存反思"}
          </button>
          {reflection && !isConfirmingDelete && (
            <button
              type="button"
              onClick={handleDelete}
              disabled={busy}
              className="inline-flex items-center gap-1.5 rounded-md border border-red-200 bg-white px-3 py-2 text-sm font-medium text-red-700 transition hover:bg-red-50 disabled:cursor-not-allowed disabled:opacity-60"
            >
              <Trash2 className="size-4" aria-hidden="true" />
              删除反思
            </button>
          )}
        </div>
      </form>

      {reflection && isConfirmingDelete && (
        <div
          role="alert"
          className="mt-3 rounded-md border border-red-200 bg-red-50 p-3"
        >
          <p className="text-xs leading-5 text-red-800">
            删除后会移除这段反思文字、自评和下一步。此操作不能撤销，要重新写。音频本来就没有保存。
          </p>
          <div className="mt-2 flex flex-wrap gap-2">
            <button
              type="button"
              onClick={handleDelete}
              disabled={busy}
              className="inline-flex items-center gap-1.5 rounded-md bg-red-700 px-3 py-1.5 text-xs font-medium text-white transition hover:bg-red-800 disabled:cursor-not-allowed disabled:opacity-60"
            >
              {isDeleting ? (
                <LoaderCircle className="size-3.5 animate-spin" aria-hidden="true" />
              ) : (
                <Trash2 className="size-3.5" aria-hidden="true" />
              )}
              {isDeleting ? "正在删除…" : "确认删除"}
            </button>
            <button
              type="button"
              onClick={() => setIsConfirmingDelete(false)}
              disabled={busy}
              className="inline-flex items-center gap-1.5 rounded-md border border-slate-300 bg-white px-3 py-1.5 text-xs font-medium text-slate-600 transition hover:bg-slate-50 disabled:cursor-not-allowed disabled:opacity-60"
            >
              <X className="size-3.5" aria-hidden="true" />
              取消
            </button>
          </div>
        </div>
      )}
    </section>
  );
}
