<template>
  <div class="card flex flex-col justify-between h-full min-h-[250px] group">
    <button
      @click="$emit('view-details', job)"
      class="w-full h-full text-left focus:outline-none"
    >
      <div>
        <h2
          class="text-lg font-semibold text-gray-700 dark:text-white mb-1 font-display tracking-tight"
        >
          {{ job.title }}
        </h2>
        <p class="text-sm text-gray-500 dark:text-gray-400 mb-1 font-medium">
          {{ job.company }}
        </p>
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
        <IconChevronRight
          class="w-4 h-4 text-gray-400 ml-auto opacity-0 group-hover:opacity-100 transition-opacity"
        />
      </div>
    </button>
  </div>
</template>

<script>
import { IconChevronRight } from '@tabler/icons-vue';
import { formatSalary } from '@/utils/formatters';

export default {
  name: 'JobCard',
  components: {
    IconChevronRight,
  },
  props: {
    job: {
      type: Object,
      required: true,
    },
  },
  emits: ['view-details'],
  methods: {
    formatSalary,
  },
};
</script>
