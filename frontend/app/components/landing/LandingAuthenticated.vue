<script setup lang="ts">
import type { DropdownMenuItem } from '@nuxt/ui'
import type { ProjectRole } from '~/utils/project'
import LandingStandaloneModuleCard from '~/components/landing/LandingStandaloneModuleCard.vue'
import ProjectImporter from '~/components/ProjectImporter.vue'

interface ProjectCard {
  id: number
  label: string
  description?: string
  icon?: string
  role?: ProjectRole
  owner?: string
  initials?: string
  updatedAt?: string
}

interface StandaloneModule {
  id: string
  label: string
  description: string
  icon: string
  to: string
}

defineProps<{
  username: string
}>()

const router = useRouter()
const { projects, switchProject, deleteProject, fetchProjects } = useProjectHandler()

const open = ref(false)

const getInitials = (name: string): string =>
  name
    .split(' ')
    .map((w) => w[0])
    .join('')
    .toUpperCase()
    .slice(0, 2)

// Project cards sorted by most recently edited.
const projectCards = computed<ProjectCard[]>(() => {
  const list = (projects?.value ?? []).slice().sort((a, b) => {
    return new Date(b.updated_at).getTime() - new Date(a.updated_at).getTime()
  })

  return list.map((p) => ({
    id: p.id,
    label: p.name,
    description: p.description || undefined,
    icon: p.icon || undefined,
    initials: getInitials(p.name),
    role: p.role || undefined,
    owner: p.owner || undefined,
    updatedAt: p.updated_at,
  }))
})

const standaloneModules: StandaloneModule[] = [
  {
    id: 'movie-script',
    label: 'Movie Script Evaluator',
    description:
      'Evaluate movie scripts through LLMs based on available assets for virtual production.',
    icon: 'i-lucide-film',
    to: '/movie-script-evaluator',
  },
]

const getProjectMenuItems = (projectId: number, role: ProjectRole): DropdownMenuItem[][] => [
  [
    {
      label: 'Edit',
      icon: 'i-lucide-pencil',
      onSelect: () => router.push(`/settings?id=${projectId}`),
      disabled: role == 'guest' || undefined,
    },
    {
      label: 'Duplicate',
      icon: 'i-lucide-copy',
      onSelect: () => router.push(`/create?duplicate=${projectId}`),
      disabled: true,
    },
  ],
  [
    {
      label: 'Delete',
      icon: 'i-lucide-trash',
      color: 'error' as const,
      onSelect: async () => {
        if (confirm('Are you sure you want to delete this project?')) {
          await deleteProject(projectId)
        }
      },
      disabled: role !== 'owner',
    },
  ],
]

// Ignore clicks that originated on the project's dropdown menu trigger.
const handleProjectClick = async (projectId: number, event?: MouseEvent) => {
  if (event?.target && (event.target as HTMLElement).closest('.project-menu-button')) return
  await switchProject(projectId)
}

async function handleSuccessfulProjectImport() {
  open.value = false
  await fetchProjects()
}
</script>

<template>
  <div class="max-w-7xl mx-auto space-y-12">
    <!-- Header -->
    <div
      class="flex flex-col md:flex-row md:items-end justify-between gap-4 border-b border-gray-200 dark:border-gray-800 pb-6"
    >
      <div class="space-y-1">
        <h1 class="text-3xl font-bold tracking-tight text-gray-900 dark:text-white">Projects</h1>
        <p class="text-gray-500 dark:text-gray-400">
          Welcome back, {{ username }}. Select a project to continue.
        </p>
      </div>

      <div class="flex gap-3">
        <UModal
          v-model:open="open"
          title="Import Project"
          description="Drag and drop a json file or search in file browser."
        >
          <UButton label="Import Project" icon="i-lucide-import" color="primary" size="md" />

          <template #body>
            <ProjectImporter @submit-success="handleSuccessfulProjectImport" />
          </template>
        </UModal>

        <UButton
          label="New Project"
          icon="i-lucide-plus"
          color="primary"
          size="md"
          @click="router.push('/create')"
        />
      </div>
    </div>

    <!-- Projects -->
    <div class="space-y-6">
      <div
        v-if="projectCards.length === 0"
        class="flex flex-col items-center justify-center gap-4 py-20 text-center border-2 border-dashed border-gray-200 dark:border-gray-800 rounded-xl"
      >
        <div class="p-3 bg-gray-50 dark:bg-gray-800 rounded-full">
          <UIcon name="i-lucide-folder-open" class="size-8 text-gray-400" />
        </div>
        <div class="max-w-md space-y-1">
          <h3 class="font-semibold text-gray-900 dark:text-white">No projects yet</h3>
          <p class="text-sm text-gray-500 dark:text-gray-400">
            Create your first project to get started with pix:e's player experience tools.
          </p>
        </div>

        <UButton
          label="Create Project"
          icon="i-lucide-plus"
          color="primary"
          variant="solid"
          @click="router.push('/create')"
        />
      </div>

      <div v-else class="project-grid">
        <div class="project-grid-header">
          <span></span>
          <span></span>
          <span></span>
          <span>role</span>
          <span>owner</span>
          <span>updated</span>
          <span></span>
        </div>

        <LandingProjectCard
          v-for="project in projectCards"
          :id="project.id"
          :key="project.id"
          :label="project.label"
          :description="project.description"
          :icon="project.icon"
          :initials="project.initials"
          :role="project.role"
          :owner="project.owner"
          :updated-at="project.updatedAt"
          :menu-items="getProjectMenuItems(project.id, project.role)"
          @click="handleProjectClick(project.id, $event)"
        />
      </div>
    </div>

    <!-- Standalone modules -->
    <div class="space-y-6 pt-2">
      <div class="flex items-center gap-3">
        <div class="h-6 w-1 rounded-full bg-secondary-500" />
        <div>
          <h2 class="text-xl font-bold text-gray-900 dark:text-gray-100">Additional Modules</h2>
          <p class="text-sm text-gray-500 dark:text-gray-400">
            Standalone tools that work independently from your projects
          </p>
        </div>
      </div>

      <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6">
        <LandingStandaloneModuleCard
          v-for="module in standaloneModules"
          :key="module.id"
          :icon="module.icon"
          :label="module.label"
          :description="module.description"
          :to="module.to"
        />
      </div>
    </div>
  </div>
</template>
