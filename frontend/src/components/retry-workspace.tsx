"use client";

import { type FormEvent, useEffect, useId, useState } from "react";
import Link from "next/link";
import {
  ArrowLeft,
  ArrowRight,
  BookOpenCheck,
  Check,
  LoaderCircle,
  RotateCcw,
} from "lucide-react";

import {
  createRetryAnswer,
  getRetryWorkspace,
  saveRetryComparison,
  type RetryAnswer,
  type RetryAssessment,
  type RetryComparison,
  type RetryComparisonDimension,
  type RetryWorkspaceResponse,
} from "@/lib/api";

type DimensionKey = keyof RetryComparison;

type DimensionFormValue = {
  assessment: RetryAssessment | "";
  note: string;
  helpful: boolean;
};

type ComparisonFormValues = Record<DimensionKey, DimensionFormValue>;

const DIMENSIONS: Array<{
  key: DimensionKey;
  title: string;
  hint: string;
}> = [
  {
    key: "conclusion",
    title: "结论",
    hint: "是否先给出了清楚、直接的判断？",
  },
  {
    key: "evidence",
    title: "证据",
    hint: "是否用具体数据、例子或事实支撑结论？",
  },
  {
    key: "boundary",
    title: "边界与取舍",
    hint: "是否说明了适用范围、代价或其他可能方案？",
  },
];

const ASSESSMENT_OPTIONS: Array<{ value: RetryAssessment; label: string }> = [
  { value: "better", label: "更好" },
  { value: "same", label: "持平" },
  { value: "worse", label: "更差" },
];

function parseApiDate(value: string): Date {
  return new Date(/(?:Z|[+-]\d{2}:\d{2})$/i.test(value) ? value : `${value}Z`);
}

