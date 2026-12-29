export const apiBaseUrl =
  process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000/api/v1";

export class ApiRequestError extends Error {
  readonly status: number;

  constructor(message: string, status: number) {
    super(message);
    this.name = "ApiRequestError";
    this.status = status;
  }
}

export type QuestionType = "main" | "follow_up" | "clarification";

export type HealthResponse = {
  status: string;
  service: string;
  version: string;
  environment: string;
  timestamp: string;
};

export type TranscriptTurnPreview = {
  sequence_no: number;
  speaker_label: string;
  speaker_role: string;
  text: string;
};

export type TranscriptPreviewResponse = {
  total_turns: number;
  question_turns: number;
  speaker_labels: string[];
  preview: TranscriptTurnPreview[];
};

export type AnswerResponse = {
  id: string;
  source_turn_no: number | null;
  answer_text: string | null;
  summary: string | null;
  is_user_edited: boolean;
  updated_at: string;
};

export type QuestionResponse = {
  id: string;
  parent_question_id: string | null;
  source_turn_no: number;
  depth: number;
  question_text: string;
  asker_role: string;
  question_type: QuestionType;
  intent_codes: string[];
  severity: number;
  is_user_edited: boolean;
  updated_at: string;
  deleted_at: string | null;
  answer: AnswerResponse | null;
};

export type QuestionGroupResponse = {
  id: string;
  group_no: number;
  title: string;
  severity: number;
  status: string;
  is_user_edited: boolean;
  updated_at: string;
  deleted_at: string | null;
  questions: QuestionResponse[];
};

export type QuestionCardUpdate = {
  id: string;
  question_text?: string;
  answer_text?: string;
  question_type?: QuestionType;
  intent_codes?: string[];
  severity?: number;
};

export type QuestionGroupUpdateRequest = {
  title?: string;
  questions?: QuestionCardUpdate[];
};

export type DiagnosisQuestionFinding = {
  question_id: string;
  group_title: string;
  question_text: string;
  gap_kind: string;
  gap: string;
  next_step: string;
};

export type SessionDiagnosisResponse = {
  id: string;
  summary: string;
  strengths: string[];
  priority_gaps: string[];
  next_actions: string[];
  question_findings: DiagnosisQuestionFinding[];
  provider: string;
  model_name: string;
  input_tokens: number;
  output_tokens: number;
  estimated_cost: string;
  latency_ms: number;
  analyzed_at: string;
  review_tasks_created: number;
};

export type AudioSegmentResponse = {
  start_ms: number;
  end_ms: number;
  text: string;
};

export type TranscriptQuestionDraft = {
  source_turn_no: number;
  question_text: string;
  asker_role: "reviewer" | "professor" | "expert";
  depth: number;
  question_type: "main" | "follow_up";
  intent_codes: string[];
  severity: number;
  answer_text: string | null;
  answer_turn_no: number | null;
};

export type TranscriptQuestionGroupDraft = {
  source_group_no: number | null;
  title: string;
  severity: number;
  questions: TranscriptQuestionDraft[];
};

export type SessionAudioResponse = {
  id: string;
  original_filename: string;
  media_type: string;
  byte_size: number;
  duration_ms: number;
  status: "queued" | "transcribing" | "completed" | "failed";
  progress_percent: number;
  processed_ms: number;
  transcript: string;
  segments: AudioSegmentResponse[];
  provider: string | null;
  model_name: string | null;
  error_message: string | null;
  has_file: boolean;
  created_at: string;
  started_at: string | null;
  completed_at: string | null;
  review_is_reasonable: boolean | null;
  review_issues: string[];
  review_cleaned_transcript: string | null;
  review_question_groups: TranscriptQuestionGroupDraft[];
  review_provider: string | null;
  review_model_name: string | null;
  reviewed_at: string | null;
  review_applied_at: string | null;
};

export type SessionResponse = {
  id: string;
  title: string;
  session_type: string;
  status: string;
  created_at: string;
  deleted_at: string | null;
  question_groups: QuestionGroupResponse[];
  diagnosis: SessionDiagnosisResponse | null;
  audio: SessionAudioResponse | null;
};

export type SessionListItem = Omit<SessionResponse, "question_groups">;

export type SessionPurgeResponse = {
  session_id: string;
  purged: boolean;
};

export type ModelUsageRecord = {
  id: string;
  session_id: string | null;
  task_type: string;
  provider: string;
  model_name: string;
  input_tokens: number;
  output_tokens: number;
  estimated_cost: string;
  latency_ms: number;
  status: string;
  error_message: string | null;
  created_at: string;
};

