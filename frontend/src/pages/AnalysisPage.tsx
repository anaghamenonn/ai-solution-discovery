import { useQuery } from '@tanstack/react-query'
import {
  AlertTriangle,
  Compass,
  FileQuestion,
  GitCompare,
  Layers,
  ListChecks,
  Workflow,
} from 'lucide-react'
import { useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { AnalysisCard } from '../components/AnalysisCard'
import { ProcessFlow } from '../components/ProcessFlow'
import { SourceReferences } from '../components/SourceReference'
import { SolutionBlueprint } from '../components/SolutionBlueprint'
import { apiErrorMessage, getAnalysis, listDocuments } from '../services/api'

const TABS = [
  'Business Understanding',
  'Current Process',
  'Pain Points',
  'Requirements',
  'Missing Information',
  'Process Improvement',
  'Solution Blueprint',
  'Sources',
] as const
type Tab = (typeof TABS)[number]

export function AnalysisPage() {
  const { projectId } = useParams<{ projectId: string }>()
  const [tab, setTab] = useState<Tab>('Business Understanding')

  const analysisQuery = useQuery({
    queryKey: ['analysis', projectId],
    queryFn: () => getAnalysis(projectId!),
    enabled: !!projectId,
    retry: false,
  })
  const sourcesQuery = useQuery({
    queryKey: ['sources', projectId],
    queryFn: () => listDocuments(projectId!),
    enabled: !!projectId,
  })

  if (analysisQuery.isLoading) {
    return <p className="py-16 text-center text-sm text-slate-400">Loading analysis...</p>
  }

  if (analysisQuery.isError || !analysisQuery.data) {
    return (
      <div className="mx-auto max-w-lg py-16 text-center">
        <p className="text-sm text-red-600">
          {apiErrorMessage(analysisQuery.error, 'No analysis found for this project yet.')}
        </p>
        <Link
          to={`/projects/${projectId}`}
          className="mt-4 inline-block text-sm font-medium text-indigo-600 hover:underline"
        >
          &larr; Back to sources to run analysis
        </Link>
      </div>
    )
  }

  const analysis = analysisQuery.data
  const sources = sourcesQuery.data ?? []

  return (
    <div className="mx-auto max-w-5xl py-8">
      <Link to={`/projects/${projectId}`} className="text-sm text-indigo-600 hover:underline">
        &larr; Back to sources
      </Link>
      <h1 className="mt-1 text-2xl font-semibold text-slate-900">Business Discovery Analysis</h1>
      <p className="text-sm text-slate-500">
        AI model: {analysis.ai_model ?? 'unknown'} &middot; generated{' '}
        {new Date(analysis.created_at).toLocaleString()}
      </p>

      <div className="mt-6 flex flex-wrap gap-2 border-b border-slate-200 pb-3">
        {TABS.map((t) => (
          <button
            key={t}
            onClick={() => setTab(t)}
            className={`rounded-full px-3 py-1.5 text-sm font-medium transition-colors ${
              tab === t ? 'bg-indigo-600 text-white' : 'text-slate-600 hover:bg-slate-100'
            }`}
          >
            {t}
          </button>
        ))}
      </div>

      <div className="mt-6 space-y-4">
        {tab === 'Business Understanding' && (
          <>
            <AnalysisCard title="Business Goal" icon={Compass}>
              <p className="text-sm leading-relaxed text-slate-700">{analysis.business_goal}</p>
            </AnalysisCard>
            <AnalysisCard
              title="Assumptions"
              icon={AlertTriangle}
              subtitle="Inferred, not explicitly stated in any source"
              isEmpty={analysis.assumptions.length === 0}
              emptyMessage="No assumptions were required -- everything was directly supported by the sources."
            >
              <ul className="list-disc space-y-1 pl-5 text-sm text-slate-700">
                {analysis.assumptions.map((a, i) => (
                  <li key={i}>{a}</li>
                ))}
              </ul>
            </AnalysisCard>
            {analysis.contradictions.length > 0 && (
              <AnalysisCard title="Contradictions Between Sources" icon={GitCompare}>
                <ul className="list-disc space-y-1 pl-5 text-sm text-amber-700">
                  {analysis.contradictions.map((c, i) => (
                    <li key={i}>{c}</li>
                  ))}
                </ul>
              </AnalysisCard>
            )}
          </>
        )}

        {tab === 'Current Process' && (
          <AnalysisCard
            title="Current Process"
            icon={Layers}
            subtitle="Reconstructed step by step from the provided sources"
            isEmpty={analysis.current_process.length === 0}
            emptyMessage="No current process could be reconstructed from the sources."
          >
            <ProcessFlow steps={analysis.current_process.map((s) => s.step)} />
            <ul className="mt-4 divide-y divide-slate-100">
              {analysis.current_process.map((step, i) => (
                <li key={i} className="py-2">
                  <p className="text-sm text-slate-700">
                    <span className="mr-1.5 font-semibold text-slate-400">{i + 1}.</span>
                    {step.step}
                  </p>
                  <SourceReferences references={step.source_references} />
                </li>
              ))}
            </ul>
          </AnalysisCard>
        )}

        {tab === 'Pain Points' && (
          <AnalysisCard
            title="Pain Points"
            icon={AlertTriangle}
            isEmpty={analysis.pain_points.length === 0}
            emptyMessage="No pain points were identified in the sources."
          >
            <ul className="space-y-3">
              {analysis.pain_points.map((p, i) => (
                <li key={i} className="rounded-lg bg-red-50 p-3">
                  <p className="text-sm text-red-900">{p.description}</p>
                  <SourceReferences references={p.source_references} />
                </li>
              ))}
            </ul>
          </AnalysisCard>
        )}

        {tab === 'Requirements' && (
          <AnalysisCard
            title="Requirements"
            icon={ListChecks}
            isEmpty={analysis.requirements.length === 0}
            emptyMessage="No requirements were extracted from the sources."
          >
            {(['functional', 'non_functional'] as const).map((type) => {
              const items = analysis.requirements.filter((r) => r.type === type)
              if (items.length === 0) return null
              return (
                <div key={type} className="mb-4 last:mb-0">
                  <h3 className="mb-2 text-xs font-semibold uppercase tracking-wide text-slate-400">
                    {type === 'functional' ? 'Functional' : 'Non-Functional'}
                  </h3>
                  <ul className="space-y-2">
                    {items.map((r, i) => (
                      <li key={i} className="rounded-lg bg-slate-50 p-3">
                        <p className="text-sm text-slate-700">{r.description}</p>
                        <SourceReferences references={r.source_references} />
                      </li>
                    ))}
                  </ul>
                </div>
              )
            })}
          </AnalysisCard>
        )}

        {tab === 'Missing Information' && (
          <AnalysisCard
            title="Missing Information"
            icon={FileQuestion}
            subtitle="Needed for a complete picture, but not covered by any source"
            isEmpty={analysis.missing_information.length === 0}
            emptyMessage="No missing information was flagged."
          >
            <ul className="list-disc space-y-1 pl-5 text-sm text-slate-700">
              {analysis.missing_information.map((m, i) => (
                <li key={i}>{m}</li>
              ))}
            </ul>
          </AnalysisCard>
        )}

        {tab === 'Process Improvement' && (
          <AnalysisCard
            title="Process Improvements"
            icon={GitCompare}
            isEmpty={analysis.process_improvements.length === 0}
            emptyMessage="No process improvements were suggested."
          >
            <div className="space-y-4">
              {analysis.process_improvements.map((imp, i) => (
                <div key={i} className="rounded-lg border border-slate-200 p-4">
                  <p className="text-sm font-semibold text-slate-900">{imp.area}</p>
                  <div className="mt-2 grid gap-3 sm:grid-cols-2">
                    <div className="rounded-md bg-slate-50 p-3">
                      <p className="text-xs font-medium uppercase text-slate-400">Current</p>
                      <p className="text-sm text-slate-700">{imp.current}</p>
                    </div>
                    <div className="rounded-md bg-emerald-50 p-3">
                      <p className="text-xs font-medium uppercase text-emerald-500">Proposed</p>
                      <p className="text-sm text-emerald-800">{imp.proposed}</p>
                    </div>
                  </div>
                  <p className="mt-2 text-sm text-slate-500">
                    <span className="font-medium text-slate-600">Benefit:</span> {imp.benefit}
                  </p>
                </div>
              ))}
            </div>
          </AnalysisCard>
        )}

        {tab === 'Solution Blueprint' && <SolutionBlueprint analysis={analysis} />}

        {tab === 'Sources' && (
          <AnalysisCard
            title="Sources Used In This Analysis"
            icon={Workflow}
            isEmpty={sources.length === 0}
            emptyMessage="No sources found."
          >
            <ul className="space-y-3">
              {sources.map((source) => (
                <li key={source.id} className="rounded-lg border border-slate-100 bg-slate-50 p-3">
                  <div className="flex items-center justify-between">
                    <p className="text-sm font-medium text-slate-800">{source.name}</p>
                    <span className="text-xs uppercase tracking-wide text-slate-400">
                      {source.source_type}
                    </span>
                  </div>
                  {source.extracted_text && (
                    <p className="mt-1 line-clamp-2 text-xs text-slate-500">
                      {source.extracted_text.slice(0, 220)}
                      {source.extracted_text.length > 220 ? '…' : ''}
                    </p>
                  )}
                </li>
              ))}
            </ul>
          </AnalysisCard>
        )}
      </div>
    </div>
  )
}
