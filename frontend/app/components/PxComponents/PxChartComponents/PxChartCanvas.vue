<script setup lang="ts">
import {
  type NodeDragEvent,
  VueFlow,
  Panel,
  type Connection,
  type EdgeChange,
  type NodeChange,
  type Node,
  type NodeSelectionChange,
  type SnapGrid,
  type Edge,
  useVueFlow,
} from '@vue-flow/core'
import { Background } from '@vue-flow/background'
import PxChartToolbar from './PxChartToolbar.vue'
import { PxChartEdge, PxChartSettingsForm, PxLockEditForm } from '#components'
import { useApi } from '~/composables/useApi'

const { apiFetch } = useApi()
const props = defineProps({ chartId: { type: String, default: -1 } })

const emit = defineEmits<{
  (e: 'containerAdded' | 'edgeConnected'): void
}>()

const { screenToFlowCoordinate, _onPaneReady, getSelectedEdges, addSelectedEdges, removeSelectedEdges } = useVueFlow()

const chartId = props.chartId
const { success: successToast, error: errorToast } = usePixeToast()

const { items: pxNodes, fetchAll: fetchPxNodes, fetchById: fetchPxNodeById } = usePxNodes()
const { items: pxComponents, fetchAll: fetchPxComponents } = usePxComponents()
const { items: pxComponentDefinitions, fetchAll: fetchPxComponentDefinitions } =
  usePxComponentDefinitions()

const {
  items: pxChartEdges,
  fetchAll: fetchPxChartEdges,
  fetchById: fetchPxChartEdgeById,
} = usePxChartEdges(props.chartId)

const { items: pxChartContainers, fetchAll: fetchPxChartContainers } = usePxChartContainers(
  props.chartId,
)

const { loadChartSettingsForUser, settings } = usePxChartSettings(props.chartId)

const {
  nodes,
  edges,
  error,
  pxChartError,
  loadGraph,
  addContainerWithExistingNode,
  addContainerWithNewNode,
  updateContainer,
  switchNodeInContainer,
  applyDefaultNodeChanges,
  addNodeToContainer,
  deleteContainer,
  updateKeysInContainer,
  addEdge,
  applyDefaultEdgeChanges,
  deleteEdge,
  updateLocksOnEdge,
  getKeysForNode,
  changeEdgeDirectionality,
} = usePxChartsCanvasApi(chartId)

const {
  result,
  calculatePathFromSelection,
  resetPathCalculation,
  updateNodeStyling,
  updateEdgeStyling,
} = usePxChartPathCalculation(nodes, edges, settings)

const overlay = useOverlay()
const lockModal = overlay.create(PxLockEditForm)
const settingsModal = overlay.create(PxChartSettingsForm)

const edgeTypes = {
  pxGraph: markRaw(PxChartEdge),
}

// Selected node for context strategy panel
const selectedNodeForAnalysis = ref<{
  nodeId: string
  containerId: string
  nodeName: string
} | null>(null)
const showStrategyPanel = ref(false)
const precomputeLoading = ref(false)
const precomputeStrategy = ref('structural_memory')
const precomputeScope = ref('all')
const precomputeScopeOptions = [
  { value: 'global', label: 'Global Setup' },
  { value: 'node', label: 'Node Setup' },
  { value: 'all', label: 'All Setup' },
]
const precomputeStrategyOptions = [
  { value: 'structural_memory', label: 'Structural Memory' },
  { value: 'simple_sm', label: 'SM-Lite (facts + triples)' },
  { value: 'hierarchical_graph', label: 'H-Graph' },
  { value: 'hmem', label: 'H-MEM' },
  { value: 'combined', label: 'Combined' },
  { value: 'full_context', label: 'Full Context' },
]
const strategiesNeedingNode = new Set(['hmem', 'combined'])

const menuSnapToGrid = ref(true)
//same distance as background grid
const grid = [20, 20] as SnapGrid

const paneContextMenuOpen = ref(false)
const edgeContextMenuOpen = ref(false)
const contextMenuVirtualElement = ref({
  getBoundingClientRect: () => new DOMRect(0, 0, 0, 0),
})
const edgeContextMenuEdge = ref<Edge | null>(null)
const mousePos = ref({ x: 0, y: 0 })
const { vueFlowRef } = useVueFlow()