export type SessionUsageResponse = {
  session_id: string;
  call_count: number;
  success_count: number;
  failed_count: number;
  input_tokens: number;
  output_tokens: number;
  estimated_cost: string;
  total_latency_ms: number;
  budget_limit: string | null;
  budget_exceeded: boolean | null;
  model_call_limit: number;
  model_cost_limit: string;
  total_demo_budget: string;
  total_demo_estimated_cost: string;
  next_model_call_allowed: boolean;
  next_model_call_block_reason: string | null;
  calls: ModelUsageRecord[];
};

export type ModelUsageFailureListResponse = {
  total: number;
  failures: ModelUsageRecord[];
};

export type ModelUsageTaskSummary = {
  task_type: string;
  call_count: number;
  success_count: number;
  failed_count: number;
  input_tokens: number;
  output_tokens: number;
  estimated_cost: string;
  total_latency_ms: number;
};

export type ModelUsageSummaryResponse = {
  call_count: number;
  success_count: number;
  failed_count: number;
  session_count: number;
  input_tokens: number;
  output_tokens: number;
  estimated_cost: string;
  total_latency_ms: number;
  total_demo_budget: string;
  remaining_demo_budget: string;
  demo_budget_reached: boolean;
  by_task_type: ModelUsageTaskSummary[];
};

export type ReviewStatus = "pending" | "completed" | "skipped";

export type ReviewTaskQuestion = {
  id: string;
  question_text: string;
  question_type: string;
  parent_question_id: string | null;
  depth: number;
  severity: number;
  intent_codes: string[];
};

export type ReviewTaskGroup = {
  id: string;
  group_no: number;
  title: string;
  severity: number;
  status: string;
};

export type ReviewTaskSession = {
  id: string;
  title: string;
};

export type ReviewTask = {
  id: string;
  status: ReviewStatus;
  due_at: string;
  last_reviewed_at: string | null;
  last_self_rating: number | null;
  interval_days: number;
  created_at: string;
  updated_at: string;
  question: ReviewTaskQuestion;
  group: ReviewTaskGroup;
  session: ReviewTaskSession;
};

export type ReviewHistoryEntry = {
  id: string;
  result: ReviewStatus;
  self_rating: number | null;
  due_at: string;
  interval_days: number;
  reviewed_at: string;
  question: ReviewTaskQuestion;
  group: ReviewTaskGroup;
  session: ReviewTaskSession;
};

export type ReviewTopic = {
  code: string;
  label: string;
  question_count: number;
  session_count: number;
};

export type ReviewFocus = {
  code: string;
  label: string;
  question_count: number;
  pending_count: number;
  skipped_count: number;
  completed_count: number;
  unmastered_count: number;
  high_severity_unmastered_count: number;
  session_count: number;
};

export type ReviewUpdatePayload = {
  result: ReviewStatus;
  self_rating?: number | null;
};

export async function getHealth(): Promise<HealthResponse> {
  const response = await fetch(`${apiBaseUrl}/health`, {
    cache: "no-store",
  });

  if (!response.ok) {
    throw new Error(`Health request failed with ${response.status}`);
  }

  return response.json() as Promise<HealthResponse>;
}

export async function previewTranscript(
  rawText: string,
): Promise<TranscriptPreviewResponse> {
  const response = await fetch(`${apiBaseUrl}/sessions/preview-text`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      raw_text: rawText,
      language: "zh-CN",
    }),
  });

  if (!response.ok) {
    let message = "解析失败";

    try {
      const error = (await response.json()) as { detail?: string };
      message = error.detail ?? message;
    } catch {
      message = `解析失败，服务返回 ${response.status}`;
    }

    throw new Error(message);
  }

  return response.json() as Promise<TranscriptPreviewResponse>;
}

export async function importSession(
  title: string,
  rawText: string,
  idempotencyKey?: string,
): Promise<SessionResponse> {
  const response = await fetch(`${apiBaseUrl}/sessions/import`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      ...(idempotencyKey ? { "Idempotency-Key": idempotencyKey } : {}),
    },
    body: JSON.stringify({
      title,
      session_type: "defense",
      raw_text: rawText,
      language: "zh-CN",
    }),
  });

  if (!response.ok) {
    const error = (await response.json()) as { detail?: string };
    throw new Error(error.detail ?? "创建复盘失败");
  }

  return response.json() as Promise<SessionResponse>;
}

