import type { LucideIcon } from 'lucide-react'
import type { ReactNode } from 'react'

interface Props {
  title: string
  icon: LucideIcon
  subtitle?: string
  children: ReactNode
  emptyMessage?: string
  isEmpty?: boolean
}

/** Shared card shell used across the analysis sections/tabs. */
export function AnalysisCard({ title, icon: Icon, subtitle, children, emptyMessage, isEmpty }: Props) {
  return (
    <section className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
      <div className="mb-4 flex items-start gap-3">
        <span className="flex h-9 w-9 shrink-0 items-center justify-center rounded-lg bg-indigo-50 text-indigo-600">
          <Icon size={18} />
        </span>
        <div>
          <h2 className="text-base font-semibold text-slate-900">{title}</h2>
          {subtitle && <p className="text-sm text-slate-500">{subtitle}</p>}
        </div>
      </div>
      {isEmpty ? (
        <p className="text-sm italic text-slate-400">{emptyMessage ?? 'Nothing to show.'}</p>
      ) : (
        children
      )}
    </section>
  )
}