const paneContextMenuItems = computed(() => [
  {
    label: 'Create new node',
    kbds: 'N',
    icon: 'i-heroicons-plus-solid',
    onSelect() {
      handleAddContainerFromPanel(true, true)
    },
  },
  {
    label: 'Add existing node',
    kbds: 'M',
    icon: 'i-heroicons-arrow-up-on-square',
    onSelect() {
      handleAddContainerFromPanel(false, true)
    },
  },
  {
    type: 'separator' as const,
  },
  {
    label: 'Snap to grid',
    type: 'checkbox' as const,
    kbds: 'G',
    checked: menuSnapToGrid.value,
    onUpdateChecked(checked: boolean) {
      menuSnapToGrid.value = checked
    },
  },
])

const edgeContextMenuItems = computed(() => [
  {
    label: 'Delete edge',
    kbds: '⌫',
    icon: 'i-heroicons-trash',
    onSelect() {
      deleteEdge(edgeContextMenuEdge.value?.id)
    },
  },
  {
    label: 'Edit locks',
    icon: getSelectedEdges.value[0]?.data?.locks.length ? 'i-heroicons-lock-open' : 'i-heroicons-lock-closed',
    onSelect() {
      handleEditLocks()
    }
  },
  {
    label: getSelectedEdges.value[0]?.data?.bidirectional ? 'Make unidirectional' : 'Make bidirectional',
    icon: getSelectedEdges.value[0]?.data?.bidirectional ? 'i-heroicons-arrow-right' : 'i-heroicons-arrows-right-left',
    onSelect() {
      handleChangeEdgeDirectionality()
    },
  },
])

defineShortcuts({
  g: () => {
    handleToggleSnapToGrid()
  },
  n: () => {
    handleAddContainerFromPanel(true, false)
  },
  m: () => {
    handleAddContainerFromPanel(false, false)
  },
})

function handleNodeClick(event: { node: Node }) {
  const container = event.node.data as PxChartContainer
  if (container?.content) {
    selectedNodeForAnalysis.value = {
      nodeId: container.content,
      containerId: container.id,
      nodeName: container.name || 'Unknown',
    }
  }
}

function openStrategyPanel() {
  if (selectedNodeForAnalysis.value) {
    showStrategyPanel.value = true
  }
}

function closeStrategyPanel() {
  showStrategyPanel.value = false
}

async function handlePrecomputeArtifacts() {
  if (precomputeLoading.value) return
  if (
    precomputeScope.value !== 'global' &&
    strategiesNeedingNode.has(precomputeStrategy.value) &&
    !selectedNodeForAnalysis.value
  ) {
    errorToast('Select a node before precomputing this strategy.')
    return
  }
  precomputeLoading.value = true

  try {
    const payload: Record<string, string> = {
      chart_id: chartId,
      strategy: precomputeStrategy.value,
      scope: precomputeScope.value,
    }
    if (selectedNodeForAnalysis.value?.nodeId) {
      payload.node_id = selectedNodeForAnalysis.value.nodeId
    }

    await apiFetch(`/api/context/precompute/`, {
      method: 'POST',
      credentials: 'include',
      headers: {
        'X-CSRFToken': useCookie('csrftoken').value,
      } as HeadersInit,
      body: payload,
    })

    successToast('Precompute complete for this chart.')
  } catch (err) {
    errorToast(err)
  } finally {
    precomputeLoading.value = false
  }
}

async function handleResetArtifacts() {
  const confirmed = window.confirm('Clear cached artifacts for this chart?')
  if (!confirmed) return

  try {
    await apiFetch(`/api/context/precompute/reset/`, {
      method: 'POST',
      credentials: 'include',
      headers: {
        'X-CSRFToken': useCookie('csrftoken').value,
      } as HeadersInit,
      body: {
        chart_id: chartId,
        scope: precomputeScope.value,
      },
    })
    successToast('Artifact cache cleared.')
  } catch (err) {
    errorToast(err)
  }
}

onMounted(() => {
  loadGraph()
  fetchPxNodes()
  fetchPxComponents()
  fetchPxComponentDefinitions()
  fetchPxChartContainers()
  fetchPxChartEdges()
  loadChartSettingsForUser()
})

async function onNodeDragStop(event: NodeDragEvent) {
  for (const node of event.nodes) {
    await updateContainer({
      id: node.id,
      layout: {
        position_x: node.position.x,
        position_y: node.position.y,
        width: node.width as number,
        height: node.height as number,
      },
    })
  }
}