export async function importSessionBackup(backup: unknown): Promise<SessionResponse> {
  const response = await fetch(`${apiBaseUrl}/sessions/import-backup`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(backup),
  });

  if (!response.ok) {
    throw new Error(await readErrorDetail(response, "导入单场备份失败"));
  }

  return response.json() as Promise<SessionResponse>;
}

export async function importAudioSession(
  title: string,
  file: File,
): Promise<SessionResponse> {
  const formData = new FormData();
  formData.set("title", title);
  formData.set("session_type", "defense");
  formData.set("file", file);
  const response = await fetch(`${apiBaseUrl}/sessions/import-audio`, {
    method: "POST",
    body: formData,
  });

  if (!response.ok) {
    throw new Error(await readErrorDetail(response, "导入音频失败"));
  }

  return response.json() as Promise<SessionResponse>;
}

export type LibraryBackupImportResponse = {
  imported_session_count: number;
  imported_deleted_session_count: number;
  imported_session_ids: string[];
};

export async function importLibraryBackup(
  backup: unknown,
): Promise<LibraryBackupImportResponse> {
  const response = await fetch(`${apiBaseUrl}/export/import`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(backup),
  });

  if (!response.ok) {
    throw new Error(await readErrorDetail(response, "导入全库备份失败"));
  }

  return response.json() as Promise<LibraryBackupImportResponse>;
}

export async function getSessions(
  includeDeleted = false,
): Promise<SessionListItem[]> {
  const query = includeDeleted ? "?include_deleted=true" : "";
  const response = await fetch(`${apiBaseUrl}/sessions${query}`, {
    cache: "no-store",
  });

  if (!response.ok) {
    throw new Error("获取复盘列表失败");
  }

  return response.json() as Promise<SessionListItem[]>;
}

export async function getSession(
  sessionId: string,
  includeDeleted = false,
): Promise<SessionResponse> {
  const query = includeDeleted ? "?include_deleted=true" : "";
  const response = await fetch(`${apiBaseUrl}/sessions/${sessionId}${query}`, {
    cache: "no-store",
  });

  if (!response.ok) {
    throw new Error("获取复盘详情失败");
  }

  return response.json() as Promise<SessionResponse>;
}

export async function reviewSessionAudioTranscript(
  sessionId: string,
  transcript: string,
  idempotencyKey?: string,
): Promise<SessionResponse> {
  const response = await fetch(
    `${apiBaseUrl}/sessions/${encodeURIComponent(sessionId)}/audio/review`,
    {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        ...(idempotencyKey ? { "Idempotency-Key": idempotencyKey } : {}),
      },
      body: JSON.stringify({ transcript }),
    },
  );

  if (!response.ok) {
    throw new Error(await readErrorDetail(response, "AI 审核转写失败"));
  }

  return response.json() as Promise<SessionResponse>;
}

export async function applySessionAudioReview(
  sessionId: string,
  idempotencyKey?: string,
): Promise<SessionResponse> {
  const response = await fetch(
    `${apiBaseUrl}/sessions/${encodeURIComponent(sessionId)}/audio/review/apply`,
    {
      method: "POST",
      headers: idempotencyKey
        ? { "Idempotency-Key": idempotencyKey }
        : undefined,
    },
  );

  if (!response.ok) {
    throw new Error(await readErrorDetail(response, "应用审核草稿失败"));
  }

  return response.json() as Promise<SessionResponse>;
}

export async function diagnoseSession(
  sessionId: string,
  idempotencyKey?: string,
): Promise<SessionResponse> {
  const response = await fetch(
    `${apiBaseUrl}/sessions/${encodeURIComponent(sessionId)}/diagnose`,
    {
      method: "POST",
      headers: idempotencyKey
        ? { "Idempotency-Key": idempotencyKey }
        : undefined,
    },
  );

  if (!response.ok) {
    throw new Error(await readErrorDetail(response, "AI 分析复盘失败"));
  }

  return response.json() as Promise<SessionResponse>;
}

export async function deleteSession(sessionId: string): Promise<SessionResponse> {
  const response = await fetch(
    `${apiBaseUrl}/sessions/${encodeURIComponent(sessionId)}`,
    {
      method: "DELETE",
    },
  );

  if (!response.ok) {
    throw new Error(await readErrorDetail(response, "删除复盘场次失败"));
  }

  return response.json() as Promise<SessionResponse>;
}

