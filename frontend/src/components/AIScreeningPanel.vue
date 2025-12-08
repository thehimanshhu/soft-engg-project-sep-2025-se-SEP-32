<template>
  <div>
    <!-- Empty State -->
    <div v-if="aiSummaries.length === 0" class="text-center py-16">
      <IconClipboardCheck
        class="mx-auto h-12 w-12 text-gray-400 dark:text-gray-600 mb-4"
      />
      <h3 class="text-lg font-medium text-gray-900 dark:text-white mb-2">
        No AI Screening Results Yet
      </h3>
      <p class="text-sm text-gray-600 dark:text-gray-400 mb-6">
        Schedule an AI screening to automatically evaluate candidates based on job requirements.
      </p>
      <button
        @click="$emit('open-schedule-modal')"
        class="btn-primary"
      >
        Schedule
      </button>
    </div>

    <!-- AI Interview Summaries -->
    <div v-else class="space-y-4">
      <div class="flex items-center justify-between mb-4">
        <h2 class="text-lg font-semibold text-gray-900 dark:text-white">
          AI Screening Results
        </h2>
        <button
          @click="$emit('open-schedule-modal')"
          class="btn-secondary text-xs px-3 py-1.5"
        >
          Schedule More
        </button>
      </div>
      <div class="space-y-3">
        <div
          v-for="summary in aiSummaries"
          :key="summary.id"
          class="bg-white dark:bg-gray-800 rounded-lg shadow-sm border border-gray-200 dark:border-gray-700 p-4 hover:shadow-md transition-shadow"
        >
          <div class="flex items-start justify-between gap-4">
            <div class="flex-1">
              <div class="flex items-center gap-2 mb-2">
                <h3 class="font-medium text-gray-900 dark:text-white">
                  {{ summary.name }}
                </h3>
                <span
                  class="px-2 py-1 rounded-full text-xs font-medium"
                  :class="
                    summary.match >= 90
                      ? 'bg-emerald-100 dark:bg-emerald-900/30 text-emerald-600 dark:text-emerald-400'
                      : 'bg-amber-100 dark:bg-amber-900/30 text-amber-600 dark:text-amber-400'
                  "
                >
                  {{ summary.match }}% Match
                </span>
              </div>
              <p class="text-xs text-gray-600 dark:text-gray-400 mb-1">
                {{ summary.strengths }}
              </p>
              <p class="text-xs text-gray-600 dark:text-gray-400">
                {{ summary.feedback }}
              </p>
            </div>
            <button
              @click="$emit('view-ai-summary', summary)"
              class="btn-secondary text-xs px-3 py-1.5 whitespace-nowrap"
            >
              Details
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { IconClipboardCheck } from '@tabler/icons-vue';

export default {
  name: 'AIScreeningPanel',
  components: {
    IconClipboardCheck,
  },
  props: {
    aiSummaries: { type: Array, required: true },
    aiFilter: { type: Object, required: true },
  },
  emits: ['view-ai-summary', 'schedule-ai-interview', 'update-ai-filter', 'open-schedule-modal'],
};
</script>
