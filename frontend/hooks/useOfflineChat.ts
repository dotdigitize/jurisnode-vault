import { useCallback, useEffect, useState } from 'react';

export type DocumentSummary = {
  id: string;
  case_id: string;
  title: string;
  source_path?: string;
  created_at: string;
  chunk_count: number;
};

export type RetrievalItem = {
  chunk_id: string;
  document_id: string;
  document_title: string;
  chunk_index: number;
  content: string;
  score: number;
};

export type ChatMessage = {
  role: 'user' | 'assistant';
  content: string;
};

type HealthState = {
  online: boolean;
  ollamaAvailable: boolean;
  models: string[];
};

const API_BASE = import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:8000';
const CASE_ID = 'demo-case';

export function useOfflineChat() {
  const [documents, setDocuments] = useState<DocumentSummary[]>([]);
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [retrievalLog, setRetrievalLog] = useState<RetrievalItem[]>([]);
  const [health, setHealth] = useState<HealthState>({
    online: false,
    ollamaAvailable: false,
    models: [],
  });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const refreshDocuments = useCallback(async () => {
    const response = await fetch(`${API_BASE}/api/documents?case_id=${CASE_ID}`);
    if (!response.ok) throw new Error('Unable to load document library.');
    const payload = await response.json();
    setDocuments(payload.documents);
  }, []);

  const refreshHealth = useCallback(async () => {
    try {
      const [healthResponse, modelsResponse] = await Promise.all([
        fetch(`${API_BASE}/health`),
        fetch(`${API_BASE}/models`),
      ]);
      const healthPayload = await healthResponse.json();
      const modelsPayload = await modelsResponse.json();
      setHealth({
        online: healthResponse.ok,
        ollamaAvailable: Boolean(healthPayload.ollama?.available),
        models: modelsPayload.available ?? [],
      });
    } catch {
      setHealth({ online: false, ollamaAvailable: false, models: [] });
    }
  }, []);

  const ingestDocument = useCallback(
    async (title: string, content: string) => {
      setError(null);
      const response = await fetch(`${API_BASE}/api/ingest`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ title, content, case_id: CASE_ID }),
      });
      if (!response.ok) {
        const payload = await response.json();
        throw new Error(payload.detail ?? 'Unable to ingest document.');
      }
      await refreshDocuments();
    },
    [refreshDocuments],
  );

  const ask = useCallback(async (question: string) => {
    const trimmed = question.trim();
    if (!trimmed) return;
    setLoading(true);
    setError(null);
    setMessages((items) => [...items, { role: 'user', content: trimmed }]);
    try {
      const response = await fetch(`${API_BASE}/api/query`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ question: trimmed, case_id: CASE_ID, use_llm: false }),
      });
      if (!response.ok) throw new Error('Query failed.');
      const payload = await response.json();
      setMessages((items) => [...items, { role: 'assistant', content: payload.answer }]);
      setRetrievalLog(payload.retrieval_log);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Query failed.');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    refreshHealth();
    refreshDocuments().catch(() => undefined);
  }, [refreshDocuments, refreshHealth]);

  return {
    documents,
    messages,
    retrievalLog,
    health,
    loading,
    error,
    ask,
    ingestDocument,
    refreshDocuments,
    refreshHealth,
  };
}

