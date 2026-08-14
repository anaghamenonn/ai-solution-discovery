import { UploadCloud } from 'lucide-react'
import { useRef, useState, type DragEvent } from 'react'

interface Props {
  onFilesSelected: (files: File[]) => void
  disabled?: boolean
}

const ACCEPTED_EXTENSIONS = '.pdf,.docx,.txt,.png,.jpg,.jpeg,.webp'

/** Drag-and-drop / click-to-browse uploader for PDF, DOCX, TXT, and image sources. */
export function FileUploader({ onFilesSelected, disabled }: Props) {
  const [isDragOver, setIsDragOver] = useState(false)
  const inputRef = useRef<HTMLInputElement>(null)

  function handleDrop(event: DragEvent<HTMLDivElement>) {
    event.preventDefault()
    setIsDragOver(false)
    if (disabled) return
    const files = Array.from(event.dataTransfer.files)
    if (files.length > 0) onFilesSelected(files)
  }

  return (
    <div
      role="button"
      tabIndex={0}
      onClick={() => inputRef.current?.click()}
      onKeyDown={(e) => e.key === 'Enter' && inputRef.current?.click()}
      onDragOver={(e) => {
        e.preventDefault()
        if (!disabled) setIsDragOver(true)
      }}
      onDragLeave={() => setIsDragOver(false)}
      onDrop={handleDrop}
      className={`flex cursor-pointer flex-col items-center justify-center rounded-xl border-2 border-dashed px-6 py-8 text-center transition-colors ${
        disabled
          ? 'cursor-not-allowed border-slate-200 bg-slate-50 text-slate-300'
          : isDragOver
            ? 'border-indigo-400 bg-indigo-50 text-indigo-600'
            : 'border-slate-300 text-slate-500 hover:border-indigo-300 hover:bg-slate-50'
      }`}
    >
      <UploadCloud size={28} className="mb-2" />
      <p className="text-sm font-medium">Drag & drop files, or click to browse</p>
      <p className="mt-1 text-xs text-slate-400">PDF, DOCX, TXT, PNG, JPG</p>
      <input
        ref={inputRef}
        type="file"
        multiple
        accept={ACCEPTED_EXTENSIONS}
        disabled={disabled}
        className="hidden"
        onChange={(e) => {
          const files = Array.from(e.target.files ?? [])
          if (files.length > 0) onFilesSelected(files)
          e.target.value = ''
        }}
      />
    </div>
  )
}