async function onConnect(connection: Connection) {
  await addEdge(connection)
  emit('edgeConnected')
  fetchPxChartEdges()
  updatePath()
}

async function handleDeletePxGraphContainer(containerId: string) {
  await deleteContainer(containerId, true)
  fetchPxChartContainers()
  removeFromSelected(containerId)
}

async function handleUpdatePxGraphContainer(updatedPxChartContainer: Partial<PxChartContainer>) {
  await updateContainer(updatedPxChartContainer)
  fetchPxChartContainers()
}

async function handleAddPxNode(pxGraphContainerId: string, pxNodeId: string) {
  await addNodeToContainer(pxGraphContainerId, pxNodeId)
  fetchPxNodes()
  fetchPxChartContainers()
}

async function handleSwitchPxNode(pxGraphContainerId: string) {
  await switchNodeInContainer(pxGraphContainerId)
  fetchPxNodes()
  fetchPxChartContainers()
}

async function handleEditPxNode(containerId: string, nodeId: string) {
  await fetchPxNodeById(nodeId)
  await updateKeysInContainer(containerId, await getKeysForNode(nodeId))
}

// We disabled the automatic behavior of Vue Flow, therefore, we need to handle all
// changes either ourselves, or let Vue Flow handle them explicitly
async function onNodesChange(changes: NodeChange[]) {
  const defaultChanges: NodeChange[] = []
  for (const change of changes) {
    switch (change.type) {
      // Adding nodes is already handled in addNode
      case 'add':
        break
      case 'remove':
        await deleteContainer(change.id)
        break
      case 'position':
        if (change.dragging) {
          defaultChanges.push(change)
        }
        break
      case 'dimensions':
        defaultChanges.push(change)
        break
      case 'select':
        defaultChanges.push(change)
        await onNodeSelectionChange(change)
        break
    }
  }

  applyDefaultNodeChanges(defaultChanges)
}

async function onEdgesChange(changes: EdgeChange[]) {
  const defaultChanges: EdgeChange[] = []
  for (const change of changes) {
    switch (change.type) {
      // Handled in onConnect
      case 'add':
        break
      case 'select':
        defaultChanges.push(change)
        break
      case 'remove':
        await deleteEdge(change.id)
        break
    }
  }

  applyDefaultEdgeChanges(defaultChanges)
}

async function handleAddContainerFromPanel(newNode = false, onMousePosition = false) {
  let pos = { x: 0, y: 0 }
  if (onMousePosition) {
    //If add via context menu: add at mouse position
    pos.x = mousePos.value.x
    pos.y = mousePos.value.y
  } else {
    //If add via button: add at center of canvas
    if (vueFlowRef.value) {
      const canvas = vueFlowRef.value.getBoundingClientRect()
      pos = screenToFlowCoordinate({
        x: (canvas.left + canvas.width) / 2,
        y: (canvas.top + canvas.height) / 2,
      })
    }
  }
  if (newNode) {
    await addContainerWithNewNode(pos.x, pos.y)
    emit('containerAdded')
  } else {
    await addContainerWithExistingNode(pos.x, pos.y)
    emit('containerAdded')
  }
}

async function handleToggleSnapToGrid() {
  menuSnapToGrid.value = !menuSnapToGrid.value
}

async function onPaneContextMenu(mouseEvent: MouseEvent) {
  // prevent the browser's default menu
  mouseEvent.preventDefault()

  //set mouse position in case the context menu action is an add node action
  mousePos.value = screenToFlowCoordinate({ x: mouseEvent.clientX, y: mouseEvent.clientY })

  //set Virtual Element where menu is centered on at mouse position
  contextMenuVirtualElement.value = {
    getBoundingClientRect: () => new DOMRect(mouseEvent.clientX, mouseEvent.clientY, 0, 0),
  }

  paneContextMenuOpen.value = true
}
async function onEdgeContextMenu(edgeMouseEvent: EdgeMouseEvent) {
  edgeMouseEvent.event.preventDefault()

  //removeSelectedEdges(edges.value.filter(e => e.selected))
  edges.value.forEach(e => {e.selected = false})
  addSelectedEdges([edgeMouseEvent.edge])


  contextMenuVirtualElement.value = {
    getBoundingClientRect: () => new DOMRect(edgeMouseEvent.event.clientX, edgeMouseEvent.event.clientY, 0, 0),
  }
  edgeContextMenuEdge.value = edgeMouseEvent.edge
  edgeContextMenuOpen.value = true
}

