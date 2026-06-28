import { Database, Server, WifiOff } from 'lucide-react';
import ChatInterface from './components/ChatInterface';
import DocumentDropzone from './components/DocumentDropzone';
import DocumentLibrary from './components/DocumentLibrary';
import { useOfflineChat } from './hooks/useOfflineChat';

export default function App() {
  const {
    documents,
    messages,
    retrievalLog,
    health,
    loading,
    error,
    ask,
    ingestDocument,
  } = useOfflineChat();

  return (
    <main>
      <header className="topbar">
        <div>
          <h1>JurisNode Vault</h1>
          <p>Offline local LLM prototype for dummy legal document analysis.</p>
        </div>
        <div className="status-strip">
          <span className={health.online ? 'status ok' : 'status warn'}>
            <Server size={16} />
            API {health.online ? 'online' : 'offline'}
          </span>
          <span className={health.ollamaAvailable ? 'status ok' : 'status warn'}>
            <Database size={16} />
            Ollama {health.ollamaAvailable ? 'available' : 'not detected'}
          </span>
          <span className="status">
            <WifiOff size={16} />
            External APIs disabled
          </span>
        </div>
      </header>

      {error && <div className="error-banner">{error}</div>}

      <section className="workspace">
        <div className="left-column">
          <DocumentDropzone onIngest={ingestDocument} />
          <DocumentLibrary documents={documents} />
        </div>
        <ChatInterface
          messages={messages}
          retrievalLog={retrievalLog}
          loading={loading}
          onAsk={ask}
        />
      </section>
    </main>
  );
}

