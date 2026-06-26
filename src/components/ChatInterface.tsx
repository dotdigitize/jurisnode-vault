import { Send } from 'lucide-react';
import { FormEvent, useState } from 'react';
import type { ChatMessage } from '../hooks/useOfflineChat';

type Props = {
  disabled: boolean;
  messages: ChatMessage[];
  onSend: (question: string) => Promise<void>;
};

export function ChatInterface({ disabled, messages, onSend }: Props) {
  const [question, setQuestion] = useState('');

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const value = question;
    setQuestion('');
    await onSend(value);
  }

  return (
    <section className="workspace">
      <div className="chat-scroll">
        {messages.length === 0 && (
          <div className="empty-state">
            <h2>Ask against the local case record</h2>
            <p>Ingest demo text first, then ask for facts, contradictions, dates, or source-backed summaries.</p>
          </div>
        )}
        {messages.map((message, index) => (
          <article className={`message ${message.role}`} key={`${message.role}-${index}`}>
            <p>{message.content}</p>
            {message.sources && message.sources.length > 0 && (
              <div className="sources">
                {message.sources.map((source) => (
                  <details key={`${source.filename}-${source.chunk_index}`}>
                    <summary>
                      {source.filename} · chunk {source.chunk_index} · score {source.score.toFixed(2)}
                    </summary>
                    <p>{source.content}</p>
                  </details>
                ))}
              </div>
            )}
          </article>
        ))}
      </div>
      <form className="composer" onSubmit={(event) => void submit(event)}>
        <input
          disabled={disabled}
          onChange={(event) => setQuestion(event.target.value)}
          placeholder="Ask a grounded question about the demo documents"
          value={question}
        />
        <button disabled={disabled || question.trim().length === 0} title="Send question" type="submit">
          <Send size={18} />
        </button>
      </form>
    </section>
  );
}
