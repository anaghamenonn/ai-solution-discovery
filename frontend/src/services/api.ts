import axios, { AxiosError } from 'axios'
import type { AnalysisResponse } from '../types/analysis'
import type { Source } from '../types/document'
import type { PocOverview, PocRequest, RequestCategory, RequestPriority } from '../types/poc'
import type { Project, ProjectDetail } from '../types/project'

const API_BASE_URL = import.meta.env.VITE_API_URL ?? 'http://localhost:8000'

export const api = axios.create({
  baseURL: API_BASE_URL,
})

/** Pulls the backend's `{"detail": "..."}` message out of an Axios error, if present. */
export function apiErrorMessage(error: unknown, fallback = 'Something went wrong. Please try again.'): string {
  if (axios.isAxiosError(error)) {
    const axiosError = error as AxiosError<{ detail?: string }>
    return axiosError.response?.data?.detail ?? axiosError.message ?? fallback
  }
  if (error instanceof Error) return error.message
  return fallback
}

// ---- Projects ----

export async function createProject(payload: { name: string; description?: string }): Promise<Project> {
  const { data } = await api.post<Project>('/api/projects', payload)
  return data
}

export async function listProjects(): Promise<Project[]> {
  const { data } = await api.get<Project[]>('/api/projects')
  return data
}

export async function getProject(projectId: string): Promise<ProjectDetail> {
  const { data } = await api.get<ProjectDetail>(`/api/projects/${projectId}`)
  return data
}

// ---- Sources / Documents ----

export async function uploadDocument(projectId: string, file: File): Promise<Source> {
  const formData = new FormData()
  formData.append('file', file)
  const { data } = await api.post<Source>(`/api/projects/${projectId}/documents`, formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
  return data
}

export async function listDocuments(projectId: string): Promise<Source[]> {
  const { data } = await api.get<Source[]>(`/api/projects/${projectId}/documents`)
  return data
}

export async function addUrlSource(projectId: string, url: string): Promise<Source> {
  const { data } = await api.post<Source>(`/api/projects/${projectId}/sources/url`, { url })
  return data
}

// ---- Analysis ----

export async function runAnalysis(projectId: string): Promise<AnalysisResponse> {
  const { data } = await api.post<AnalysisResponse>(`/api/projects/${projectId}/analyze`)
  return data
}

export async function getAnalysis(projectId: string): Promise<AnalysisResponse> {
  const { data } = await api.get<AnalysisResponse>(`/api/projects/${projectId}/analysis`)
  return data
}

// ---- POC ----

export async function getPocOverview(projectId: string): Promise<PocOverview> {
  const { data } = await api.get<PocOverview>(`/api/projects/${projectId}/poc`)
  return data
}

export async function listPocRequests(projectId: string): Promise<PocRequest[]> {
  const { data } = await api.get<PocRequest[]>(`/api/projects/${projectId}/poc/requests`)
  return data
}

export async function createPocRequest(
  projectId: string,
  payload: {
    title: string
    category: RequestCategory
    description: string
    priority: RequestPriority
    requester: string
  },
): Promise<PocRequest> {
  const { data } = await api.post<PocRequest>(`/api/projects/${projectId}/poc/requests`, payload)
  return data
}

export async function approvePocRequest(
  projectId: string,
  requestId: string,
  comment?: string,
): Promise<PocRequest> {
  const { data } = await api.post<PocRequest>(
    `/api/projects/${projectId}/poc/requests/${requestId}/approve`,
    { comment },
  )
  return data
}

export async function rejectPocRequest(
  projectId: string,
  requestId: string,
  comment?: string,
): Promise<PocRequest> {
  const { data } = await api.post<PocRequest>(
    `/api/projects/${projectId}/poc/requests/${requestId}/reject`,
    { comment },
  )
  return data
}
