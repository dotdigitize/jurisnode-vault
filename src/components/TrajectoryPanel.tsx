import { GitBranch } from 'lucide-react';
import type { ChatMessage } from '../hooks/useOfflineChat';

type Props = {
  messages: ChatMessage[];
};

export function TrajectoryPanel({ messages }: Props) {
  const last = [...messages].reverse().find((message) => message.trajectory?.length);
  const steps = last?.trajectory ?? [];

  return (
    <section className="panel">
      <div className="panel-header">
        <div>
          <p className="eyebrow">Trace</p>
          <h2>Trajectory</h2>
        </div>
        <GitBranch size={20} />
      </div>
      {steps.length === 0 ? (
        <p className="muted">No query trace yet.</p>
      ) : (
        <ol className="trajectory">
          {steps.map((step, index) => (
            <li className={step.status} key={`${step.step}-${index}`}>
              <strong>{step.step}</strong>
              <span>{step.detail}</span>
            </li>
          ))}
        </ol>
      )}
    </section>
  );
}
