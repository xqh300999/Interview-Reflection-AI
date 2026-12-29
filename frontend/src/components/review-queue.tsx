"use client";

import { useEffect, useId, useMemo, useState } from "react";
import Link from "next/link";
import {
  ArrowRight,
  Check,
  LoaderCircle,
  RotateCcw,
  Shuffle,
  SkipForward,
} from "lucide-react";

import {
  getReviewTasks,
  updateReviewTask,
  type QuestionType,
  type ReviewStatus,
  type ReviewTask,
} from "@/lib/api";

type StatusFilter = "all" | ReviewStatus;
type TypeFilter = "all" | QuestionType;

const STATUS_LABELS: Record<ReviewStatus, string> = {
  pending: "待复习",
  completed: "已掌握",
  skipped: "先跳过",
};

const STATUS_CLASSES: Record<ReviewStatus, string> = {
  pending: "bg-amber-50 text-amber-700",
  completed: "bg-teal-50 text-teal-700",
  skipped: "bg-slate-100 text-slate-600",
};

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

type ReviewTaskCardProps = {
  task: ReviewTask;
  highlighted?: boolean;
  isUpdating: boolean;
  onUpdate: (
    task: ReviewTask,
    result: ReviewStatus,
    selfRating: number | null,
  ) => void;
};

function ReviewTaskCard({
  task,
  highlighted = false,
  isUpdating,
  onUpdate,
}: ReviewTaskCardProps) {
  const ratingId = useId();
  const [rating, setRating] = useState("");
  const parsedRating = rating === "" ? null : Number(rating);
  const isCompleted = task.status === "completed";

  return (
    <article
      className={`rounded-lg border bg-white p-5 ${
        highlighted
          ? "border-teal-400 ring-2 ring-teal-100"
          : "border-slate-200"
      }`}
      aria-busy={isUpdating}
    >
      <div className="flex flex-wrap items-center gap-2 text-xs">
        <span
          className={`rounded-full px-2.5 py-1 font-medium ${STATUS_CLASSES[task.status]}`}
        >
          {STATUS_LABELS[task.status]}
        </span>
        <span className="rounded-full bg-slate-100 px-2.5 py-1 text-slate-600">
          {questionTypeLabel(task.question.question_type)}
        </span>
        <span className="rounded-full bg-slate-100 px-2.5 py-1 text-slate-600">
          严重度 {task.question.severity}/5
        </span>
        {task.question.depth > 0 ? (
          <span className="rounded-full bg-slate-100 px-2.5 py-1 text-slate-600">
            第 {task.question.depth} 层追问
          </span>
        ) : null}
      </div>

      <h3 className="mt-3 whitespace-pre-wrap text-base leading-7 font-semibold text-slate-950">
        {task.question.question_text}
      </h3>

      <div className="mt-3 flex flex-wrap items-center gap-x-3 gap-y-1 text-xs text-slate-500">
        <span>
          问题组 #{task.group.group_no} · {task.group.title}
        </span>
        <span aria-hidden="true">·</span>
        <Link
          href={`/sessions/${task.session.id}`}
          className="inline-flex items-center gap-1 font-medium text-teal-700 hover:text-teal-800"
        >
          {task.session.title}
          <ArrowRight className="size-3" aria-hidden="true" />
        </Link>
      </div>

      <div className="mt-4 flex flex-wrap gap-x-4 gap-y-1 text-xs text-slate-500">
        <span>到期：{formatDate(task.due_at)}</span>
        {task.last_reviewed_at ? (
          <span>上次复习：{formatDate(task.last_reviewed_at)}</span>
        ) : null}
        {task.last_self_rating ? (
          <span>上次自评：{task.last_self_rating}/5</span>
        ) : null}
      </div>

      <Link
        href={`/review/${task.question.id}`}
        className="mt-4 inline-flex items-center gap-1 text-xs font-medium text-teal-700 hover:text-teal-800"
      >
        重答并对比
        <ArrowRight className="size-3" aria-hidden="true" />
      </Link>

      <div className="mt-5 flex flex-wrap items-center gap-2">
        {!isCompleted ? (
          <>
            <label
              htmlFor={ratingId}
              className="inline-flex items-center gap-2 text-xs text-slate-500"
            >
              完成时自评
              <select
                id={ratingId}
                value={rating}
                onChange={(event) => setRating(event.target.value)}
                disabled={isUpdating}
                className="rounded-md border border-slate-200 bg-white px-2 py-1.5 text-xs text-slate-700 outline-none focus:border-teal-500"
              >
                <option value="">未填写（可选）</option>
                {[1, 2, 3, 4, 5].map((value) => (
                  <option key={value} value={value}>
                    {value}/5
                  </option>
                ))}
              </select>
            </label>
            <button
              type="button"
              onClick={() => onUpdate(task, "completed", parsedRating)}
              disabled={isUpdating}
              className="inline-flex items-center gap-1.5 rounded-md bg-teal-700 px-3 py-2 text-xs font-medium text-white transition hover:bg-teal-800 disabled:cursor-not-allowed disabled:opacity-60"
            >
              <Check className="size-3.5" aria-hidden="true" />
              标记已掌握
            </button>
          </>
        ) : null}

        {task.status === "pending" ? (
          <button
            type="button"
            onClick={() => onUpdate(task, "skipped", null)}
            disabled={isUpdating}
            className="inline-flex items-center gap-1.5 rounded-md border border-slate-200 px-3 py-2 text-xs font-medium text-slate-600 transition hover:bg-slate-50 disabled:cursor-not-allowed disabled:opacity-60"
          >
            <SkipForward className="size-3.5" aria-hidden="true" />
            先跳过
          </button>
        ) : null}

        {task.status !== "pending" ? (
          <button
            type="button"
            onClick={() => onUpdate(task, "pending", null)}
            disabled={isUpdating}
            className="inline-flex items-center gap-1.5 rounded-md border border-slate-200 px-3 py-2 text-xs font-medium text-slate-600 transition hover:bg-slate-50 disabled:cursor-not-allowed disabled:opacity-60"
          >
            <RotateCcw className="size-3.5" aria-hidden="true" />
            重新待复习
          </button>
        ) : null}
      </div>
    </article>
  );
}

