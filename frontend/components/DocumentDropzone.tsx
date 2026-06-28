import { ChangeEvent, FormEvent, useState } from 'react';
import { Upload } from 'lucide-react';

type Props = {
  onIngest: (title: string, content: string) => Promise<void>;
};

export default function DocumentDropzone({ onIngest }: Props) {
  const [title, setTitle] = useState('');
  const [content, setContent] = useState('');
  const [busy, setBusy] = useState(false);

  async function handleFile(event: ChangeEvent<HTMLInputElement>) {
    const file = event.target.files?.[0];
    if (!file) return;
    setTitle(file.name);
    setContent(await file.text());
  }

  async function submit(event: FormEvent) {
    event.preventDefault();
    setBusy(true);
    try {
      await onIngest(title || 'Manual note', content);
      setTitle('');
      setContent('');
    } finally {
      setBusy(false);
    }
  }

  return (
    <form className="panel upload-panel" onSubmit={submit}>
      <div className="panel-heading">
        <h2>Document Intake</h2>
        <label className="icon-button" title="Load a local text file">
          <Upload size={18} />
          <input type="file" accept=".txt,text/plain" onChange={handleFile} />
        </label>
      </div>
      <input
        value={title}
        onChange={(event) => setTitle(event.target.value)}
        placeholder="Document title"
      />
      <textarea
        value={content}
        onChange={(event) => setContent(event.target.value)}
        placeholder="Paste dummy legal document text here."
      />
      <button className="primary" disabled={busy || !content.trim()} type="submit">
        {busy ? 'Indexing...' : 'Index Document'}
      </button>
    </form>
  );
}

