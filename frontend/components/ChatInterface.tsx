import { FormEvent, useState } from 'react';
import { Send } from 'lucide-react';
import { ChatMessage, RetrievalItem } from '../hooks/useOfflineChat';

type Props = {
  messages: ChatMessage[];
  retrievalLog: RetrievalItem[];
  loading: boolean;
  onAsk: (question: string) => Promise<void>;
};

export default function ChatInterface({ messages, retrievalLog, loading, onAsk }: Props) {
  const [question, setQuestion] = useState('');

  async function submit(event: FormEvent) {
    event.preventDefault();
    const value = question;
    setQuestion('');
    await onAsk(value);
  }

  return (
    <section className="chat-grid">
      <div className="panel chat-panel">
        <div className="panel-heading">
          <h2>Offline Query</h2>
          <span>Dummy documents only</span>
        </div>
        <div className="messages">
          {messages.map((message, index) => (
            <div className={`message ${message.role}`} key={`${message.role}-${index}`}>
              {message.content}
            </div>
          ))}
          {messages.length === 0 && (
            <p className="muted">
              Ask about the indexed sample matter. Responses are grounded in local text chunks.
            </p>
          )}
        </div>
        <form className="query-form" onSubmit={submit}>
          <input
            value={question}
            onChange={(event) => setQuestion(event.target.value)}
            placeholder="Ask a document-grounded question"
          />
          <button className="icon-button filled" disabled={loading || !question.trim()} type="submit">
            <Send size={18} />
          </button>
        </form>
      </div>
      <aside className="panel retrieval-panel">
        <div className="panel-heading">
          <h2>Retrieval Log</h2>
          <span>{retrievalLog.length} hits</span>
        </div>
        {retrievalLog.map((item) => (
          <article className="retrieval-item" key={item.chunk_id}>
            <strong>{item.document_title}</strong>
            <span>Score {item.score}</span>
            <p>{item.content}</p>
          </article>
        ))}
        {retrievalLog.length === 0 && <p className="muted">No query has run in this session.</p>}
      </aside>
    </section>
  );
}

