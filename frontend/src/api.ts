const API_BASE =
  import.meta.env.VITE_API_BASE_URL || "http://localhost:8000/api";

export type Trace = {
  id: string;
  user_message: string;
  bot_response: string;
  category: string;
  timestamp: string;
  response_time_ms: number;
};

export type Analytics = {
  total_traces: number;
  average_response_time_ms: number;
  breakdown: { category: string; count: number; percentage: number }[];
  categories: string[];
};

async function handleResponse<T>(res: Response): Promise<T> {
  if (!res.ok) {
    const text = await res.text();
    throw new Error(text || `Request failed with status ${res.status}`);
  }
  return res.json();
}

export async function createTrace(
  userMessage: string
): Promise<Trace> {
  const res = await fetch(`${API_BASE}/traces/create/`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ user_message: userMessage }),
  });
  return handleResponse<Trace>(res);
}

export async function fetchTraces(
  category?: string
): Promise<Trace[]> {
  const url = category
    ? `${API_BASE}/traces/?category=${encodeURIComponent(category)}`
    : `${API_BASE}/traces/`;
  const res = await fetch(url);
  return handleResponse<Trace[]>(res);
}

export async function fetchAnalytics(): Promise<Analytics> {
  const res = await fetch(`${API_BASE}/analytics/`);
  return handleResponse<Analytics>(res);
}

