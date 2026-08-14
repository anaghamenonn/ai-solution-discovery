import { ArrowRight } from 'lucide-react'
import { Fragment } from 'react'

interface Props {
  steps: string[]
  variant?: 'default' | 'proposed'
}

/** Renders an ordered list of steps as a horizontally-wrapping flow diagram. */
export function ProcessFlow({ steps, variant = 'default' }: Props) {
  if (steps.length === 0) {
    return <p className="text-sm italic text-slate-400">No steps identified.</p>
  }

  const boxClass =
    variant === 'proposed'
      ? 'border-emerald-200 bg-emerald-50 text-emerald-900'
      : 'border-slate-200 bg-slate-50 text-slate-800'

  return (
    <div className="flex flex-wrap items-center gap-2">
      {steps.map((step, index) => (
        <Fragment key={index}>
          <div className={`rounded-lg border px-3 py-2 text-sm ${boxClass}`}>
            <span className="mr-1.5 font-semibold text-slate-400">{index + 1}.</span>
            {step}
          </div>
          {index < steps.length - 1 && <ArrowRight size={16} className="shrink-0 text-slate-300" />}
        </Fragment>
      ))}
    </div>
  )
}
