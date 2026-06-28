import { FileText } from 'lucide-react';
import { DocumentSummary } from '../hooks/useOfflineChat';

type Props = {
  documents: DocumentSummary[];
};

export default function DocumentLibrary({ documents }: Props) {
  return (
    <section className="panel library-panel">
      <div className="panel-heading">
        <h2>Document Library</h2>
        <span>{documents.length} indexed</span>
      </div>
      <div className="document-list">
        {documents.map((document) => (
          <article className="document-row" key={document.id}>
            <FileText size={18} />
            <div>
              <strong>{document.title}</strong>
              <span>{document.chunk_count} retrieval chunks</span>
            </div>
          </article>
        ))}
        {documents.length === 0 && <p className="muted">No local documents indexed yet.</p>}
      </div>
    </section>
  );
}