const pxNodeIdsInPath = computed(() => {
  const nodes: Array<string | null> = []
  result.value.pathNodes.forEach((containerId) => {
    const container = pxChartContainers.value.find((container) => container.id === containerId)
    if (container) {
      nodes.push(container.content)
    }
  })
  return nodes
})

const pxNodesInChart = computed(() => {
  const ids = nodes.value.map((vueNode) => vueNode.data.content)
  return pxNodes.value.filter((pxN) => ids.includes(pxN.id))
})

async function updatePath() {
  if (selectedNodesInOrder.value.length >= 2) {
    await calculatePathFromSelection(selectedNodesInOrder.value)
    await updateNodeStyling()
    await updateEdgeStyling()
  }
}

const selectedNodesInOrder: Ref<string[]> = ref([])

async function removeFromSelected(idToRemove: string) {
  selectedNodesInOrder.value = selectedNodesInOrder.value.filter((id) => id != idToRemove)
}

async function onNodeSelectionChange(change: NodeSelectionChange) {
  // update record of selected nodes
  if (change.selected) {
    selectedNodesInOrder.value.push(change.id)
  } else {
    removeFromSelected(change.id)
  }

  // update path based on current selection
  if (selectedNodesInOrder.value.length >= 2) {
    await calculatePathFromSelection(selectedNodesInOrder.value)
  } else {
    await resetPathCalculation()
  }
  await updateNodeStyling()
  await updateEdgeStyling()
}

async function handleEditLocks() {
  if (!getSelectedEdges.value.length) return

  const selectedEdge = getSelectedEdges.value[0]!
  const pxChartEdge = pxChartEdges.value.find((pxEdge) => pxEdge.id === selectedEdge.id)!

  await lockModal
    .open({ selectedEdge: pxChartEdge, chartId: chartId })
    .result.then(async (edgeId) => await updateLocksOnEdge(edgeId))

  await fetchPxChartEdgeById(pxChartEdge.id)
}

async function handleEditSettings() {
  await settingsModal
    .open({ chartId: chartId, settings: settings.value })
    .result.then(async () => await loadChartSettingsForUser())
}

async function handleComponentsUpdated() {
  await fetchPxComponents()
}

async function handleChangeEdgeDirectionality() {
  if (!getSelectedEdges.value.length) return

  const selectedEdge = getSelectedEdges.value[0]!
  await changeEdgeDirectionality(selectedEdge.id)
}
</script>

