import { Activity, Database, RefreshCw, Server } from 'lucide-react';
import type { HealthStatus } from '../hooks/useOfflineChat';

type Props = {
  health: HealthStatus | null;
  onRefresh: () => void;
};

export function SystemStatus({ health, onRefresh }: Props) {
  const statusText = health ? health.status : 'offline';
  const warnings = health?.warnings ?? ['Backend has not responded yet.'];

  return (
    <section className="panel">
      <div className="panel-header">
        <div>
          <p className="eyebrow">Local runtime</p>
          <h2>System Status</h2>
        </div>
        <button className="icon-button" onClick={onRefresh} title="Refresh status" type="button">
          <RefreshCw size={18} />
        </button>
      </div>
      <div className="status-grid">
        <div>
          <Activity size={18} />
          <span>{statusText}</span>
        </div>
        <div>
          <Database size={18} />
          <span>{health?.database ?? 'unknown'}</span>
        </div>
        <div>
          <Server size={18} />
          <span>{health?.ollama ?? 'not checked'}</span>
        </div>
      </div>
      <div className="model-list">
        {Object.entries(health?.models ?? {}).map(([name, state]) => (
          <div key={name}>
            <span>{name}</span>
            <strong>{state}</strong>
          </div>
        ))}
      </div>
      {warnings.length > 0 && (
        <ul className="warnings">
          {warnings.map((warning) => (
            <li key={warning}>{warning}</li>
          ))}
        </ul>
      )}
    </section>
  );
}