function formatDate(value: string): string {
  const date = parseApiDate(value);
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

function emptyComparisonForm(): ComparisonFormValues {
  return {
    conclusion: { assessment: "", note: "", helpful: false },
    evidence: { assessment: "", note: "", helpful: false },
    boundary: { assessment: "", note: "", helpful: false },
  };
}

function comparisonToForm(
  comparison: RetryComparison | null,
): ComparisonFormValues {
  if (!comparison) {
    return emptyComparisonForm();
  }
  return {
    conclusion: { ...comparison.conclusion },
    evidence: { ...comparison.evidence },
    boundary: { ...comparison.boundary },
  };
}

function formToComparison(values: ComparisonFormValues): RetryComparison {
  function dimension(key: DimensionKey): RetryComparisonDimension {
    const value = values[key];
    if (!value.assessment) {
      throw new Error("请先为每个维度选择一个判断。");
    }
    return {
      assessment: value.assessment,
      note: value.note.trim(),
      helpful: value.helpful,
    };
  }

  return {
    conclusion: dimension("conclusion"),
    evidence: dimension("evidence"),
    boundary: dimension("boundary"),
  };
}

function questionTypeLabel(questionType: string): string {
  if (questionType === "follow_up") {
    return "追问";
  }
  if (questionType === "main") {
    return "主问题";
  }
  if (questionType === "clarification") {
    return "澄清";
  }
  return questionType;
}

type ComparisonEditorProps = {
  retry: RetryAnswer;
  onSave: (payload: RetryComparison) => Promise<void>;
};

function ComparisonEditor({ retry, onSave }: ComparisonEditorProps) {
  const formId = useId();
  const [values, setValues] = useState<ComparisonFormValues>(() =>
    comparisonToForm(retry.comparison),
  );
  const [error, setError] = useState("");
  const [isSaving, setIsSaving] = useState(false);

  function updateDimension(
    key: DimensionKey,
    patch: Partial<DimensionFormValue>,
  ) {
    setValues((current) => ({
      ...current,
      [key]: { ...current[key], ...patch },
    }));
  }

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");

    const missingAssessment = DIMENSIONS.find(
      (dimension) => !values[dimension.key].assessment,
    );
    if (missingAssessment) {
      setError(`请先判断“${missingAssessment.title}”这一维度是否更好。`);
      return;
    }
    const missingNote = DIMENSIONS.find(
      (dimension) =>
        values[dimension.key].helpful && !values[dimension.key].note.trim(),
    );
    if (missingNote) {
      setError(
        `标记“${missingNote.title}”更有帮助时，请写明具体变化。`,
      );
      return;
    }

    setIsSaving(true);
    try {
      await onSave(formToComparison(values));
    } catch (requestError: unknown) {
      setError(
        requestError instanceof Error ? requestError.message : "保存对比失败",
      );
    } finally {
      setIsSaving(false);
    }
  }

  return (
    <form
      onSubmit={handleSubmit}
      className="mt-5 rounded-md border border-slate-200 bg-slate-50 p-4"
    >
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div>
          <h4 className="text-sm font-semibold text-slate-950">
            记录这次重答前后变化
          </h4>
          <p className="mt-1 text-xs leading-5 text-slate-500">
            以本次重答和上一版为对照，逐项标记你的自评。这不是自动 AI
            评分。
          </p>
        </div>
        <button
          type="button"
          onClick={() => {
            setValues(comparisonToForm(retry.comparison));
            setError("");
          }}
          disabled={isSaving}
          className="inline-flex items-center gap-1 text-xs font-medium text-slate-500 hover:text-slate-700 disabled:opacity-60"
        >
          <RotateCcw className="size-3" aria-hidden="true" />
          {retry.comparison ? "还原已保存的对比" : "清空"}
        </button>
      </div>

      <div className="mt-4 space-y-3">
        {DIMENSIONS.map((dimension) => {
          const value = values[dimension.key];
          const assessmentName = `${formId}-${dimension.key}-assessment`;
          const noteId = `${formId}-${dimension.key}-note`;
          return (
            <fieldset
              key={dimension.key}
              className="rounded-md border border-slate-200 bg-white p-4"
            >
              <legend className="px-1 text-sm font-semibold text-slate-900">
                {dimension.title}
              </legend>
              <p className="text-xs text-slate-500">{dimension.hint}</p>
              <div
                className="mt-3 flex flex-wrap gap-x-5 gap-y-2"
                role="radiogroup"
                aria-label={`${dimension.title}对比结果`}
              >
                {ASSESSMENT_OPTIONS.map((option) => (
                  <label
                    key={option.value}
                    className="inline-flex items-center gap-1.5 text-xs text-slate-700"
                  >
                    <input
                      type="radio"
                      name={assessmentName}
                      value={option.value}
                      checked={value.assessment === option.value}
                      onChange={() =>
                        updateDimension(dimension.key, {
                          assessment: option.value,
                        })
                      }
                      disabled={isSaving}
                      className="accent-teal-700"
                    />
                    {option.label}
                  </label>
                ))}
              </div>
              <label
                htmlFor={noteId}
                className="mt-3 block text-xs font-medium text-slate-600"
              >
                具体变化（可选；标记更有帮助时必填）
              </label>
              <textarea
                id={noteId}
                value={value.note}
                onChange={(event) =>
                  updateDimension(dimension.key, { note: event.target.value })
                }
                maxLength={500}
                rows={2}
                placeholder="例如：先说明适用边界，再给出结论。"
                disabled={isSaving}
                className="mt-1 w-full resize-y rounded-md border border-slate-200 bg-white px-3 py-2 text-sm leading-6 text-slate-700 outline-none focus:border-teal-500 disabled:bg-slate-100"
              />
              <div className="mt-2 flex flex-wrap items-center justify-between gap-2">
                <label className="inline-flex items-start gap-2 text-xs text-slate-600">
                  <input
                    type="checkbox"
                    checked={value.helpful}
                    onChange={(event) =>
                      updateDimension(dimension.key, {
                        helpful: event.target.checked,
                      })
                    }
                    disabled={isSaving}
                    className="mt-0.5 accent-teal-700"
                  />
                  这一维度比基准更有帮助
                </label>
                <span className="text-[11px] text-slate-400">
                  {value.note.length}/500
                </span>
              </div>
            </fieldset>
          );
        })}
      </div>

      {error ? (
        <p
          role="alert"
          className="mt-3 rounded-md border border-amber-200 bg-amber-50 px-3 py-2 text-xs text-amber-800"
        >
          {error}
        </p>
      ) : null}

      <button
        type="submit"
        disabled={isSaving}
        className="mt-4 inline-flex items-center gap-1.5 rounded-md bg-teal-700 px-4 py-2 text-sm font-medium text-white transition hover:bg-teal-800 disabled:cursor-not-allowed disabled:opacity-60"
      >
        {isSaving ? (
          <LoaderCircle className="size-4 animate-spin" aria-hidden="true" />
        ) : (
          <Check className="size-4" aria-hidden="true" />
        )}
        {isSaving
          ? "正在保存对比"
          : retry.comparison
            ? "更新我的对比"
            : "保存我的对比"}
      </button>
    </form>
  );
}

