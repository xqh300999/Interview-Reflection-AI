"use client";

import { useState, type ChangeEvent, type FormEvent } from "react";
import {
  AlertCircle,
  AlertTriangle,
  BookOpenCheck,
  CheckCircle2,
  LoaderCircle,
  Pencil,
  RotateCcw,
  Save,
  Trash2,
  X,
} from "lucide-react";

import {
  deleteQuestion,
  deleteQuestionGroup,
  restoreQuestion,
  updateQuestionGroup,
  type QuestionCardUpdate,
  type QuestionGroupResponse,
  type QuestionGroupUpdateRequest,
  type QuestionType,
} from "@/lib/api";
import ReflectionPanel from "@/components/reflection-panel";

const intentNames: Record<string, string> = {
  decision_basis: "决策依据",
  evidence: "证据核验",
  ownership: "个人贡献",
  operations: "运维责任",
  failure_boundary: "容灾边界",
  theory: "架构理论",
  general: "综合追问",
};

const questionTypeNames: Record<QuestionType, string> = {
  main: "主问题",
  follow_up: "追问",
  clarification: "澄清",
};

const inputClass =
  "mt-2 w-full rounded-md border border-slate-300 bg-white px-3 py-2 text-sm text-slate-900 shadow-sm outline-none transition focus:border-teal-500 focus:ring-2 focus:ring-teal-100 disabled:bg-slate-100";

type DraftQuestion = {
  id: string;
  questionText: string;
  answerText: string;
  questionType: QuestionType;
  intentCodes: string[];
  severity: number;
};

type GroupDraft = {
  title: string;
  questions: DraftQuestion[];
};

function toDraft(group: QuestionGroupResponse): GroupDraft {
  return {
    title: group.title,
    questions: group.questions
      .filter((question) => !question.deleted_at)
      .map((question) => ({
        id: question.id,
        questionText: question.question_text,
        answerText: question.answer?.answer_text ?? "",
        questionType: question.question_type,
        intentCodes: [...question.intent_codes],
        severity: question.severity,
      })),
  };
}

function sameIntentCodes(left: string[], right: string[]): boolean {
  if (left.length !== right.length) {
    return false;
  }
  const rightCodes = new Set(right);
  return left.every((code) => rightCodes.has(code));
}

function buildQuestionGroupUpdate(
  group: QuestionGroupResponse,
  draft: GroupDraft,
): QuestionGroupUpdateRequest | null {
  const payload: QuestionGroupUpdateRequest = {};
  const title = draft.title.trim();

  if (title !== group.title) {
    payload.title = title;
  }

  const questionUpdates: QuestionCardUpdate[] = [];
  for (const draftQuestion of draft.questions) {
    const original = group.questions.find(
      (question) => question.id === draftQuestion.id && !question.deleted_at,
    );
    if (!original) {
      continue;
    }

    const update: QuestionCardUpdate = { id: original.id };
    const questionText = draftQuestion.questionText.trim();
    const answerText = draftQuestion.answerText.trim();

    if (questionText !== original.question_text) {
      update.question_text = questionText;
    }
    if (draftQuestion.questionType !== original.question_type) {
      update.question_type = draftQuestion.questionType;
    }
    if (answerText !== (original.answer?.answer_text ?? "")) {
      update.answer_text = answerText;
    }
    if (!sameIntentCodes(draftQuestion.intentCodes, original.intent_codes)) {
      update.intent_codes = draftQuestion.intentCodes;
    }
    if (draftQuestion.severity !== original.severity) {
      update.severity = draftQuestion.severity;
    }
    if (
      update.question_text !== undefined ||
      update.answer_text !== undefined ||
      update.question_type !== undefined ||
      update.intent_codes !== undefined ||
      update.severity !== undefined
    ) {
      questionUpdates.push(update);
    }
  }

  if (questionUpdates.length > 0) {
    payload.questions = questionUpdates;
  }
  return Object.keys(payload).length > 0 ? payload : null;
}

