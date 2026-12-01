export const apiBaseUrl =
  process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000/api/v1";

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
};

export type QuestionResponse = {
  id: string;
  source_turn_no: number;
  depth: number;
  question_text: string;
  asker_role: string;
  question_type: string;
  intent_codes: string[];
  severity: number;
  answer: AnswerResponse | null;
};

export type QuestionGroupResponse = {
  id: string;
  group_no: number;
  title: string;
  severity: number;
  status: string;
  questions: QuestionResponse[];
};

export type SessionResponse = {
  id: string;
  title: string;
  session_type: string;
  status: string;
  created_at: string;
  question_groups: QuestionGroupResponse[];
};

export type SessionListItem = Omit<SessionResponse, "question_groups">;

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
): Promise<SessionResponse> {
  const response = await fetch(`${apiBaseUrl}/sessions/import`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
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

export async function getSessions(): Promise<SessionListItem[]> {
  const response = await fetch(`${apiBaseUrl}/sessions`, {
    cache: "no-store",
  });

  if (!response.ok) {
    throw new Error("获取复盘列表失败");
  }

  return response.json() as Promise<SessionListItem[]>;
}

export async function getSession(sessionId: string): Promise<SessionResponse> {
  const response = await fetch(`${apiBaseUrl}/sessions/${sessionId}`, {
    cache: "no-store",
  });

  if (!response.ok) {
    throw new Error("获取复盘详情失败");
  }

  return response.json() as Promise<SessionResponse>;
}
