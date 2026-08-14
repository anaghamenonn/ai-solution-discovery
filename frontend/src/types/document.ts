export type SourceType = 'pdf' | 'docx' | 'txt' | 'image' | 'url'

export interface Source {
  id: string
  project_id: string
  name: string
  source_type: SourceType
  extracted_text: string | null
  source_metadata: Record<string, unknown>
  created_at: string
}
