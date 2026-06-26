import { ChatInterface } from './components/ChatInterface';
import { DocumentDropzone } from './components/DocumentDropzone';
import { SystemStatus } from './components/SystemStatus';
import { TrajectoryPanel } from './components/TrajectoryPanel';
import { useOfflineChat } from './hooks/useOfflineChat';

export default function App() {
  const chat = useOfflineChat();

  return (
    <main className="app-shell">
      <header className="topbar">
        <div>
          <p className="eyebrow">Offline document intelligence lab</p>
          <h1>JurisNode Vault</h1>
        </div>
        <label>
          <span>Case</span>
          <input
            onChange={(event) => chat.setCaseName(event.target.value)}
            value={chat.caseName}
            placeholder="Case name"
          />
        </label>
      </header>

      {chat.error && <div className="error-banner">{chat.error}</div>}

      <div className="layout">
        <aside className="sidebar">
          <SystemStatus health={chat.health} onRefresh={() => void chat.refreshHealth()} />
          <DocumentDropzone disabled={chat.loading} onIngest={chat.ingestText} />
          <TrajectoryPanel messages={chat.messages} />
        </aside>
        <ChatInterface disabled={chat.loading} messages={chat.messages} onSend={chat.sendMessage} />
      </div>
    </main>
  );
}
