import { useCallback, useEffect, useState } from 'react';

const API_BASE = import.meta.env.VITE_BACKEND_URL ?? 'http://127.0.0.1:8080';

export type SourceChunk = {
  document_id: number;
  filename: string;
  chunk_index: number;
  content: string;
  score: number;
};

export type TrajectoryStep = {
  step: string;
  detail: string;
  status: 'ok' | 'warning' | 'error';
};

export type ChatMessage = {
  role: 'user' | 'assistant';
  content: string;
  sources?: SourceChunk[];
  trajectory?: TrajectoryStep[];
};

export type HealthStatus = {
  status: string;
  database: string;
  ollama: string;
  models: Record<string, string>;
  warnings: string[];
};

async function requestJson<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    ...init,
    headers: {
      'Content-Type': 'application/json',
      ...(init?.headers ?? {})
    }
  });
  if (!response.ok) {
    const detail = await response.text();
    throw new Error(detail || `Request failed with ${response.status}`);
  }
  return response.json() as Promise<T>;
}

export function useOfflineChat() {
  const [caseId, setCaseId] = useState<number | null>(null);
  const [caseName, setCaseName] = useState('Demo Matter');
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [health, setHealth] = useState<HealthStatus | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const refreshHealth = useCallback(async () => {
    try {
      setHealth(await requestJson<HealthStatus>('/health'));
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unable to load health status');
    }
  }, []);

  useEffect(() => {
    void refreshHealth();
  }, [refreshHealth]);

  const ensureCase = useCallback(async () => {
    if (caseId) return caseId;
    const created = await requestJson<{ id: number; case_name: string }>('/api/cases', {
      method: 'POST',
      body: JSON.stringify({ case_name: caseName.trim() || 'Demo Matter' })
    });
    setCaseId(created.id);
    return created.id;
  }, [caseId, caseName]);

  const ingestText = useCallback(
    async (filename: string, text: string) => {
      setLoading(true);
      setError(null);
      try {
        const id = await ensureCase();
        await requestJson('/api/ingest', {
          method: 'POST',
          body: JSON.stringify({ case_id: id, filename, title: filename, text })
        });
        await refreshHealth();
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Ingestion failed');
      } finally {
        setLoading(false);
      }
    },
    [ensureCase, refreshHealth]
  );

  const sendMessage = useCallback(
    async (question: string) => {
      const clean = question.trim();
      if (!clean) return;
      setLoading(true);
      setError(null);
      setMessages((items) => [...items, { role: 'user', content: clean }]);
      try {
        const id = await ensureCase();
        const result = await requestJson<{
          answer: string;
          sources: SourceChunk[];
          trajectory: TrajectoryStep[];
        }>('/api/query', {
          method: 'POST',
          body: JSON.stringify({ case_id: id, question: clean })
        });
        setMessages((items) => [
          ...items,
          {
            role: 'assistant',
            content: result.answer,
            sources: result.sources,
            trajectory: result.trajectory
          }
        ]);
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Query failed');
      } finally {
        setLoading(false);
      }
    },
    [ensureCase]
  );

  return {
    apiBase: API_BASE,
    caseId,
    caseName,
    error,
    health,
    loading,
    messages,
    refreshHealth,
    sendMessage,
    setCaseName,
    ingestText
  };
}
