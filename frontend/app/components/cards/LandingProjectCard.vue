<script setup lang="ts">
import type { DropdownMenuItem } from '@nuxt/ui'
import type { ProjectRole } from '~/utils/project'

interface Props {
  id: number
  label: string
  description?: string
  icon?: string
  initials?: string
  role?: ProjectRole
  owner?: string
  updatedAt?: string
  menuItems?: DropdownMenuItem[][]
}

const props = withDefaults(defineProps<Props>(), {
  description: undefined,
  icon: undefined,
  initials: undefined,
  role: undefined,
  owner: undefined,
  updatedAt: undefined,
  menuItems: () => [],
})

const emit = defineEmits<{
  (e: 'click', event: MouseEvent): void
}>()

const formatRelativeTime = (dateString: string): string => {
  const date = new Date(dateString)
  const now = new Date()
  const diffMs = now.getTime() - date.getTime()
  const diffMins = Math.floor(diffMs / 60000)
  const diffHours = Math.floor(diffMs / 3600000)
  const diffDays = Math.floor(diffMs / 86400000)

  if (diffMins < 1) return 'Just now'
  if (diffMins < 60) return `${diffMins}m ago`
  if (diffHours < 24) return `${diffHours}h ago`
  if (diffDays < 7) return `${diffDays}d ago`
  if (diffDays < 30) return `${Math.floor(diffDays / 7)}w ago`
  if (diffDays < 365) return `${Math.floor(diffDays / 30)}mo ago`
  return `${Math.floor(diffDays / 365)}y ago`
}
</script>

<template>
  <UContextMenu :items="props.menuItems">
    <div
      class="group project-grid-row border-t hover:border border-gray-200 dark:border-gray-800 hover:border-primary-300 dark:hover:border-primary-700/50 bg-white dark:bg-gray-900 hover:shadow-md hover:-translate-y-1 transition-all duration-200 cursor-pointer hover:rounded-xl overflow-hidden"
      role="button"
      tabindex="0"
      @click="emit('click', $event)"
      @keydown.enter="emit('click', $event as unknown as MouseEvent)"
    >
      <!-- Icon -->
      <div class="pr-4">
        <UAvatar
          v-if="props.icon"
          :src="props.icon"
          :alt="props.label"
          size="md"
          class="ring-1 ring-gray-200 dark:ring-gray-700 shrink-0"
        />
        <UAvatar
          v-else
          :alt="props.label"
          size="md"
          :text="props.initials || 'PR'"
          class="shrink-0 text-primary-700 bg-primary-100 dark:text-primary-200 dark:bg-primary-900/30 font-semibold ring-1 ring-primary-200 dark:ring-primary-900"
        />
      </div>

      <!-- name -->
      <h3 class="font-semibold text-base text-gray-900 dark:text-white truncate">
        {{ props.label }}
      </h3>

      <!-- Description body -->
      <div class="flex-1">
        <p
          v-if="props.description"
          class="text-sm text-gray-500 dark:text-gray-400 line-clamp-2 leading-relaxed"
        >
          {{ props.description }}
        </p>
        <p v-else class="text-sm text-gray-400 dark:text-gray-600 italic">No description</p>
      </div>

      <!-- role -->
      <div class="text-gray-400 pr-4">
        {{ props.role }}
      </div>

      <!-- owner -->
      <div class="text-xs text-gray-400 pr-4">{{ props.owner }}</div>

      <!-- updated-->
      <div class="text-xs text-gray-400 dark:text-gray-500">
        <span>{{ props.updatedAt ? formatRelativeTime(props.updatedAt) : '—' }}</span>
      </div>

      <!-- 3-dot dropdown (only visible on hover/focus to keep it clean) -->

      <UDropdownMenu :items="props.menuItems" class="project-menu-button">
        <UButton
          icon="i-lucide-more-vertical"
          color="neutral"
          variant="ghost"
          size="xs"
          class="opacity-0 group-hover:opacity-100 focus:opacity-100 transition-opacity text-gray-500"
          @click.stop
        />
      </UDropdownMenu>
    </div>
  </UContextMenu>
</template>