type ReviewQueueProps = {
  onReviewed?: () => void;
};

export function ReviewQueue({ onReviewed }: ReviewQueueProps = {}) {
  const [tasks, setTasks] = useState<ReviewTask[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [loadError, setLoadError] = useState("");
  const [actionError, setActionError] = useState("");
  const [notice, setNotice] = useState("");
  const [reloadNonce, setReloadNonce] = useState(0);
  const [statusFilter, setStatusFilter] = useState<StatusFilter>("pending");
  const [typeFilter, setTypeFilter] = useState<TypeFilter>("all");
  const [focusTaskId, setFocusTaskId] = useState<string | null>(null);
  const [updatingQuestionId, setUpdatingQuestionId] = useState<string | null>(
    null,
  );

  useEffect(() => {
    let ignored = false;

    getReviewTasks()
      .then((loadedTasks) => {
        if (!ignored) {
          setTasks(loadedTasks);
        }
      })
      .catch((requestError: unknown) => {
        if (!ignored) {
          setLoadError(
            requestError instanceof Error
              ? requestError.message
              : "加载复习任务失败",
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
  }, [reloadNonce]);

  const pendingTasks = useMemo(
    () => tasks.filter((task) => task.status === "pending"),
    [tasks],
  );
  const focusTask =
    tasks.find((task) => task.id === focusTaskId && task.status === "pending") ??
    null;
  const filteredTasks = useMemo(
    () =>
      tasks.filter(
        (task) =>
          (statusFilter === "all" || task.status === statusFilter) &&
          (typeFilter === "all" || task.question.question_type === typeFilter),
      ),
    [statusFilter, tasks, typeFilter],
  );

  function pickRandomPending() {
    if (pendingTasks.length === 0) {
      setNotice("当前没有可抽取的待复习问题。");
      return;
    }
    const picked = pendingTasks[Math.floor(Math.random() * pendingTasks.length)];
    setFocusTaskId(picked.id);
    setNotice("");
  }

  async function handleUpdate(
    task: ReviewTask,
    result: ReviewStatus,
    selfRating: number | null,
  ) {
    setActionError("");
    setNotice("");
    setUpdatingQuestionId(task.question.id);

    try {
      const updated = await updateReviewTask(task.question.id, {
        result,
        self_rating: result === "completed" ? selfRating : null,
      });
      setTasks((current) =>
        current.map((item) => (item.id === updated.id ? updated : item)),
      );
      if (updated.status !== "pending" && focusTaskId === updated.id) {
        setFocusTaskId(null);
      }
      onReviewed?.();
      setNotice(
        `已将「${task.question.question_text.slice(0, 28)}${
          task.question.question_text.length > 28 ? "…" : ""
        }」更新为${STATUS_LABELS[result]}。`,
      );
    } catch (requestError: unknown) {
      setActionError(
        requestError instanceof Error
          ? requestError.message
          : "更新复习状态失败",
      );
    } finally {
      setUpdatingQuestionId(null);
    }
  }

  function resetFilters() {
    setStatusFilter("all");
    setTypeFilter("all");
  }

  function reloadTasks() {
    setIsLoading(true);
    setLoadError("");
    setReloadNonce((value) => value + 1);
  }

  if (isLoading && tasks.length === 0) {
    return (
      <div className="flex min-h-56 items-center justify-center gap-2 rounded-lg border border-slate-200 bg-white text-sm text-slate-500">
        <LoaderCircle className="size-4 animate-spin" aria-hidden="true" />
        正在加载复习任务
      </div>
    );
  }

  if (loadError && tasks.length === 0) {
    return (
      <div
        role="alert"
        className="rounded-lg border border-amber-200 bg-amber-50 p-6 text-center text-sm text-amber-800"
      >
        <p>{loadError}</p>
        <button
          type="button"
          onClick={reloadTasks}
          className="mt-4 rounded-md border border-amber-300 bg-white px-3 py-2 text-xs font-medium text-amber-800 hover:bg-amber-100"
        >
          重新加载
        </button>
      </div>
    );
  }

  return (
    <div className="space-y-5">
      <section
        aria-label="复习筛选"
        className="rounded-lg border border-slate-200 bg-white p-5"
      >
        <div className="flex flex-col gap-4 md:flex-row md:items-end md:justify-between">
          <div className="flex flex-wrap gap-4">
            <label className="flex flex-col gap-1.5 text-xs font-medium text-slate-500">
              状态
              <select
                value={statusFilter}
                onChange={(event) =>
                  setStatusFilter(event.target.value as StatusFilter)
                }
                className="min-w-28 rounded-md border border-slate-200 bg-white px-3 py-2 text-sm text-slate-700 outline-none focus:border-teal-500"
              >
                <option value="all">全部</option>
                <option value="pending">待复习</option>
                <option value="completed">已掌握</option>
                <option value="skipped">先跳过</option>
              </select>
            </label>
            <label className="flex flex-col gap-1.5 text-xs font-medium text-slate-500">
              问题类型
              <select
                value={typeFilter}
                onChange={(event) =>
                  setTypeFilter(event.target.value as TypeFilter)
                }
                className="min-w-28 rounded-md border border-slate-200 bg-white px-3 py-2 text-sm text-slate-700 outline-none focus:border-teal-500"
              >
                <option value="all">全部</option>
                <option value="main">主问题</option>
                <option value="follow_up">追问</option>
                <option value="clarification">澄清</option>
              </select>
            </label>
          </div>

          <button
            type="button"
            onClick={pickRandomPending}
            disabled={isLoading || pendingTasks.length === 0}
            className="inline-flex items-center justify-center gap-1.5 rounded-md bg-teal-700 px-3 py-2 text-sm font-medium text-white transition hover:bg-teal-800 disabled:cursor-not-allowed disabled:opacity-60"
          >
            <Shuffle className="size-4" aria-hidden="true" />
            随机抽一道待复习题
          </button>
        </div>
        <p className="mt-3 text-xs leading-5 text-slate-500">
          显示 {filteredTasks.length} / {tasks.length} 个任务。需要重答时，从任务卡打开「重答并对比」；
          对比来自你的自评，不是自动 AI 评分。
        </p>
      </section>

      {actionError ? (
        <p
          role="alert"
          className="rounded-md border border-amber-200 bg-amber-50 px-4 py-3 text-sm text-amber-800"
        >
          {actionError}
        </p>
      ) : null}
      {notice ? (
        <p
          role="status"
          className="rounded-md border border-teal-200 bg-teal-50 px-4 py-3 text-sm text-teal-800"
        >
          {notice}
        </p>
      ) : null}

      {focusTask ? (
        <section aria-label="抽到的复习题" className="space-y-3">
          <div className="flex items-center justify-between">
            <h2 className="text-sm font-semibold text-teal-700">本轮抽到</h2>
            <button
              type="button"
              onClick={() => setFocusTaskId(null)}
              className="text-xs text-slate-500 hover:text-slate-700"
            >
              收起
            </button>
          </div>
          <ReviewTaskCard
            task={focusTask}
            highlighted
            isUpdating={updatingQuestionId === focusTask.question.id}
            onUpdate={handleUpdate}
          />
        </section>
      ) : null}

      {filteredTasks.length === 0 ? (
        tasks.length === 0 ? (
          <section className="rounded-lg border border-slate-200 bg-white p-8 text-center">
            <h2 className="text-lg font-semibold text-slate-950">
              还没有复习任务
            </h2>
            <p className="mx-auto mt-2 max-w-md text-sm leading-6 text-slate-500">
              先导入一次问答记录。问题卡会自动进入复习队列，之后你可以在这里标记掌握状态。
            </p>
            <Link
              href="/sessions/new"
              className="mt-5 inline-flex rounded-md bg-teal-700 px-4 py-2 text-sm font-medium text-white transition hover:bg-teal-800"
            >
              新建复盘
            </Link>
          </section>
        ) : (
          <section className="rounded-lg border border-slate-200 bg-white p-8 text-center">
            <h2 className="text-lg font-semibold text-slate-950">
              没有符合筛选条件的任务
            </h2>
            <p className="mt-2 text-sm text-slate-500">
              可以放宽状态或问题类型筛选，再查看其他任务。
            </p>
            <button
              type="button"
              onClick={resetFilters}
              className="mt-5 rounded-md border border-slate-200 px-4 py-2 text-sm font-medium text-slate-700 transition hover:bg-slate-50"
            >
              清除筛选
            </button>
          </section>
        )
      ) : (
        <div className="space-y-3">
          {filteredTasks.map((task) => (
            <ReviewTaskCard
              key={task.id}
              task={task}
              isUpdating={updatingQuestionId === task.question.id}
              onUpdate={handleUpdate}
            />
          ))}
        </div>
      )}
    </div>
  );
}