export async function restoreSession(sessionId: string): Promise<SessionResponse> {
  const response = await fetch(
    `${apiBaseUrl}/sessions/${encodeURIComponent(sessionId)}/restore`,
    {
      method: "POST",
    },
  );

  if (!response.ok) {
    throw new Error(await readErrorDetail(response, "恢复复盘场次失败"));
  }

  return response.json() as Promise<SessionResponse>;
}

export async function purgeSession(
  sessionId: string,
  confirmTitle: string,
): Promise<SessionPurgeResponse> {
  const response = await fetch(
    `${apiBaseUrl}/sessions/${encodeURIComponent(sessionId)}/purge`,
    {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({ confirm_title: confirmTitle }),
    },
  );

  if (!response.ok) {
    throw new Error(await readErrorDetail(response, "永久擦除复盘场次失败"));
  }

  return response.json() as Promise<SessionPurgeResponse>;
}

export async function getSessionUsage(
  sessionId: string,
): Promise<SessionUsageResponse> {
  const response = await fetch(
    `${apiBaseUrl}/sessions/${encodeURIComponent(sessionId)}/usage`,
    { cache: "no-store" },
  );

  if (!response.ok) {
    throw new Error(await readErrorDetail(response, "获取模型调用记录失败"));
  }

  return response.json() as Promise<SessionUsageResponse>;
}

export async function getModelUsageFailures(
  limit = 5,
): Promise<ModelUsageFailureListResponse> {
  const response = await fetch(
    `${apiBaseUrl}/model-usage/failures?limit=${limit}`,
    { cache: "no-store" },
  );

  if (!response.ok) {
    throw new Error(await readErrorDetail(response, "获取模型调用失败记录失败"));
  }

  return response.json() as Promise<ModelUsageFailureListResponse>;
}

export async function getModelUsageSummary(): Promise<ModelUsageSummaryResponse> {
  const response = await fetch(`${apiBaseUrl}/model-usage/summary`, {
    cache: "no-store",
  });

  if (!response.ok) {
    throw new Error(await readErrorDetail(response, "获取模型调用总览失败"));
  }

  return response.json() as Promise<ModelUsageSummaryResponse>;
}

export async function updateSessionBudget(
  sessionId: string,
  budgetLimit: string | null,
): Promise<SessionUsageResponse> {
  const response = await fetch(
    `${apiBaseUrl}/sessions/${encodeURIComponent(sessionId)}/usage/budget`,
    {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ budget_limit: budgetLimit }),
    },
  );

  if (!response.ok) {
    throw new Error(await readErrorDetail(response, "保存预算上限失败"));
  }

  return response.json() as Promise<SessionUsageResponse>;
}

export function sessionExportUrl(
  sessionId: string,
  format: "markdown" | "json" = "markdown",
): string {
  return `${apiBaseUrl}/sessions/${encodeURIComponent(sessionId)}/export?format=${format}`;
}

export function sessionAudioUrl(sessionId: string): string {
  return `${apiBaseUrl}/sessions/${encodeURIComponent(sessionId)}/audio`;
}

async function readErrorDetail(response: Response, fallback: string): Promise<string> {
  let message = `${fallback}，服务返回 ${response.status}`;

  try {
    const error = (await response.json()) as {
      detail?: string | Array<{ msg?: string }>;
    };
    if (typeof error.detail === "string") {
      message = error.detail;
    } else if (Array.isArray(error.detail)) {
      const details = error.detail
        .map((item) => item.msg)
        .filter((item): item is string => Boolean(item));
      if (details.length > 0) {
        message = details.join("；");
      }
    }
  } catch {
    // Keep the status-based fallback when the server does not return JSON.
  }

  return message;
}

export async function updateQuestionGroup(
  groupId: string,
  payload: QuestionGroupUpdateRequest,
): Promise<QuestionGroupResponse> {
  const response = await fetch(`${apiBaseUrl}/question-groups/${groupId}`, {
    method: "PATCH",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(payload),
  });

  if (!response.ok) {
    throw new Error(await readErrorDetail(response, "保存问题卡失败"));
  }

  return response.json() as Promise<QuestionGroupResponse>;
}

export async function deleteQuestionGroup(
  groupId: string,
): Promise<QuestionGroupResponse> {
  const response = await fetch(`${apiBaseUrl}/question-groups/${groupId}`, {
    method: "DELETE",
  });

  if (!response.ok) {
    throw new Error(await readErrorDetail(response, "删除问题组失败"));
  }

  return response.json() as Promise<QuestionGroupResponse>;
}

