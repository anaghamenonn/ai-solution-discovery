import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { CheckCircle2, Loader2, PlusCircle, XCircle } from 'lucide-react'
import { type FormEvent, type ReactNode, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import {
  apiErrorMessage,
  approvePocRequest,
  createPocRequest,
  getPocOverview,
  listPocRequests,
  rejectPocRequest,
} from '../services/api'
import type { PocRequest, RequestCategory, RequestPriority, RequestStatus } from '../types/poc'

const STATUS_STYLES: Record<RequestStatus, string> = {
  draft: 'bg-slate-100 text-slate-600',
  submitted: 'bg-amber-100 text-amber-700',
  approved: 'bg-emerald-100 text-emerald-700',
  rejected: 'bg-red-100 text-red-700',
}

const CATEGORIES: RequestCategory[] = ['leave', 'expense', 'equipment', 'it_access', 'other']
const PRIORITIES: RequestPriority[] = ['low', 'medium', 'high']

type ViewRole = 'employee' | 'manager'

export function POCPage() {
  const { projectId } = useParams<{ projectId: string }>()
  const [role, setRole] = useState<ViewRole>('employee')
  const queryClient = useQueryClient()

  const overviewQuery = useQuery({
    queryKey: ['poc-overview', projectId],
    queryFn: () => getPocOverview(projectId!),
    enabled: !!projectId,
  })
  const requestsQuery = useQuery({
    queryKey: ['poc-requests', projectId],
    queryFn: () => listPocRequests(projectId!),
    enabled: !!projectId,
  })

  function invalidate() {
    queryClient.invalidateQueries({ queryKey: ['poc-requests', projectId] })
    queryClient.invalidateQueries({ queryKey: ['poc-overview', projectId] })
  }

  const decisionMutation = useMutation({
    mutationFn: ({ requestId, action }: { requestId: string; action: 'approve' | 'reject' }) =>
      action === 'approve'
        ? approvePocRequest(projectId!, requestId)
        : rejectPocRequest(projectId!, requestId),
    onSuccess: invalidate,
  })

  const requests = requestsQuery.data ?? []

  return (
    <div className="mx-auto max-w-4xl py-8">
      <Link to={`/projects/${projectId}/analysis`} className="text-sm text-indigo-600 hover:underline">
        &larr; Back to analysis
      </Link>

      <div className="mt-1 flex flex-wrap items-start justify-between gap-4">
        <div>
          <h1 className="text-2xl font-semibold text-slate-900">
            {overviewQuery.data?.title ?? 'Employee Request Management'}
          </h1>
          <p className="mt-1 max-w-xl text-sm text-slate-500">{overviewQuery.data?.description}</p>
        </div>
        <div className="inline-flex rounded-lg border border-slate-200 bg-white p-1 shadow-sm">
          {(['employee', 'manager'] as const).map((r) => (
            <button
              key={r}
              onClick={() => setRole(r)}
              className={`rounded-md px-3 py-1.5 text-sm font-medium capitalize transition-colors ${
                role === r ? 'bg-indigo-600 text-white' : 'text-slate-600 hover:bg-slate-100'
              }`}
            >
              {r} view
            </button>
          ))}
        </div>
      </div>

      <div className="mt-6 grid grid-cols-3 gap-3">
        <StatTile label="Submitted" value={overviewQuery.data?.submitted_count ?? 0} color="amber" />
        <StatTile label="Approved" value={overviewQuery.data?.approved_count ?? 0} color="emerald" />
        <StatTile label="Rejected" value={overviewQuery.data?.rejected_count ?? 0} color="red" />
      </div>

      <div className="mt-6">
        {role === 'employee' ? (
          <EmployeeView projectId={projectId!} requests={requests} onCreated={invalidate} />
        ) : (
          <ManagerView
            requests={requests}
            onDecide={(requestId, action) => decisionMutation.mutate({ requestId, action })}
            isDeciding={decisionMutation.isPending}
          />
        )}
      </div>
    </div>
  )
}

function StatTile({ label, value, color }: { label: string; value: number; color: 'amber' | 'emerald' | 'red' }) {
  const colorClass = { amber: 'text-amber-600', emerald: 'text-emerald-600', red: 'text-red-600' }[color]
  return (
    <div className="rounded-xl border border-slate-200 bg-white p-4 text-center shadow-sm">
      <p className={`text-2xl font-semibold ${colorClass}`}>{value}</p>
      <p className="text-xs uppercase tracking-wide text-slate-400">{label}</p>
    </div>
  )
}

function StatusBadge({ status }: { status: RequestStatus }) {
  return (
    <span className={`rounded-full px-2.5 py-0.5 text-xs font-medium capitalize ${STATUS_STYLES[status]}`}>
      {status}
    </span>
  )
}

function EmployeeView({
  projectId,
  requests,
  onCreated,
}: {
  projectId: string
  requests: PocRequest[]
  onCreated: () => void
}) {
  const [title, setTitle] = useState('')
  const [category, setCategory] = useState<RequestCategory>('leave')
  const [description, setDescription] = useState('')
  const [priority, setPriority] = useState<RequestPriority>('medium')
  const [requester, setRequester] = useState('')

  const createMutation = useMutation({
    mutationFn: () => createPocRequest(projectId, { title, category, description, priority, requester }),
    onSuccess: () => {
      setTitle('')
      setDescription('')
      onCreated()
    },
  })

  function handleSubmit(event: FormEvent) {
    event.preventDefault()
    if (!title.trim() || !description.trim() || !requester.trim()) return
    createMutation.mutate()
  }

  return (
    <div className="grid gap-6 md:grid-cols-2">
      <section className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
        <h2 className="flex items-center gap-2 text-base font-semibold text-slate-900">
          <PlusCircle size={18} className="text-indigo-600" />
          New Request
        </h2>
        <form onSubmit={handleSubmit} className="mt-4 space-y-3">
          <Field label="Your name">
            <input
              value={requester}
              onChange={(e) => setRequester(e.target.value)}
              className="input"
              placeholder="Jane Doe"
              required
            />
          </Field>
          <Field label="Title">
            <input
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              className="input"
              placeholder="Annual leave - 5 days"
              required
            />
          </Field>
          <div className="grid grid-cols-2 gap-3">
            <Field label="Category">
              <select value={category} onChange={(e) => setCategory(e.target.value as RequestCategory)} className="input">
                {CATEGORIES.map((c) => (
                  <option key={c} value={c}>
                    {c.replace('_', ' ')}
                  </option>
                ))}
              </select>
            </Field>
            <Field label="Priority">
              <select value={priority} onChange={(e) => setPriority(e.target.value as RequestPriority)} className="input">
                {PRIORITIES.map((p) => (
                  <option key={p} value={p}>
                    {p}
                  </option>
                ))}
              </select>
            </Field>
          </div>
          <Field label="Description">
            <textarea
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              className="input"
              rows={3}
              required
            />
          </Field>
          {createMutation.isError && (
            <p className="text-sm text-red-600">{apiErrorMessage(createMutation.error)}</p>
          )}
          <button
            type="submit"
            disabled={createMutation.isPending}
            className="inline-flex items-center gap-2 rounded-lg bg-indigo-600 px-4 py-2 text-sm font-medium text-white shadow-sm hover:bg-indigo-500 disabled:cursor-not-allowed disabled:opacity-50"
          >
            {createMutation.isPending && <Loader2 size={16} className="animate-spin" />}
            Submit request
          </button>
        </form>
      </section>

      <section className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
        <h2 className="text-base font-semibold text-slate-900">All Requests ({requests.length})</h2>
        <ul className="mt-4 space-y-3">
          {requests.length === 0 && <p className="text-sm italic text-slate-400">No requests yet.</p>}
          {requests.map((r) => (
            <li key={r.id} className="rounded-lg border border-slate-100 bg-slate-50 p-3">
              <div className="flex items-center justify-between">
                <p className="text-sm font-medium text-slate-800">{r.title}</p>
                <StatusBadge status={r.status} />
              </div>
              <p className="mt-1 text-xs text-slate-500">
                {r.requester} &middot; {r.category.replace('_', ' ')} &middot; {r.priority} priority
              </p>
            </li>
          ))}
        </ul>
      </section>
    </div>
  )
}

function ManagerView({
  requests,
  onDecide,
  isDeciding,
}: {
  requests: PocRequest[]
  onDecide: (requestId: string, action: 'approve' | 'reject') => void
  isDeciding: boolean
}) {
  const pending = requests.filter((r) => r.status === 'submitted')
  const decided = requests.filter((r) => r.status !== 'submitted')

  return (
    <div className="space-y-6">
      <section className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
        <h2 className="text-base font-semibold text-slate-900">Pending Approval ({pending.length})</h2>
        <ul className="mt-4 space-y-3">
          {pending.length === 0 && <p className="text-sm italic text-slate-400">Nothing pending. All caught up.</p>}
          {pending.map((r) => (
            <li key={r.id} className="rounded-lg border border-amber-200 bg-amber-50/50 p-3">
              <div className="flex items-center justify-between">
                <p className="text-sm font-medium text-slate-800">{r.title}</p>
                <StatusBadge status={r.status} />
              </div>
              <p className="mt-1 text-xs text-slate-500">
                {r.requester} &middot; {r.category.replace('_', ' ')} &middot; {r.priority} priority
              </p>
              <p className="mt-2 text-sm text-slate-700">{r.description}</p>
              <div className="mt-3 flex gap-2">
                <button
                  onClick={() => onDecide(r.id, 'approve')}
                  disabled={isDeciding}
                  className="inline-flex items-center gap-1.5 rounded-lg bg-emerald-600 px-3 py-1.5 text-xs font-medium text-white hover:bg-emerald-500 disabled:opacity-50"
                >
                  <CheckCircle2 size={14} /> Approve
                </button>
                <button
                  onClick={() => onDecide(r.id, 'reject')}
                  disabled={isDeciding}
                  className="inline-flex items-center gap-1.5 rounded-lg bg-red-600 px-3 py-1.5 text-xs font-medium text-white hover:bg-red-500 disabled:opacity-50"
                >
                  <XCircle size={14} /> Reject
                </button>
              </div>
            </li>
          ))}
        </ul>
      </section>

      <section className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
        <h2 className="text-base font-semibold text-slate-900">Decided ({decided.length})</h2>
        <ul className="mt-4 space-y-2">
          {decided.map((r) => (
            <li key={r.id} className="flex items-center justify-between rounded-lg bg-slate-50 p-3">
              <span className="text-sm text-slate-700">
                {r.title} <span className="text-slate-400">&middot; {r.requester}</span>
              </span>
              <StatusBadge status={r.status} />
            </li>
          ))}
        </ul>
      </section>
    </div>
  )
}

function Field({ label, children }: { label: string; children: ReactNode }) {
  return (
    <label className="block">
      <span className="mb-1 block text-sm font-medium text-slate-700">{label}</span>
      {children}
    </label>
  )
}
