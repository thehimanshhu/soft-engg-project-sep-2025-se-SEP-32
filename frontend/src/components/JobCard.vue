<template>
  <div class="card flex flex-col justify-between h-full min-h-[250px] group relative overflow-hidden p-0">
    <button
      @click="$emit('view-details', job)"
      class="w-full flex-1 text-left focus:outline-none flex flex-col justify-between p-6"
    >
      <div>
        <h2
          class="text-lg font-semibold text-gray-700 dark:text-white mb-2 font-display tracking-tight"
        >
          {{ job.title }}
        </h2>
        <p class="text-xs text-gray-500 dark:text-gray-500 mb-4">
          {{ job.location }}
        </p>

        <p
          class="text-sm text-gray-700 dark:text-gray-300 leading-relaxed mb-6 line-clamp-3"
        >
          {{ job.description }}
        </p>
      </div>

      <div
        class="flex items-center border-t border-transparent dark:border-gray-700 pt-4 mt-auto"
      >
        <span class="text-sm text-gray-600 dark:text-gray-400 font-medium">
          {{ formatSalary(job.salary) }}
        </span>
        <div class="ml-auto">
          <div v-if="!isApplied" class="w-4 h-4 text-gray-400 opacity-0 group-hover:opacity-100 transition-opacity">
            <IconChevronRight class="w-4 h-4" />
          </div>
          <div v-else class="flex items-center gap-1.5 px-3 py-1.5 bg-black dark:bg-gray-900 text-white text-xs font-mono font-semibold rounded-full uppercase">
            <IconCheck class="w-3.5 h-3.5" :stroke-width="2.5" />
            Applied
          </div>
        </div>
      </div>
    </button>
  </div>
</template>

<script>
import { IconChevronRight, IconCheck } from '@tabler/icons-vue';
import { formatSalary } from '@/utils/formatters';

export default {
  name: 'JobCard',
  components: {
    IconChevronRight,
    IconCheck,
  },
  props: {
    job: {
      type: Object,
      required: true,
    },
    isApplied: {
      type: Boolean,
      default: false,
    },
  },
  emits: ['view-details'],
  methods: {
    formatSalary,
  },
};
</script>