export async function restoreQuestionGroup(
  groupId: string,
): Promise<QuestionGroupResponse> {
  const response = await fetch(`${apiBaseUrl}/question-groups/${groupId}/restore`, {
    method: "POST",
  });

  if (!response.ok) {
    throw new Error(await readErrorDetail(response, "恢复问题组失败"));
  }

  return response.json() as Promise<QuestionGroupResponse>;
}

export async function deleteQuestion(
  groupId: string,
  questionId: string,
): Promise<QuestionGroupResponse> {
  const response = await fetch(
    `${apiBaseUrl}/question-groups/${groupId}/questions/${questionId}`,
    {
      method: "DELETE",
    },
  );

  if (!response.ok) {
    throw new Error(await readErrorDetail(response, "删除问题失败"));
  }

  return response.json() as Promise<QuestionGroupResponse>;
}

export async function restoreQuestion(
  groupId: string,
  questionId: string,
): Promise<QuestionGroupResponse> {
  const response = await fetch(
    `${apiBaseUrl}/question-groups/${groupId}/questions/${questionId}/restore`,
    {
      method: "POST",
    },
  );

  if (!response.ok) {
    throw new Error(await readErrorDetail(response, "恢复问题失败"));
  }

  return response.json() as Promise<QuestionGroupResponse>;
}

export async function getReviewTasks(options: {
  status?: ReviewStatus;
  questionType?: QuestionType;
  minSeverity?: number;
} = {}): Promise<ReviewTask[]> {
  const params = new URLSearchParams();
  if (options.status) {
    params.set("status", options.status);
  }
  if (options.questionType) {
    params.set("question_type", options.questionType);
  }
  if (options.minSeverity !== undefined) {
    params.set("min_severity", String(options.minSeverity));
  }
  const query = params.toString();
  const response = await fetch(
    `${apiBaseUrl}/review-tasks${query ? `?${query}` : ""}`,
    { cache: "no-store" },
  );

  if (!response.ok) {
    throw new Error(await readErrorDetail(response, "获取复习任务失败"));
  }

  return response.json() as Promise<ReviewTask[]>;
}

export async function getReviewHistory(
  limit: number = 20,
): Promise<ReviewHistoryEntry[]> {
  const params = new URLSearchParams({ limit: String(limit) });
  const response = await fetch(
    `${apiBaseUrl}/review/history?${params.toString()}`,
    { cache: "no-store" },
  );

  if (!response.ok) {
    throw new Error(await readErrorDetail(response, "获取复习历史失败"));
  }

  return response.json() as Promise<ReviewHistoryEntry[]>;
}

export async function updateReviewTask(
  questionId: string,
  payload: ReviewUpdatePayload,
): Promise<ReviewTask> {
  const response = await fetch(`${apiBaseUrl}/questions/${questionId}/review`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(payload),
  });

  if (!response.ok) {
    throw new Error(await readErrorDetail(response, "更新复习状态失败"));
  }

  return response.json() as Promise<ReviewTask>;
}

export async function getReviewTopics(options: {
  minSessions?: number;
  limit?: number;
} = {}): Promise<ReviewTopic[]> {
  const params = new URLSearchParams();
  if (options.minSessions !== undefined) {
    params.set("min_sessions", String(options.minSessions));
  }
  if (options.limit !== undefined) {
    params.set("limit", String(options.limit));
  }
  const query = params.toString();
  const response = await fetch(
    `${apiBaseUrl}/review/topics${query ? `?${query}` : ""}`,
    { cache: "no-store" },
  );

  if (!response.ok) {
    throw new Error(await readErrorDetail(response, "获取高频主题失败"));
  }

  return response.json() as Promise<ReviewTopic[]>;
}

export async function getReviewFocus(
  limit: number = 5,
): Promise<ReviewFocus[]> {
  const params = new URLSearchParams({ limit: String(limit) });
  const response = await fetch(
    `${apiBaseUrl}/review/focus?${params.toString()}`,
    { cache: "no-store" },
  );

  if (!response.ok) {
    throw new Error(await readErrorDetail(response, "获取复习重点失败"));
  }

  return response.json() as Promise<ReviewFocus[]>;
}

export type RetryAssessment = "better" | "same" | "worse";

export type RetryComparisonDimension = {
  assessment: RetryAssessment;
  note: string;
  helpful: boolean;
};

export type RetryComparison = {
  conclusion: RetryComparisonDimension;
  evidence: RetryComparisonDimension;
  boundary: RetryComparisonDimension;
};

