import { FileUp } from 'lucide-react';
import { useRef, useState } from 'react';

type Props = {
  disabled: boolean;
  onIngest: (filename: string, text: string) => Promise<void>;
};

export function DocumentDropzone({ disabled, onIngest }: Props) {
  const inputRef = useRef<HTMLInputElement | null>(null);
  const [dragActive, setDragActive] = useState(false);

  async function ingestFiles(files: FileList | null) {
    if (!files) return;
    for (const file of Array.from(files)) {
      if (!file.name.endsWith('.txt')) continue;
      await onIngest(file.name, await file.text());
    }
  }

  return (
    <section
      className={`dropzone ${dragActive ? 'dropzone-active' : ''}`}
      onDragEnter={(event) => {
        event.preventDefault();
        setDragActive(true);
      }}
      onDragLeave={() => setDragActive(false)}
      onDragOver={(event) => event.preventDefault()}
      onDrop={(event) => {
        event.preventDefault();
        setDragActive(false);
        void ingestFiles(event.dataTransfer.files);
      }}
    >
      <FileUp size={30} />
      <div>
        <h2>Document Intake</h2>
        <p>Drop local `.txt` demo files or select them from disk.</p>
      </div>
      <button disabled={disabled} onClick={() => inputRef.current?.click()} type="button">
        Select Files
      </button>
      <input
        ref={inputRef}
        accept=".txt,text/plain"
        className="sr-only"
        multiple
        onChange={(event) => void ingestFiles(event.currentTarget.files)}
        type="file"
      />
    </section>
  );
}