export function QuestionGroupCard({
  group,
  onSaved,
  onDeleted,
}: {
  group: QuestionGroupResponse;
  onSaved: (group: QuestionGroupResponse) => void;
  onDeleted: (group: QuestionGroupResponse) => void;
}) {
  const [editing, setEditing] = useState(false);
  const [draft, setDraft] = useState<GroupDraft>(() => toDraft(group));
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");
  const [saved, setSaved] = useState(false);
  const [confirmingDelete, setConfirmingDelete] = useState(false);
  const [deleting, setDeleting] = useState(false);
  const [deleteError, setDeleteError] = useState("");
  const [confirmingQuestionId, setConfirmingQuestionId] = useState<string | null>(null);
  const [deletingQuestionId, setDeletingQuestionId] = useState<string | null>(null);
  const [restoringQuestionId, setRestoringQuestionId] = useState<string | null>(null);
  const [questionError, setQuestionError] = useState<{
    questionId: string;
    message: string;
  } | null>(null);

  const activeQuestions = group.questions.filter((question) => !question.deleted_at);
  const deletedQuestions = group.questions.filter((question) => question.deleted_at);
  const mainQuestion = activeQuestions[0];
  const questionBusy = deletingQuestionId !== null || restoringQuestionId !== null;
  const headingId = `question-group-${group.id}-heading`;

  function hasActiveChildren(questionId: string): boolean {
    return activeQuestions.some(
      (question) => question.parent_question_id === questionId,
    );
  }

  function beginEditing() {
    setDraft(toDraft(group));
    setError("");
    setSaved(false);
    setConfirmingDelete(false);
    setDeleteError("");
    setConfirmingQuestionId(null);
    setQuestionError(null);
    setEditing(true);
  }

  function cancelEditing() {
    setError("");
    setEditing(false);
  }

  function updateDraftQuestion(
    questionId: string,
    field: "questionText" | "answerText",
    value: string,
  ) {
    setDraft((current) => ({
      ...current,
      questions: current.questions.map((question) =>
        question.id === questionId ? { ...question, [field]: value } : question,
      ),
    }));
    setError("");
    setSaved(false);
  }

  function updateDraftQuestionType(questionId: string, questionType: QuestionType) {
    setDraft((current) => ({
      ...current,
      questions: current.questions.map((question) =>
        question.id === questionId ? { ...question, questionType } : question,
      ),
    }));
    setError("");
    setSaved(false);
  }

  function toggleDraftIntent(questionId: string, code: string) {
    setDraft((current) => ({
      ...current,
      questions: current.questions.map((question) =>
        question.id === questionId
          ? {
              ...question,
              intentCodes: question.intentCodes.includes(code)
                ? question.intentCodes.filter((item) => item !== code)
                : [...question.intentCodes, code],
            }
          : question,
      ),
    }));
    setError("");
    setSaved(false);
  }

  function updateDraftSeverity(questionId: string, severity: number) {
    setDraft((current) => ({
      ...current,
      questions: current.questions.map((question) =>
        question.id === questionId ? { ...question, severity } : question,
      ),
    }));
    setError("");
    setSaved(false);
  }

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");
    setSaved(false);

    if (!draft.title.trim()) {
      setError("问题组标题不能为空。");
      return;
    }
    if (draft.questions.some((question) => !question.questionText.trim())) {
      setError("问题文本不能为空，请检查所有主问题和追问。");
      return;
    }
    if (draft.questions.some((question) => question.intentCodes.length === 0)) {
      setError("每道题至少保留一个考察方向。");
      return;
    }
    if (
      draft.questions.some(
        (question) =>
          !Number.isInteger(question.severity) ||
          question.severity < 1 ||
          question.severity > 5,
      )
    ) {
      setError("严重度必须是 1–5 的整数。");
      return;
    }

    const payload = buildQuestionGroupUpdate(group, draft);
    if (!payload) {
      setError("没有需要保存的修改。");
      return;
    }

    setSaving(true);
    try {
      const updated = await updateQuestionGroup(group.id, payload);
      onSaved(updated);
      setEditing(false);
      setSaved(true);
    } catch (requestError: unknown) {
      setError(
        requestError instanceof Error
          ? requestError.message
          : "保存问题卡失败，请检查后端服务后重试。",
      );
    } finally {
      setSaving(false);
    }
  }

  async function handleDelete() {
    setDeleting(true);
    setDeleteError("");
    try {
      const updated = await deleteQuestionGroup(group.id);
      onDeleted(updated);
    } catch (requestError: unknown) {
      setDeleteError(
        requestError instanceof Error
          ? requestError.message
          : "删除问题组失败，请检查后端服务后重试。",
      );
    } finally {
      setDeleting(false);
    }
  }

  async function handleQuestionDelete(questionId: string) {
    setDeletingQuestionId(questionId);
    setQuestionError(null);
    try {
      const updated = await deleteQuestion(group.id, questionId);
      onSaved(updated);
      setConfirmingQuestionId(null);
    } catch (requestError: unknown) {
      setQuestionError({
        questionId,
        message:
          requestError instanceof Error
            ? requestError.message
            : "删除问题失败，请检查后端服务后重试。",
      });
    } finally {
      setDeletingQuestionId(null);
    }
  }

  async function handleQuestionRestore(questionId: string) {
    setRestoringQuestionId(questionId);
    setQuestionError(null);
    setSaved(false);
    try {
      const updated = await restoreQuestion(group.id, questionId);
      onSaved(updated);
    } catch (requestError: unknown) {
      setQuestionError({
        questionId,
        message:
          requestError instanceof Error
            ? requestError.message
            : "恢复问题失败，请检查后端服务后重试。",
      });
    } finally {
      setRestoringQuestionId(null);
    }
  }

  return (
    <article
      className="rounded-lg border border-slate-200 bg-white"
      aria-labelledby={headingId}
    >
      <div className="flex flex-wrap items-start justify-between gap-4 border-b border-slate-100 px-5 py-4">
        <div className="min-w-0 flex-1">
          <div className="flex flex-wrap items-center gap-2">
            <span className="text-xs font-medium text-slate-400">
              Q{group.group_no.toString().padStart(2, "0")}
            </span>
            {group.is_user_edited && (
              <span className="rounded-md bg-amber-50 px-2 py-1 text-xs font-medium text-amber-700">
                标题已人工修改
              </span>
            )}
          </div>
          <p className="mt-1 text-xs leading-5 text-slate-500">{group.title}</p>
          <h2
            id={headingId}
            className="mt-2 text-base font-semibold leading-6 text-slate-900"
          >
            {mainQuestion?.question_text ?? group.title}
          </h2>
        </div>
        <div className="flex shrink-0 flex-wrap items-center gap-2">
          <span className="rounded-md bg-slate-100 px-2 py-1 text-xs font-medium text-slate-600">
            优先级 {group.severity}
          </span>
          {!editing && !confirmingDelete && (
            <button
              type="button"
              onClick={beginEditing}
              className="inline-flex items-center gap-1.5 rounded-md border border-slate-300 bg-white px-3 py-2 text-xs font-medium text-slate-600 transition hover:bg-slate-50 hover:text-slate-900"
            >
              <Pencil className="size-3.5" aria-hidden="true" />
              编辑问题卡
            </button>
          )}
          {!editing && !confirmingDelete && (
            <button
              type="button"
              onClick={() => {
                setConfirmingDelete(true);
                setDeleteError("");
                setSaved(false);
                setConfirmingQuestionId(null);
                setQuestionError(null);
              }}
              className="inline-flex items-center gap-1.5 rounded-md border border-red-200 bg-white px-3 py-2 text-xs font-medium text-red-700 transition hover:bg-red-50"
            >
              <Trash2 className="size-3.5" aria-hidden="true" />
              删除问题组
            </button>
          )}
        </div>
      </div>

      {saved && !editing && (
        <p
          role="status"
          className="flex items-center gap-2 border-b border-emerald-100 bg-emerald-50 px-5 py-3 text-sm text-emerald-700"
        >
          <CheckCircle2 className="size-4 shrink-0" aria-hidden="true" />
          问题卡已保存，修改标记已更新。
        </p>
      )}

      {confirmingDelete && !editing && (
        <div
          role="group"
          aria-label="确认删除问题组"
          className="space-y-3 border-b border-red-100 bg-red-50 px-5 py-4"
        >
          <div className="flex items-start gap-2 text-sm leading-6 text-red-800">
            <AlertTriangle className="mt-0.5 size-4 shrink-0" aria-hidden="true" />
            <div>
              <p className="font-medium">确认删除这组问题卡？</p>
              <p className="mt-1 text-red-700">
                删除后本组会从当前问题卡列表中隐藏，可在本场“已删除问题组”恢复。
                问题、回答与原始转写仍会保留。
              </p>
            </div>
          </div>
          {deleteError && (
            <p
              role="alert"
              className="flex items-start gap-2 rounded-md bg-white px-3 py-2 text-sm text-red-700"
            >
              <AlertCircle className="mt-0.5 size-4 shrink-0" aria-hidden="true" />
              {deleteError}
            </p>
          )}
          <div className="flex flex-wrap items-center gap-3">
            <button
              type="button"
              onClick={handleDelete}
              disabled={deleting}
              className="inline-flex items-center gap-1.5 rounded-md bg-red-700 px-3 py-2 text-sm font-medium text-white transition hover:bg-red-800 disabled:cursor-not-allowed disabled:opacity-60"
            >
              {deleting ? (
                <LoaderCircle className="size-4 animate-spin" aria-hidden="true" />
              ) : (
                <Trash2 className="size-4" aria-hidden="true" />
              )}
              {deleting ? "正在删除…" : "确认删除"}
            </button>
            <button
              type="button"
              onClick={() => {
                setConfirmingDelete(false);
                setDeleteError("");
              }}
              disabled={deleting}
              className="inline-flex items-center gap-1.5 rounded-md border border-slate-300 bg-white px-3 py-2 text-sm font-medium text-slate-600 transition hover:bg-slate-50 disabled:cursor-not-allowed disabled:opacity-60"
            >
              <X className="size-4" aria-hidden="true" />
              取消
            </button>
            <p className="text-xs leading-5 text-red-700">不会删除原始转写。</p>
          </div>
        </div>
      )}

      {editing ? (
        <form onSubmit={handleSubmit} className="space-y-4 px-5 py-4" noValidate>
          <p className="text-sm leading-6 text-slate-600">
            可修改本组的问题组标题、问题类型、问题文本、回答文本、考察方向和严重度。回答可留空或补录，原始转写不会被改写。
          </p>

          <div>
            <label
              htmlFor={`group-title-${group.id}`}
              className="block text-sm font-medium text-slate-700"
            >
              问题组标题
            </label>
            <input
              id={`group-title-${group.id}`}
              type="text"
              value={draft.title}
              onChange={(event: ChangeEvent<HTMLInputElement>) => {
                setDraft((current) => ({ ...current, title: event.target.value }));
                setError("");
                setSaved(false);
              }}
              maxLength={300}
              disabled={saving}
              className={inputClass}
            />
          </div>

          {draft.questions.map((question, questionIndex) => {
            const label = questionIndex === 0 ? "主问题" : `追问 ${questionIndex}`;
            return (
              <fieldset
                key={question.id}
                className="rounded-lg border border-slate-200 p-4"
              >
                <legend className="px-1 text-xs font-semibold text-slate-500">
                  {label}
                </legend>
                <label
                  htmlFor={`question-text-${question.id}`}
                  className="block text-sm font-medium text-slate-700"
                >
                  问题文本
                </label>
                <textarea
                  id={`question-text-${question.id}`}
                  value={question.questionText}
                  onChange={(event) =>
                    updateDraftQuestion(question.id, "questionText", event.target.value)
                  }
                  rows={2}
                  maxLength={50000}
                  disabled={saving}
                  className={inputClass}
                />

                <label
                  htmlFor={`question-type-${question.id}`}
                  className="mt-3 block text-sm font-medium text-slate-700"
                >
                  问题类型
                </label>
                <select
                  id={`question-type-${question.id}`}
                  value={question.questionType}
                  onChange={(event) =>
                    updateDraftQuestionType(
                      question.id,
                      event.target.value as QuestionType,
                    )
                  }
                  disabled={saving}
                  className={inputClass}
                >
                  {Object.entries(questionTypeNames).map(([value, label]) => (
                    <option key={value} value={value}>
                      {label}
                    </option>
                  ))}
                </select>
                <p className="mt-1 text-xs leading-5 text-slate-500">
                  只修正分类，不移动问题层级；主问题/追问的结构顺序保持不变。
                </p>

                <label
                  htmlFor={`answer-text-${question.id}`}
                  className="mt-3 block text-sm font-medium text-slate-700"
                >
                  回答文本
                </label>
                <textarea
                  id={`answer-text-${question.id}`}
                  value={question.answerText}
                  onChange={(event) =>
                    updateDraftQuestion(question.id, "answerText", event.target.value)
                  }
                  rows={3}
                  maxLength={50000}
                  disabled={saving}
                  placeholder="没有识别到回答时，可在这里补录。留空表示未填写回答。"
                  className={inputClass}
                />

                <p
                  id={`question-intents-${question.id}`}
                  className="mt-3 block text-sm font-medium text-slate-700"
                >
                  考察方向
                </p>
                <div
                  role="group"
                  aria-labelledby={`question-intents-${question.id}`}
                  className="mt-2 flex flex-wrap gap-2"
                >
                  {Object.entries(intentNames).map(([code, label]) => {
                    const checked = question.intentCodes.includes(code);
                    return (
                      <label
                        key={code}
                        className={`inline-flex cursor-pointer items-center gap-2 rounded-md border px-3 py-1.5 text-sm transition ${
                          checked
                            ? "border-teal-200 bg-teal-50 text-teal-700"
                            : "border-slate-200 bg-white text-slate-600"
                        } ${saving ? "cursor-not-allowed opacity-60" : ""}`}
                      >
                        <input
                          type="checkbox"
                          checked={checked}
                          onChange={() => toggleDraftIntent(question.id, code)}
                          disabled={saving}
                          className="size-4 accent-teal-700"
                        />
                        {label}
                      </label>
                    );
                  })}
                </div>
                <p className="mt-1 text-xs leading-5 text-slate-500">
                  可多选，至少保留一个；只修正分类，不修改原始转写。
                </p>

                <label
                  htmlFor={`question-severity-${question.id}`}
                  className="mt-3 block text-sm font-medium text-slate-700"
                >
                  严重度
                </label>
                <select
                  id={`question-severity-${question.id}`}
                  value={question.severity}
                  onChange={(event) =>
                    updateDraftSeverity(question.id, Number(event.target.value))
                  }
                  disabled={saving}
                  className={inputClass}
                >
                  {[1, 2, 3, 4, 5].map((severity) => (
                    <option key={severity} value={severity}>
                      {severity} / 5
                    </option>
                  ))}
                </select>
              </fieldset>
            );
          })}

          {error && (
            <p
              role="alert"
              className="flex items-start gap-2 rounded-md bg-red-50 px-3 py-2 text-sm text-red-700"
            >
              <AlertCircle className="mt-0.5 size-4 shrink-0" aria-hidden="true" />
              {error}
            </p>
          )}

          <div className="flex flex-wrap items-center gap-3">
            <button
              type="submit"
              disabled={saving}
              className="inline-flex items-center gap-1.5 rounded-md bg-teal-700 px-3 py-2 text-sm font-medium text-white transition hover:bg-teal-800 disabled:cursor-not-allowed disabled:opacity-60"
            >
              {saving ? (
                <LoaderCircle className="size-4 animate-spin" aria-hidden="true" />
              ) : (
                <Save className="size-4" aria-hidden="true" />
              )}
              {saving ? "正在保存…" : "保存修改"}
            </button>
            <button
              type="button"
              onClick={cancelEditing}
              disabled={saving}
              className="inline-flex items-center gap-1.5 rounded-md border border-slate-300 bg-white px-3 py-2 text-sm font-medium text-slate-600 transition hover:bg-slate-50 disabled:cursor-not-allowed disabled:opacity-60"
            >
              <X className="size-4" aria-hidden="true" />
              取消
            </button>
            <p className="text-xs leading-5 text-slate-500">
              只更新本组内容，其他问题卡和原始记录保持不变。
            </p>
          </div>
        </form>
      ) : (
        <div>
          {activeQuestions.length > 0 ? (
            <div className="divide-y divide-slate-100">
              {activeQuestions.map((question) => {
                const questionLabel =
                  question.depth === 0 ? "主问题" : `追问 ${question.depth}`;
                const isMainQuestion = question.depth === 0;
                const hasChildren = hasActiveChildren(question.id);
                const isConfirmingQuestion = confirmingQuestionId === question.id;
                const questionDeleting = deletingQuestionId === question.id;

                return (
                  <div key={question.id} className="px-5 py-4">
                    <div className="flex flex-wrap items-start justify-between gap-3">
                      <div className="min-w-0 flex-1">
                        <div className="flex flex-wrap items-center gap-2">
                          <span className="text-xs font-medium text-slate-400">
                            {questionLabel}
                          </span>
                          <span className="rounded-md bg-slate-100 px-2 py-1 text-xs font-medium text-slate-600">
                            类型：{questionTypeNames[question.question_type] ?? question.question_type}
                          </span>
                          {question.is_user_edited && (
                            <span className="rounded-md bg-amber-50 px-2 py-1 text-xs font-medium text-amber-700">
                              已人工修改
                            </span>
                          )}
                          {question.intent_codes.map((code) => (
                            <span
                              key={code}
                              className="rounded-md bg-teal-50 px-2 py-1 text-xs font-medium text-teal-700"
                            >
                              {intentNames[code] ?? code}
                            </span>
                          ))}
                          <span className="rounded-md bg-slate-100 px-2 py-1 text-xs font-medium text-slate-600">
                            严重度 {question.severity}/5
                          </span>
                        </div>
                        {!isMainQuestion && (
                          <p className="mt-3 text-sm font-medium leading-6 text-slate-800">
                            {question.question_text}
                          </p>
                        )}
                      </div>
                      {hasChildren ? (
                        <span className="shrink-0 text-xs leading-5 text-slate-400">
                          需先删除追问
                        </span>
                      ) : (
                        !isConfirmingQuestion && (
                          <button
                            type="button"
                            onClick={() => {
                              setConfirmingQuestionId(question.id);
                              setQuestionError(null);
                              setSaved(false);
                            }}
                            disabled={questionBusy}
                            className="inline-flex shrink-0 items-center gap-1.5 rounded-md border border-red-200 bg-white px-2.5 py-1.5 text-xs font-medium text-red-700 transition hover:bg-red-50 disabled:cursor-not-allowed disabled:opacity-60"
                            aria-label={`删除${questionLabel}`}
                          >
                            <Trash2 className="size-3.5" aria-hidden="true" />
                            删除本题
                          </button>
                        )
                      )}
                    </div>

                    {isConfirmingQuestion && (
                      <div
                        role="group"
                        aria-label="确认删除问题"
                        className="mt-3 space-y-3 rounded-md border border-red-100 bg-red-50 px-4 py-3"
                      >
                        <div className="flex items-start gap-2 text-sm leading-6 text-red-800">
                          <AlertTriangle
                            className="mt-0.5 size-4 shrink-0"
                            aria-hidden="true"
                          />
                          <div>
                            <p className="font-medium">确认删除这道{questionLabel}？</p>
                            <p className="mt-1 text-red-700">
                              删除后本题只会从当前问题卡隐藏，可在本卡下方“已删除问题”中恢复；
                              回答与原始转写仍会保留。
                            </p>
                          </div>
                        </div>
                        {questionError?.questionId === question.id && (
                          <p
                            role="alert"
                            className="flex items-start gap-2 rounded-md bg-white px-3 py-2 text-sm text-red-700"
                          >
                            <AlertCircle
                              className="mt-0.5 size-4 shrink-0"
                              aria-hidden="true"
                            />
                            {questionError.message}
                          </p>
                        )}
                        <div className="flex flex-wrap items-center gap-3">
                          <button
                            type="button"
                            onClick={() => handleQuestionDelete(question.id)}
                            disabled={questionDeleting}
                            className="inline-flex items-center gap-1.5 rounded-md bg-red-700 px-3 py-2 text-sm font-medium text-white transition hover:bg-red-800 disabled:cursor-not-allowed disabled:opacity-60"
                          >
                            {questionDeleting ? (
                              <LoaderCircle
                                className="size-4 animate-spin"
                                aria-hidden="true"
                              />
                            ) : (
                              <Trash2 className="size-4" aria-hidden="true" />
                            )}
                            {questionDeleting ? "正在删除…" : "确认删除"}
                          </button>
                          <button
                            type="button"
                            onClick={() => {
                              setConfirmingQuestionId(null);
                              setQuestionError(null);
                            }}
                            disabled={questionDeleting}
                            className="inline-flex items-center gap-1.5 rounded-md border border-slate-300 bg-white px-3 py-2 text-sm font-medium text-slate-600 transition hover:bg-slate-50 disabled:cursor-not-allowed disabled:opacity-60"
                          >
                            <X className="size-4" aria-hidden="true" />
                            取消
                          </button>
                        </div>
                      </div>
                    )}

                    <p className="mt-3 flex items-center gap-2 text-xs text-slate-500">
                      <BookOpenCheck className="size-3.5" aria-hidden="true" />
                      {question.answer?.is_user_edited ? "回答（已人工修改）" : "原始回答"}
                    </p>
                    <p className="mt-2 whitespace-pre-wrap text-sm leading-6 text-slate-700">
                      {question.answer?.answer_text ??
                        (question.answer ? "未填写回答" : "没有识别到对应回答")}
                    </p>
                    <ReflectionPanel questionId={question.id} />
                  </div>
                );
              })}
            </div>
          ) : (
            <p className="px-5 py-6 text-sm leading-6 text-slate-500">
              本组暂无活动问题。可编辑问题组标题，或从下方恢复已删除的问题；原始回答仍会保留。
            </p>
          )}

          {deletedQuestions.length > 0 && (
            <section
              aria-label="已删除问题"
              className="border-t border-slate-200 bg-slate-50/70 px-5 py-4"
            >
              <h3 className="text-sm font-semibold text-slate-800">
                已删除问题（{deletedQuestions.length}）
              </h3>
              <p className="mt-1 text-xs leading-5 text-slate-500">
                这些题只会从当前问题卡隐藏。恢复后会回到原位，回答与原始转写不会丢失。
              </p>
              <ul className="mt-3 space-y-3">
                {deletedQuestions.map((question) => {
                  const questionLabel =
                    question.depth === 0 ? "主问题" : `追问 ${question.depth}`;
                  const parentDeleted =
                    question.parent_question_id !== null &&
                    deletedQuestions.some(
                      (item) => item.id === question.parent_question_id,
                    );
                  const restoring = restoringQuestionId === question.id;

                  return (
                    <li
                      key={question.id}
                      className="rounded-md border border-slate-200 bg-white px-4 py-3"
                    >
                      <div className="flex flex-wrap items-start justify-between gap-3">
                        <div className="min-w-0 flex-1">
                          <p className="text-xs font-medium text-slate-400">
                            {questionLabel}
                          </p>
                          <p className="mt-1 whitespace-pre-wrap text-sm leading-6 text-slate-700">
                            {question.question_text}
                          </p>
                          {parentDeleted && (
                            <p className="mt-1 text-xs leading-5 text-amber-700">
                              请先恢复上一级问题。
                            </p>
                          )}
                        </div>
                        <button
                          type="button"
                          onClick={() => handleQuestionRestore(question.id)}
                          disabled={
                            restoring ||
                            parentDeleted ||
                            (restoringQuestionId !== null && !restoring)
                          }
                          className="inline-flex shrink-0 items-center gap-1.5 rounded-md border border-teal-200 bg-white px-2.5 py-1.5 text-xs font-medium text-teal-700 transition hover:bg-teal-50 disabled:cursor-not-allowed disabled:opacity-60"
                          aria-label={`恢复${questionLabel}`}
                          title={parentDeleted ? "请先恢复上一级问题" : undefined}
                        >
                          {restoring ? (
                            <LoaderCircle
                              className="size-3.5 animate-spin"
                              aria-hidden="true"
                            />
                          ) : (
                            <RotateCcw className="size-3.5" aria-hidden="true" />
                          )}
                          {restoring ? "正在恢复…" : "恢复问题"}
                        </button>
                      </div>
                      {questionError?.questionId === question.id && (
                        <p
                          role="alert"
                          className="mt-2 flex items-start gap-2 rounded-md bg-red-50 px-3 py-2 text-xs text-red-700"
                        >
                          <AlertCircle
                            className="mt-0.5 size-3.5 shrink-0"
                            aria-hidden="true"
                          />
                          {questionError.message}
                        </p>
                      )}
                    </li>
                  );
                })}
              </ul>
            </section>
          )}
        </div>
      )}
    </article>
  );
}