<template>
  <!--
  <PxDiagrams
    :nodes-in-path="pxNodeIdsInPath"
    :px-nodes="pxNodesInChart"
    :px-components="pxComponents"
    :px-component-definitions="pxComponentDefinitions"
  />
  -->
  <div class="h-full flex flex-col min-h-0">
    <PxChartToolbar
      :menu-snap-to-grid="menuSnapToGrid"
      :selected-edges="getSelectedEdges"
      :chart-id="chartId"
      @add-existing-node="handleAddContainerFromPanel(false, false)"
      @add-new-node="handleAddContainerFromPanel(true, false)"
      @toggle-snap-to-grid="handleToggleSnapToGrid()"
      @edit-settings="handleEditSettings()"
      @edit-locks="handleEditLocks()"
      @change-edge-directionality="handleChangeEdgeDirectionality()"
    >
      <template #right>
        <!-- Context Strategy Analysis Button -->
        <div class="flex flex-col items-end gap-2">
          <div class="flex items-center gap-2">
            <USelect
              v-model="precomputeScope"
              :items="precomputeScopeOptions"
              value-key="value"
              label-key="label"
              size="sm"
              :disabled="true"
            />
            <USelect
              v-model="precomputeStrategy"
              :items="precomputeStrategyOptions"
              value-key="value"
              label-key="label"
              size="sm"
              :disabled="true"
            />
            <UButton
              size="sm"
              icon="i-heroicons-cog-6-tooth"
              color="primary"
              :loading="precomputeLoading"
              :disabled="true"
              @click="handlePrecomputeArtifacts"
            >
              Precompute Artifacts
            </UButton>
            <UButton
              size="sm"
              icon="i-heroicons-trash"
              color="error"
              variant="outline"
              :disabled="true"
              @click="handleResetArtifacts"
            >
              Reset Cache
            </UButton>
            <div>
              <UTooltip
                :text="selectedNodeForAnalysis ? 'Analyze Node Context' : 'Select a node first'"
                :content="{ align: 'center', side: 'left' }"
              >
                <UButton
                  size="lg"
                  icon="i-heroicons-cpu-chip"
                  color="warning"
                  :disabled="!selectedNodeForAnalysis || true"
                  @click="openStrategyPanel"
                >
                  Context Analysis
                </UButton>
              </UTooltip>
              <!--
              <div v-if="selectedNodeForAnalysis" class="text-xs text-gray-600 dark:text-gray-400">
                Selected: {{ selectedNodeForAnalysis.nodeName }}
              </div>
              -->
            </div>
          </div>
        </div>
      </template>
    </PxChartToolbar>

    <!-- pane right click menu -->
    <UDropdownMenu
      v-model:open="paneContextMenuOpen"
      :items="paneContextMenuItems"
      :modal="false"
      :content="{
        reference: contextMenuVirtualElement,
        side: 'right',
        align: 'start',
      }"
    >
      <!-- invisible item the dropdown menu is initially centered on -->
      <div class="hidden pointer-events-none" />
    </UDropdownMenu>

    <!-- edge right click menu -->
    <UDropdownMenu
      v-model:open="edgeContextMenuOpen"
      :items="edgeContextMenuItems"
      :modal="false"
      :content="{
        reference: contextMenuVirtualElement,
        side: 'right',
        align: 'start',
      }"
    >
      <!-- invisible item the dropdown menu is initially centered on -->
      <div class="hidden pointer-events-none" />
    </UDropdownMenu>

    <div v-if="pxChartError">
      <div v-if="pxChartError.response?.status === 403">You do not have access to this graph.</div>
      <div v-if="pxChartError.response?.status === 404">This graph does not exist.</div>
    </div>
    <VueFlow
      v-else
      v-model:nodes="nodes"
      v-model:edges="edges"
      class="flex-1 min-h-0"
      :edge-types="edgeTypes"
      :apply-default="false"
      :snap-to-grid="menuSnapToGrid"
      :snap-grid="grid"
      :min-zoom="0.1"
      :max-zoom="4"
      @node-drag-stop="onNodeDragStop"
      @connect="onConnect"
      @nodes-change="onNodesChange"
      @edges-change="onEdgesChange"
      @pane-context-menu="onPaneContextMenu($event)"
      @edge-context-menu="onEdgeContextMenu($event)"
      @node-click="handleNodeClick"
    >
      <!--@nodes-initialized="fitView()"-->
      <Background />

      <Panel :position="'bottom-left'">
        <PxDiagrams
          :nodes-in-path="pxNodeIdsInPath"
          :px-nodes="pxNodesInChart"
          :px-components="pxComponents"
          :px-component-definitions="pxComponentDefinitions"
        />
      </Panel>

      <template #node-pxEmpty="customNodeProps">
        <PxChartContainer
          v-bind="customNodeProps"
          @delete="handleDeletePxGraphContainer"
          @add-px-node="
            (containerId, nodeId) => {
              handleAddPxNode(containerId, nodeId)
            }
          "
          @edit="handleUpdatePxGraphContainer"
        />
      </template>

      <template #node-pxNode="customNodeProps">
        <PxChartContainerNode
          v-bind="customNodeProps"
          @switch-px-node="handleSwitchPxNode"
          @delete="handleDeletePxGraphContainer"
          @update-px-node="(containerId, nodeId) => handleEditPxNode(containerId, nodeId)"
          @components-updated="handleComponentsUpdated"
        />
      </template>
    </VueFlow>

    <!-- Context Strategy Slideover -->
    <USlideover v-model:open="showStrategyPanel" :ui="{ width: 'max-w-lg' }">
      <template #title>
        <div class="flex items-center gap-2">
          <UIcon name="i-heroicons-cpu-chip" />
          Context Strategy Analysis
        </div>
      </template>

      <template #body>
        <ContextStrategyPanel
          v-if="selectedNodeForAnalysis"
          :chart-id="chartId"
          :node-id="selectedNodeForAnalysis.nodeId"
          :node-name="selectedNodeForAnalysis.nodeName"
        />
      </template>

      <template #footer>
        <UButton color="neutral" variant="outline" @click="closeStrategyPanel"> Close</UButton>
      </template>
    </USlideover>

    <div v-if="error" style="color: red; margin-top: 1rem">
      {{ error }}
    </div>
  </div>
</template>

<style scoped></style>
