export type RequestCategory = 'leave' | 'expense' | 'equipment' | 'it_access' | 'other'
export type RequestPriority = 'low' | 'medium' | 'high'
export type RequestStatus = 'draft' | 'submitted' | 'approved' | 'rejected'

export interface PocRequest {
  id: string
  project_id: string
  title: string
  category: RequestCategory
  description: string
  priority: RequestPriority
  status: RequestStatus
  requester: string
  manager_comment: string | null
  created_at: string
  updated_at: string
}

export interface PocOverview {
  title: string
  description: string
  categories: RequestCategory[]
  priorities: RequestPriority[]
  statuses: RequestStatus[]
  total_requests: number
  submitted_count: number
  approved_count: number
  rejected_count: number
}
