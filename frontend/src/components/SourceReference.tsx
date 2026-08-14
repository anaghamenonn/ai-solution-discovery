import { FileText } from 'lucide-react'
import type { SourceReference as SourceReferenceType } from '../types/analysis'

interface Props {
  references: SourceReferenceType[]
}

/** Small pill list showing which uploaded sources back a given finding. */
export function SourceReferences({ references }: Props) {
  if (references.length === 0) return null

  return (
    <div className="mt-2 flex flex-wrap gap-1.5">
      {references.map((ref) => (
        <span
          key={`${ref.source_id}-${ref.source_name}`}
          className="inline-flex items-center gap-1 rounded-full bg-indigo-50 px-2 py-0.5 text-xs font-medium text-indigo-700 ring-1 ring-inset ring-indigo-200"
          title={`Source: ${ref.source_name}`}
        >
          <FileText size={12} />
          {ref.source_name}
        </span>
      ))}
    </div>
  )
}
