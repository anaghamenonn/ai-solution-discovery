export interface Project {
  id: string
  name: string
  description: string | null
  created_at: string
}

export interface ProjectDetail extends Project {
  source_count: number
  has_analysis: boolean
}
