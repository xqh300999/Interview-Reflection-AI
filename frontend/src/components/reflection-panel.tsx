"use client";

import {
  type ChangeEvent,
  type FormEvent,
  useEffect,
  useId,
  useState,
} from "react";
import {
  AlertCircle,
  AudioLines,
  CheckCircle2,
  LoaderCircle,
  Save,
  Trash2,
  X,
} from "lucide-react";

import {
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

  async function handleTranscribe(event: ChangeEvent<HTMLInputElement>) {
    const file = event.currentTarget.files?.[0];
    event.currentTarget.value = "";
    if (!file) {
      return;
    }
    if (file.size > MAX_AUDIO_BYTES) {
      setError("音频文件超过 10MB 限制。");
      return;
    }

    setError("");
    setNotice("");
    setIsTranscribing(true);
    try {
      const result = await transcribeReflection(questionId, file);
      setTranscript(result.transcript);
      const seconds = (result.latency_ms / 1000).toFixed(1);
      setNotice(`转写完成（${result.model_name}，${seconds} 秒）。请先核对文字，再点击保存。`);
    } catch (transcribeFailure: unknown) {
      setError(messageOf(transcribeFailure, "语音转写失败"));
    } finally {
      setIsTranscribing(false);
    }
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

  const busy = isSaving || isDeleting || isTranscribing;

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
            上传一段音频转成文字，再自行修改。音频只在本次转写请求中使用，不保存。
          </p>
        </div>
        {reflection && (
          <span className="rounded-full bg-teal-50 px-2.5 py-1 text-xs font-medium text-teal-800">
            已保存 · {formatDate(reflection.updated_at)}
          </span>
        )}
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
