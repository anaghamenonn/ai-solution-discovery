export interface SourceReference {
  source_id: string
  source_name: string
}

export interface ProcessStep {
  step: string
  source_references: SourceReference[]
}

export interface PainPoint {
  description: string
  source_references: SourceReference[]
}

export interface Requirement {
  description: string
  type: 'functional' | 'non_functional'
  source_references: SourceReference[]
}

export interface ProcessImprovement {
  area: string
  current: string
  proposed: string
  benefit: string
}

export interface Role {
  name: string
  description: string
}

export interface Module {
  name: string
  description: string
}

export interface Screen {
  name: string
  description: string
}

export interface BusinessAnalysis {
  business_goal: string
  current_process: ProcessStep[]
  pain_points: PainPoint[]
  requirements: Requirement[]
  missing_information: string[]
  process_improvements: ProcessImprovement[]
  user_roles: Role[]
  modules: Module[]
  screens: Screen[]
  application_flow: string[]
  assumptions: string[]
  contradictions: string[]
}

export interface AnalysisResponse extends BusinessAnalysis {
  id: string
  project_id: string
  ai_model: string | null
  created_at: string
}