export function RetryWorkspace({ questionId }: { questionId: string }) {
  const [workspace, setWorkspace] = useState<RetryWorkspaceResponse | null>(
    null,
  );
  const [isLoading, setIsLoading] = useState(true);
  const [loadError, setLoadError] = useState("");
  const [actionError, setActionError] = useState("");
  const [notice, setNotice] = useState("");
  const [reloadNonce, setReloadNonce] = useState(0);
  const [answerText, setAnswerText] = useState("");
  const [summary, setSummary] = useState("");
  const [isCreating, setIsCreating] = useState(false);
  const [selectedRetryId, setSelectedRetryId] = useState<string | null>(null);

  useEffect(() => {
    let ignored = false;

    getRetryWorkspace(questionId)
      .then((loaded) => {
        if (!ignored) {
          setWorkspace(loaded);
          setSelectedRetryId(loaded.retries.at(-1)?.id ?? null);
        }
      })
      .catch((requestError: unknown) => {
        if (!ignored) {
          setLoadError(
            requestError instanceof Error
              ? requestError.message
              : "加载重答工作区失败",
          );
        }
      })
      .finally(() => {
        if (!ignored) {
          setIsLoading(false);
        }
      });

    return () => {
      ignored = true;
    };
  }, [questionId, reloadNonce]);

  function reload() {
    setIsLoading(true);
    setLoadError("");
    setWorkspace(null);
    setReloadNonce((value) => value + 1);
  }

  async function handleCreateRetry(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setActionError("");
    setNotice("");

    if (!answerText.trim()) {
      setActionError("请先写下这次重答，再保存。");
      return;
    }
    if (answerText.length > 50_000) {
      setActionError("重答文本不能超过 50000 个字符。");
      return;
    }
    if (summary.length > 500) {
      setActionError("可选摘要不能超过 500 个字符。");
      return;
    }

    setIsCreating(true);
    try {
      const created = await createRetryAnswer(questionId, {
        answer_text: answerText,
        summary: summary.trim() || undefined,
      });
      setWorkspace((current) =>
        current
          ? { ...current, retries: [...current.retries, created] }
          : current,
      );
      setSelectedRetryId(created.id);
      setAnswerText("");
      setSummary("");
      setNotice(
        `已保存第 ${created.attempt_no} 次重答。下面可以把它和上一版逐项对比。`,
      );
    } catch (requestError: unknown) {
      setActionError(
        requestError instanceof Error
          ? requestError.message
          : "保存重答失败",
      );
    } finally {
      setIsCreating(false);
    }
  }

  async function handleSaveComparison(
    retry: RetryAnswer,
    payload: RetryComparison,
  ) {
    const updated = await saveRetryComparison(questionId, retry.id, payload);
    setWorkspace((current) =>
      current
        ? {
            ...current,
            retries: current.retries.map((item) =>
              item.id === updated.id ? updated : item,
            ),
          }
        : current,
    );
    setNotice(
      `已保存第 ${retry.attempt_no} 次重答的对比。记得回到复习队列更新掌握状态。`,
    );
  }

  if (isLoading && !workspace) {
    return (
      <main className="min-h-screen bg-slate-50">
        <div className="mx-auto flex min-h-80 max-w-4xl items-center justify-center px-6 py-8">
          <div className="flex items-center gap-2 text-sm text-slate-500">
            <LoaderCircle className="size-4 animate-spin" aria-hidden="true" />
            正在加载重答工作区
          </div>
        </div>
      </main>
    );
  }

  if (!workspace) {
    return (
      <main className="min-h-screen bg-slate-50">
        <div className="mx-auto max-w-4xl px-6 py-8">
          <div
            role="alert"
            className="rounded-lg border border-amber-200 bg-amber-50 p-6 text-center text-sm text-amber-800"
          >
            <p>{loadError || "加载重答工作区失败"}</p>
            <div className="mt-4 flex flex-wrap justify-center gap-2">
              <button
                type="button"
                onClick={reload}
                className="rounded-md border border-amber-300 bg-white px-3 py-2 text-xs font-medium text-amber-800 hover:bg-amber-100"
              >
                重新加载
              </button>
              <Link
                href="/review"
                className="rounded-md px-3 py-2 text-xs font-medium text-amber-800 hover:bg-amber-100"
              >
                返回复习中心
              </Link>
            </div>
          </div>
        </div>
      </main>
    );
  }

  const selectedRetry =
    workspace.retries.find((retry) => retry.id === selectedRetryId) ??
    workspace.retries.at(-1) ??
    null;
  const baselineRetry = selectedRetry
    ? workspace.retries.find(
        (retry) => retry.attempt_no === selectedRetry.attempt_no - 1,
      )
    : null;
  const baselineText =
    selectedRetry && selectedRetry.attempt_no > 1
      ? (baselineRetry?.answer_text ?? null)
      : workspace.original_answer_text;

  return (
    <main className="min-h-screen bg-slate-50">
      <header className="border-b border-slate-200 bg-white">
        <div className="mx-auto flex max-w-4xl items-center gap-4 px-6 py-4">
          <Link
            href="/review"
            className="inline-flex size-9 items-center justify-center rounded-md border border-slate-200 text-slate-600 transition hover:bg-slate-50"
            aria-label="返回复习中心"
          >
            <ArrowLeft className="size-4" aria-hidden="true" />
          </Link>
          <div>
            <p className="text-xs font-semibold uppercase text-teal-700">Retry</p>
            <h1 className="mt-1 text-xl font-semibold text-slate-950">
              重答与对比
            </h1>
          </div>
        </div>
      </header>

      <div className="mx-auto max-w-4xl space-y-5 px-6 py-8">
        <div className="flex items-start gap-3">
          <div className="flex size-10 shrink-0 items-center justify-center rounded-md bg-teal-50 text-teal-700">
            <BookOpenCheck className="size-5" aria-hidden="true" />
          </div>
          <div>
            <h2 className="text-lg font-semibold text-slate-950">
              把同一道题讲得更好
            </h2>
            <p className="mt-1 text-sm leading-6 text-slate-500">
              每次重答都会独立保存。你可以逐项对比上一版的变化；对比来自你的自评，不是自动
              AI 评分。
            </p>
          </div>
        </div>

        <article className="rounded-lg border border-slate-200 bg-white p-5">
          <div className="flex flex-wrap items-center gap-2 text-xs">
            <span className="rounded-full bg-slate-100 px-2.5 py-1 text-slate-600">
              {questionTypeLabel(workspace.question.question_type)}
            </span>
            <span className="rounded-full bg-slate-100 px-2.5 py-1 text-slate-600">
              严重度 {workspace.question.severity}/5
            </span>
            <span className="rounded-full bg-slate-100 px-2.5 py-1 text-slate-600">
              问题组 #{workspace.group.group_no} · {workspace.group.title}
            </span>
          </div>
          <h2 className="mt-3 whitespace-pre-wrap text-base leading-7 font-semibold text-slate-950">
            {workspace.question.question_text}
          </h2>
          <Link
            href={`/sessions/${workspace.session.id}`}
            className="mt-3 inline-flex items-center gap-1 text-xs font-medium text-teal-700 hover:text-teal-800"
          >
            {workspace.session.title}
            <ArrowRight className="size-3" aria-hidden="true" />
          </Link>
        </article>

        <section className="rounded-lg border border-slate-200 bg-white p-5">
          <h2 className="text-sm font-semibold text-slate-950">原回答</h2>
          <p className="mt-3 whitespace-pre-wrap text-sm leading-7 text-slate-700">
            {workspace.original_answer_text ?? "原始复盘没有可用的回答文本。"}
          </p>
        </section>

        <section className="rounded-lg border border-slate-200 bg-white p-5">
          <h2 className="text-sm font-semibold text-slate-950">再答一次</h2>
          <p className="mt-1 text-xs leading-5 text-slate-500">
            先不看完整原文，把这道题重新讲清楚。保存后会生成一个新的重答版本。
          </p>
          <form onSubmit={handleCreateRetry} className="mt-4 space-y-3">
            <div>
              <label
                htmlFor="retry-answer-text"
                className="mb-1 block text-xs font-medium text-slate-600"
              >
                本次重答
              </label>
              <textarea
                id="retry-answer-text"
                value={answerText}
                onChange={(event) => setAnswerText(event.target.value)}
                rows={5}
                maxLength={50_000}
                placeholder="按自己的理解重新回答这道题。"
                disabled={isCreating}
                className="w-full resize-y rounded-md border border-slate-200 bg-white px-3 py-2 text-sm leading-6 text-slate-700 outline-none focus:border-teal-500 disabled:bg-slate-100"
              />
            </div>
            <div>
              <label
                htmlFor="retry-summary"
                className="mb-1 block text-xs font-medium text-slate-600"
              >
                本次摘要（可选）
              </label>
              <input
                id="retry-summary"
                value={summary}
                onChange={(event) => setSummary(event.target.value)}
                maxLength={500}
                placeholder="用一句话记住这次补充了什么。"
                disabled={isCreating}
                className="w-full rounded-md border border-slate-200 bg-white px-3 py-2 text-sm text-slate-700 outline-none focus:border-teal-500 disabled:bg-slate-100"
              />
            </div>
            {actionError ? (
              <p
                role="alert"
                className="rounded-md border border-amber-200 bg-amber-50 px-3 py-2 text-xs text-amber-800"
              >
                {actionError}
              </p>
            ) : null}
            <button
              type="submit"
              disabled={isCreating}
              className="inline-flex items-center gap-1.5 rounded-md bg-teal-700 px-4 py-2 text-sm font-medium text-white transition hover:bg-teal-800 disabled:cursor-not-allowed disabled:opacity-60"
            >
              {isCreating ? (
                <LoaderCircle
                  className="size-4 animate-spin"
                  aria-hidden="true"
                />
              ) : (
                <Check className="size-4" aria-hidden="true" />
              )}
              {isCreating ? "正在保存重答" : "保存这次重答"}
            </button>
          </form>
        </section>

        {notice ? (
          <p
            role="status"
            className="rounded-md border border-teal-200 bg-teal-50 px-4 py-3 text-sm text-teal-800"
          >
            {notice}
          </p>
        ) : null}

        <section className="rounded-lg border border-slate-200 bg-white p-5">
          <div className="flex flex-wrap items-start justify-between gap-3">
            <div>
              <h2 className="text-sm font-semibold text-slate-950">
                我的重答版本
              </h2>
              <p className="mt-1 text-xs leading-5 text-slate-500">
                首次对比以原回答为基准，之后以紧邻的上一次重答为基准。
              </p>
            </div>
            {workspace.retries.length > 0 ? (
              <span className="rounded-full bg-slate-100 px-2.5 py-1 text-xs text-slate-600">
                共 {workspace.retries.length} 次重答
              </span>
            ) : null}
          </div>

          {workspace.retries.length === 0 ? (
            <p className="mt-5 rounded-md border border-dashed border-slate-200 bg-slate-50 px-4 py-6 text-center text-sm leading-6 text-slate-500">
              还没有重答记录。先在上一节写一次新的回答，就能在这里查看版本并记录前后对比。
            </p>
          ) : (
            <>
              {workspace.retries.length > 1 ? (
                <div
                  className="mt-4 flex flex-wrap gap-2"
                  role="group"
                  aria-label="选择要查看的重答版本"
                >
                  {workspace.retries.map((retry) => (
                    <button
                      key={retry.id}
                      type="button"
                      onClick={() => setSelectedRetryId(retry.id)}
                      aria-pressed={retry.id === selectedRetry?.id}
                      className={`rounded-md border px-3 py-1.5 text-xs font-medium transition ${
                        retry.id === selectedRetry?.id
                          ? "border-teal-500 bg-teal-50 text-teal-800"
                          : "border-slate-200 bg-white text-slate-600 hover:bg-slate-50"
                      }`}
                    >
                      第 {retry.attempt_no} 次
                      {retry.comparison ? " · 已对比" : ""}
                    </button>
                  ))}
                </div>
              ) : null}

              {selectedRetry ? (
                <article className="mt-4 rounded-md border border-slate-200 bg-white p-4">
                  <div className="flex flex-wrap items-center gap-2 text-xs">
                    <span className="rounded-full bg-teal-50 px-2.5 py-1 font-medium text-teal-800">
                      第 {selectedRetry.attempt_no} 次重答
                    </span>
                    {selectedRetry.comparison ? (
                      <span className="rounded-full bg-emerald-50 px-2.5 py-1 text-emerald-700">
                        已记录对比
                      </span>
                    ) : (
                      <span className="rounded-full bg-slate-100 px-2.5 py-1 text-slate-600">
                        还没有记录对比
                      </span>
                    )}
                    <span className="text-slate-400">
                      {formatDate(selectedRetry.created_at)}
                    </span>
                  </div>
                  <p className="mt-4 whitespace-pre-wrap text-sm leading-7 text-slate-700">
                    {selectedRetry.answer_text}
                  </p>
                  {selectedRetry.summary ? (
                    <p className="mt-3 rounded-md bg-slate-50 px-3 py-2 text-xs leading-5 text-slate-600">
                      回忆摘要：{selectedRetry.summary}
                    </p>
                  ) : null}

                  <div className="mt-4 rounded-md border border-slate-200 bg-slate-50 p-3">
                    <p className="text-xs font-semibold text-slate-600">
                      对比基准：
                      {selectedRetry.attempt_no === 1
                        ? "原回答"
                        : `第 ${selectedRetry.attempt_no - 1} 次重答`}
                    </p>
                    <p className="mt-2 whitespace-pre-wrap text-xs leading-6 text-slate-500">
                      {baselineText ?? "基准没有可用的回答文本。"}
                    </p>
                  </div>

                  <ComparisonEditor
                    key={selectedRetry.id}
                    retry={selectedRetry}
                    onSave={(payload) =>
                      handleSaveComparison(selectedRetry, payload)
                    }
                  />
                </article>
              ) : null}
            </>
          )}
        </section>

        <div className="flex flex-wrap items-center justify-between gap-3 rounded-lg border border-slate-200 bg-white px-5 py-4 text-sm">
          <p className="text-xs leading-5 text-slate-500">
            已经完成一次自评？回到复习队列，把这道题标记为已掌握或先跳过。
          </p>
          <Link
            href="/review"
            className="inline-flex items-center gap-1 font-medium text-teal-700 hover:text-teal-800"
          >
            去复习队列更新掌握状态
            <ArrowRight className="size-3.5" aria-hidden="true" />
          </Link>
        </div>
      </div>
    </main>
  );
}
