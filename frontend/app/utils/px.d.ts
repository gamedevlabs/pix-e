const pxValueTypes = ['none', 'number', 'string', 'boolean'] as const
type PxValueType = (typeof pxValueTypes)[number]

const pxContainerContentTypes = ['pxEmpty', 'pxNode'] as const
type PxContainerContentType = (typeof pxContainerContentTypes)[number]

interface PxComponentDefinition {
  id: string
  name: string
  type: PxValueType
  created_at: string
  updated_at: string
  created_by: number | null
  project?: number | null
}

interface PxComponent {
  id: string
  value: PxValueType
  created_at: string
  updated_at: string
  node: string
  definition: string
}

/*
interface PXNode {
  id: string
  name: string
  description: string
  values: Record<string, unknown> // key = component id, value = actual value
}
 */

interface PxNode extends NamedEntity {
  id: string
  name: string
  description: string
  components: PxComponent[]
  keys: PxKey[]
  charts: PxChart[]
  created_at: string
  updated_at: string
  created_by: number | null
  project?: number | null
}

interface PxChart extends NamedEntity {
  id: string
  name: string
  description: string
  associatedNode?: string | null
  containers: PxChartContainer[]
  edges: PxChartEdge[]
  created_by?: number | null
  created_at: string
  updated_at: string
  project?: number | null
}

interface PxChartContainer {
  id: string
  name: string
  content: string | null
  type: PxContainerContentType
  layout: PxChartContainerLayout
  px_chart: string
  created_by: number | null
  created_at: string
  updated_at: string
}

interface PxChartContainerLayout {
  position_x: number
  position_y: number
  width: number
  height: number
}

interface PxChartEdge {
  id: string
  px_chart: string
  source: string
  sourceHandle: string
  target: string
  targetHandle: string
  locks: PxLock[]
  bidirectional: boolean
  created_at: string
  updated_at: string
  created_by: number | null
}

interface PxChartSettings {
  id: string
  px_chart: string
  use_locks: boolean
  ignore_consumable_keys: boolean
  show_soft_locks: boolean
  created_at: string
  updated_at: string
  created_by: number | null
}
