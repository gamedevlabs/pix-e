<script setup lang="ts">
const emit = defineEmits<{
  (e: 'click', event: MouseEvent): void
}>()
</script>

<!--
unused, was refactored out of LandingProjectCard
TODO: check if somebody wants to keep it for something, if not: throw away
 
-->

<template>
  <UCard
    class="group h-full min-h-45 flex flex-col items-center justify-center border border-dashed border-gray-300 dark:border-gray-700 hover:border-primary-500 hover:bg-primary-50/50 dark:hover:bg-primary-950/10 transition-all duration-200 cursor-pointer shadow-sm rounded-xl"
    role="button"
    tabindex="0"
    :ui="{ body: 'flex-1 flex flex-col items-center justify-center p-6 gap-2' }"
    @click="emit('click', $event)"
    @keydown.enter="emit('click', $event as unknown as MouseEvent)"
  >
    <div
      class="rounded-full bg-gray-100 dark:bg-gray-800 group-hover:bg-primary-100 dark:group-hover:bg-primary-900/30 p-4 transition-colors duration-200"
    >
      <UIcon
        name="i-lucide-plus"
        class="size-6 text-gray-400 group-hover:text-primary-600 dark:text-gray-500 dark:group-hover:text-primary-400"
      />
    </div>
    <p
      class="text-sm font-medium text-gray-500 group-hover:text-primary-600 dark:text-gray-400 dark:group-hover:text-primary-400 transition-colors"
    >
      Create Project
    </p>
  </UCard>
</template>