export type RetryAnswer = {
  id: string;
  question_id: string;
  attempt_no: number;
  audio_reference: string | null;
  answer_text: string;
  summary: string | null;
  comparison: RetryComparison | null;
  created_at: string;
  updated_at: string;
};

export type RetryWorkspaceResponse = {
  question: {
    id: string;
    question_text: string;
    question_type: string;
    severity: number;
  };
  group: {
    id: string;
    group_no: number;
    title: string;
  };
  session: {
    id: string;
    title: string;
  };
  original_answer_text: string | null;
  retries: RetryAnswer[];
};

export async function getRetryWorkspace(
  questionId: string,
): Promise<RetryWorkspaceResponse> {
  const response = await fetch(
    `${apiBaseUrl}/questions/${encodeURIComponent(questionId)}/retries`,
    { cache: "no-store" },
  );

  if (!response.ok) {
    throw new Error(await readErrorDetail(response, "获取重答工作区失败"));
  }

  return response.json() as Promise<RetryWorkspaceResponse>;
}

export async function createRetryAnswer(
  questionId: string,
  payload: { answer_text: string; summary?: string },
): Promise<RetryAnswer> {
  const response = await fetch(
    `${apiBaseUrl}/questions/${encodeURIComponent(questionId)}/retries`,
    {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(payload),
    },
  );

  if (!response.ok) {
    throw new Error(await readErrorDetail(response, "保存重答失败"));
  }

  return response.json() as Promise<RetryAnswer>;
}

export async function saveRetryComparison(
  questionId: string,
  retryId: string,
  payload: RetryComparison,
): Promise<RetryAnswer> {
  const response = await fetch(
    `${apiBaseUrl}/questions/${encodeURIComponent(questionId)}/retries/${encodeURIComponent(retryId)}/comparison`,
    {
      method: "PATCH",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(payload),
    },
  );

  if (!response.ok) {
    throw new Error(await readErrorDetail(response, "保存对比失败"));
  }

  return response.json() as Promise<RetryAnswer>;
}

export type ReflectionRecord = {
  id: string;
  question_id: string;
  audio_reference: string | null;
  transcript: string;
  self_rating: number | null;
  key_reason: string | null;
  next_action: string | null;
  created_at: string;
  updated_at: string;
};

export type ReflectionSavePayload = {
  transcript: string;
  self_rating: number | null;
  key_reason: string | null;
  next_action: string | null;
};

export type ReflectionTranscriptionResponse = {
  transcript: string;
  provider: string;
  model_name: string;
  latency_ms: number;
};

export async function getReflection(
  questionId: string,
): Promise<ReflectionRecord | null> {
  const response = await fetch(
    `${apiBaseUrl}/questions/${encodeURIComponent(questionId)}/reflection`,
    { cache: "no-store" },
  );

  if (!response.ok) {
    throw new Error(await readErrorDetail(response, "获取反思记录失败"));
  }

  return response.json() as Promise<ReflectionRecord | null>;
}

export async function saveReflection(
  questionId: string,
  payload: ReflectionSavePayload,
): Promise<ReflectionRecord> {
  const response = await fetch(
    `${apiBaseUrl}/questions/${encodeURIComponent(questionId)}/reflection`,
    {
      method: "PUT",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(payload),
    },
  );

  if (!response.ok) {
    throw new Error(await readErrorDetail(response, "保存反思失败"));
  }

  return response.json() as Promise<ReflectionRecord>;
}

export async function deleteReflection(questionId: string): Promise<void> {
  const response = await fetch(
    `${apiBaseUrl}/questions/${encodeURIComponent(questionId)}/reflection`,
    { method: "DELETE" },
  );

  if (!response.ok) {
    throw new Error(await readErrorDetail(response, "删除反思失败"));
  }
}

export async function transcribeReflection(
  questionId: string,
  audio: File,
  idempotencyKey?: string,
): Promise<ReflectionTranscriptionResponse> {
  const formData = new FormData();
  formData.append("audio", audio);
  const response = await fetch(
    `${apiBaseUrl}/questions/${encodeURIComponent(questionId)}/reflection/transcribe`,
    {
      method: "POST",
      body: formData,
      headers: idempotencyKey
        ? { "Idempotency-Key": idempotencyKey }
        : undefined,
    },
  );

  if (!response.ok) {
    throw new ApiRequestError(
      await readErrorDetail(response, "语音转写失败"),
      response.status,
    );
  }

  return response.json() as Promise<ReflectionTranscriptionResponse>;
}
