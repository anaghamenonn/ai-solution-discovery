import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { FileText, Globe, Image as ImageIcon, Loader2, Sparkles } from 'lucide-react'
import { type FormEvent, useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'
import {
  addUrlSource,
  apiErrorMessage,
  createProject,
  getProject,
  listDocuments,
  listProjects,
  runAnalysis,
  uploadDocument,
} from '../services/api'
import type { Source, SourceType } from '../types/document'
import { FileUploader } from '../components/FileUploader'

const SOURCE_ICON: Record<SourceType, typeof FileText> = {
  pdf: FileText,
  docx: FileText,
  txt: FileText,
  image: ImageIcon,
  url: Globe,
}

export function DiscoveryPage() {
  const { projectId } = useParams()
  const navigate = useNavigate()

  if (!projectId) {
    return <ProjectListView onCreated={(id) => navigate(`/projects/${id}`)} />
  }
  return <ProjectWorkspace projectId={projectId} />
}

function ProjectListView({ onCreated }: { onCreated: (projectId: string) => void }) {
  const [name, setName] = useState('')
  const [description, setDescription] = useState('')
  const queryClient = useQueryClient()

  const projectsQuery = useQuery({ queryKey: ['projects'], queryFn: listProjects })

  const createMutation = useMutation({
    mutationFn: () => createProject({ name: name.trim(), description: description.trim() || undefined }),
    onSuccess: (project) => {
      queryClient.invalidateQueries({ queryKey: ['projects'] })
      onCreated(project.id)
    },
  })

  function handleSubmit(event: FormEvent) {
    event.preventDefault()
    if (!name.trim()) return
    createMutation.mutate()
  }

  return (
    <div className="mx-auto grid max-w-4xl gap-8 py-8 md:grid-cols-2">
      <div>
        <h1 className="text-2xl font-semibold text-slate-900">New Discovery Project</h1>
        <p className="mt-1 text-sm text-slate-500">
          Start a new client discovery. You'll attach transcripts, notes, documents, screenshots,
          and website references next.
        </p>
        <form onSubmit={handleSubmit} className="mt-6 space-y-4">
          <div>
            <label className="block text-sm font-medium text-slate-700">Project name</label>
            <input
              value={name}
              onChange={(e) => setName(e.target.value)}
              placeholder="e.g. Acme Corp - Employee Requests"
              className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm shadow-sm focus:border-indigo-400 focus:outline-none focus:ring-1 focus:ring-indigo-400"
              required
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-slate-700">Description (optional)</label>
            <textarea
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              rows={3}
              placeholder="A sentence or two of context for this engagement."
              className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm shadow-sm focus:border-indigo-400 focus:outline-none focus:ring-1 focus:ring-indigo-400"
            />
          </div>
          {createMutation.isError && (
            <p className="text-sm text-red-600">{apiErrorMessage(createMutation.error)}</p>
          )}
          <button
            type="submit"
            disabled={createMutation.isPending || !name.trim()}
            className="inline-flex items-center gap-2 rounded-lg bg-indigo-600 px-4 py-2 text-sm font-medium text-white shadow-sm hover:bg-indigo-500 disabled:cursor-not-allowed disabled:opacity-50"
          >
            {createMutation.isPending && <Loader2 size={16} className="animate-spin" />}
            Create project
          </button>
        </form>
      </div>

      <div>
        <h2 className="text-sm font-semibold uppercase tracking-wide text-slate-500">
          Existing projects
        </h2>
        <div className="mt-3 space-y-2">
          {projectsQuery.isLoading && <p className="text-sm text-slate-400">Loading...</p>}
          {projectsQuery.data?.length === 0 && (
            <p className="text-sm text-slate-400">No projects yet. Create your first one.</p>
          )}
          {projectsQuery.data?.map((project) => (
            <button
              key={project.id}
              onClick={() => onCreated(project.id)}
              className="block w-full rounded-lg border border-slate-200 bg-white px-4 py-3 text-left shadow-sm hover:border-indigo-300 hover:bg-indigo-50/40"
            >
              <p className="font-medium text-slate-900">{project.name}</p>
              {project.description && <p className="text-sm text-slate-500">{project.description}</p>}
            </button>
          ))}
        </div>
      </div>
    </div>
  )
}

function ProjectWorkspace({ projectId }: { projectId: string }) {
  const navigate = useNavigate()
  const queryClient = useQueryClient()
  const [url, setUrl] = useState('')
  const [uploadError, setUploadError] = useState<string | null>(null)

  const projectQuery = useQuery({ queryKey: ['project', projectId], queryFn: () => getProject(projectId) })
  const sourcesQuery = useQuery({
    queryKey: ['sources', projectId],
    queryFn: () => listDocuments(projectId),
  })

  const uploadMutation = useMutation({
    mutationFn: (file: File) => uploadDocument(projectId, file),
    onSuccess: () => {
      setUploadError(null)
      queryClient.invalidateQueries({ queryKey: ['sources', projectId] })
      queryClient.invalidateQueries({ queryKey: ['project', projectId] })
    },
    onError: (error) => setUploadError(apiErrorMessage(error)),
  })

  const urlMutation = useMutation({
    mutationFn: (value: string) => addUrlSource(projectId, value),
    onSuccess: () => {
      setUploadError(null)
      setUrl('')
      queryClient.invalidateQueries({ queryKey: ['sources', projectId] })
      queryClient.invalidateQueries({ queryKey: ['project', projectId] })
    },
    onError: (error) => setUploadError(apiErrorMessage(error)),
  })

  const analyzeMutation = useMutation({
    mutationFn: () => runAnalysis(projectId),
    onSuccess: () => navigate(`/projects/${projectId}/analysis`),
  })

  async function handleFiles(files: File[]) {
    for (const file of files) {
      await uploadMutation.mutateAsync(file).catch(() => undefined)
    }
  }

  function handleAddUrl(event: FormEvent) {
    event.preventDefault()
    if (!url.trim()) return
    urlMutation.mutate(url.trim())
  }

  const sources: Source[] = sourcesQuery.data ?? []

  return (
    <div className="mx-auto max-w-4xl py-8">
      <div className="mb-6">
        <Link to="/" className="text-sm text-indigo-600 hover:underline">
          &larr; All projects
        </Link>
        <h1 className="mt-1 text-2xl font-semibold text-slate-900">
          {projectQuery.data?.name ?? 'Project'}
        </h1>
        {projectQuery.data?.description && (
          <p className="text-sm text-slate-500">{projectQuery.data.description}</p>
        )}
      </div>

      <section className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
        <h2 className="text-base font-semibold text-slate-900">Add client sources</h2>
        <p className="mt-1 text-sm text-slate-500">
          Upload meeting transcripts, call notes, WhatsApp exports, PDFs, DOCX files, or
          screenshots -- or add a reference URL.
        </p>

        <div className="mt-4">
          <FileUploader onFilesSelected={handleFiles} disabled={uploadMutation.isPending} />
        </div>

        <form onSubmit={handleAddUrl} className="mt-4 flex gap-2">
          <input
            value={url}
            onChange={(e) => setUrl(e.target.value)}
            placeholder="https://client-website.com/about"
            className="flex-1 rounded-lg border border-slate-300 px-3 py-2 text-sm shadow-sm focus:border-indigo-400 focus:outline-none focus:ring-1 focus:ring-indigo-400"
          />
          <button
            type="submit"
            disabled={urlMutation.isPending || !url.trim()}
            className="inline-flex items-center gap-2 rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm font-medium text-slate-700 shadow-sm hover:bg-slate-50 disabled:cursor-not-allowed disabled:opacity-50"
          >
            {urlMutation.isPending ? <Loader2 size={16} className="animate-spin" /> : <Globe size={16} />}
            Add URL
          </button>
        </form>

        {uploadError && <p className="mt-2 text-sm text-red-600">{uploadError}</p>}
      </section>

      <section className="mt-6 rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
        <h2 className="text-base font-semibold text-slate-900">
          Sources ({sources.length})
        </h2>
        {sourcesQuery.isLoading && <p className="mt-2 text-sm text-slate-400">Loading...</p>}
        {sources.length === 0 && !sourcesQuery.isLoading && (
          <p className="mt-2 text-sm italic text-slate-400">No sources added yet.</p>
        )}
        <ul className="mt-3 space-y-2">
          {sources.map((source) => {
            const Icon = SOURCE_ICON[source.source_type]
            return (
              <li
                key={source.id}
                className="flex items-center gap-3 rounded-lg border border-slate-100 bg-slate-50 px-3 py-2"
              >
                <Icon size={16} className="shrink-0 text-slate-400" />
                <div className="min-w-0 flex-1">
                  <p className="truncate text-sm font-medium text-slate-800">{source.name}</p>
                  <p className="text-xs uppercase tracking-wide text-slate-400">
                    {source.source_type}
                  </p>
                </div>
              </li>
            )
          })}
        </ul>
      </section>

      <div className="mt-6 flex items-center justify-between">
        {analyzeMutation.isError && (
          <p className="text-sm text-red-600">{apiErrorMessage(analyzeMutation.error)}</p>
        )}
        <div className="ml-auto flex items-center gap-3">
          {projectQuery.data?.has_analysis && (
            <Link
              to={`/projects/${projectId}/analysis`}
              className="text-sm font-medium text-indigo-600 hover:underline"
            >
              View existing analysis
            </Link>
          )}
          <button
            onClick={() => analyzeMutation.mutate()}
            disabled={analyzeMutation.isPending || sources.length === 0}
            className="inline-flex items-center gap-2 rounded-lg bg-indigo-600 px-4 py-2 text-sm font-medium text-white shadow-sm hover:bg-indigo-500 disabled:cursor-not-allowed disabled:opacity-50"
          >
            {analyzeMutation.isPending ? (
              <Loader2 size={16} className="animate-spin" />
            ) : (
              <Sparkles size={16} />
            )}
            Analyze Client Information
          </button>
        </div>
      </div>
    </div>
  )
}
