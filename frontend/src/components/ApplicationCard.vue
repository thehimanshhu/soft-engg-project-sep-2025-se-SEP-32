<template>
  <div class="card flex flex-col justify-between h-full min-h-[200px] group">
    <div class="w-full h-full">
      <div>
        <h2
          class="text-lg font-semibold text-gray-700 dark:text-white mb-1 font-display tracking-tight"
        >
          {{ application.job.title }}
        </h2>
        <p class="text-sm text-gray-500 dark:text-gray-400 mb-1 font-medium">
          {{ application.job.location }}
        </p>
        <p class="text-xs text-gray-500 dark:text-gray-500 mb-4">
          Applied on {{ formatDate(application.appliedDate) }}
        </p>

        <p
          class="text-sm text-gray-700 dark:text-gray-300 leading-relaxed mb-6"
        >
          Status: {{ application.status }}
        </p>
      </div>

      <div
        class="flex items-center justify-between border-t border-gray-100 dark:border-gray-700 pt-4 mt-auto"
      >
        <slot name="actions"></slot>
        <IconChevronRight
          class="w-4 h-4 text-gray-400 opacity-0 group-hover:opacity-100 transition-opacity"
        />
      </div>
    </div>
  </div>
</template>

<script>
import { IconChevronRight } from '@tabler/icons-vue';

export default {
  name: 'ApplicationCard',
  components: {
    IconChevronRight,
  },
  props: {
    application: {
      type: Object,
      required: true,
    },
  },
  methods: {
    formatDate(dateString) {
      return new Date(dateString).toLocaleDateString();
    },
  },
};
</script>
