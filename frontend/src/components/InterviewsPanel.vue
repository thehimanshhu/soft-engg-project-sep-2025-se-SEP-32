<template>
  <div>
    <!-- Empty State -->
    <div v-if="interviews.length === 0" class="text-center py-12">
      <IconVideo class="mx-auto h-12 w-12 text-gray-400 dark:text-gray-600" />
      <h3 class="mt-2 text-sm font-medium text-gray-900 dark:text-white">
        No interviews scheduled
      </h3>
      <p class="mt-1 text-sm text-gray-500 dark:text-gray-400">
        Schedule an AI interview or start conducting interviews with candidates.
      </p>
    </div>

    <!-- Interviews Grid -->
    <div v-else class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3 sm:gap-4 lg:gap-6">
      <div
        v-for="interview in interviews"
        :key="interview.id"
        class="bg-white dark:bg-gray-800 rounded-lg sm:rounded-xl shadow-sm border border-gray-200 dark:border-gray-700 p-3 sm:p-5"
      >
        <h3 class="text-base sm:text-lg font-medium text-gray-900 dark:text-white mb-2">
          {{ interview.name }}
        </h3>
        <p class="text-xs sm:text-sm text-gray-500 dark:text-gray-500 mb-1">
          {{ interview.applicant_email }}
        </p>
        <p class="text-xs sm:text-sm text-gray-600 dark:text-gray-400">
          Date: {{ formatDate(interview.start_time) }}
        </p>
        <p class="text-xs sm:text-sm text-gray-600 dark:text-gray-400">
          Time: {{ formatTime(interview.start_time) }}
        </p>
        <p class="text-xs sm:text-sm text-gray-600 dark:text-gray-400">
          Duration: {{ interview.duration_minutes }} min
        </p>
        <p
          class="text-xs sm:text-sm font-medium mt-2"
          :class="
            interview.status === 'Done'
              ? 'text-emerald-600'
              : 'text-amber-600'
          "
        >
          Status: {{ interview.status }}
        </p>
        <div class="flex gap-2 mt-3 sm:mt-4">
          <a
            v-if="interview.meet_link"
            :href="interview.meet_link"
            target="_blank"
            rel="noopener noreferrer"
            class="flex-1 px-2 sm:px-3 py-1.5 text-xs sm:text-sm border border-green-300 dark:border-green-600 rounded-lg text-green-700 dark:text-green-400 hover:bg-green-50 dark:hover:bg-green-900/20 transition-colors text-center"
          >
            Join Meet
          </a>
          <button
            v-else
            disabled
            class="flex-1 px-2 sm:px-3 py-1.5 text-xs sm:text-sm border border-gray-300 dark:border-gray-600 rounded-lg text-gray-400 dark:text-gray-600 cursor-not-allowed opacity-50"
          >
            Meet
          </button>
          <button
            @click="$emit('view-interview', interview)"
            class="flex-1 px-2 sm:px-3 py-1.5 text-xs sm:text-sm border border-gray-300 dark:border-gray-600 rounded-lg text-gray-700 dark:text-gray-300 hover:bg-gray-50 dark:hover:bg-gray-700 transition-colors"
          >
            Details
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { IconVideo } from '@tabler/icons-vue';
import { formatDate } from '@/utils/formatters';

export default {
  name: 'InterviewsPanel',
  components: {
    IconVideo,
  },
  props: {
    interviews: { type: Array, required: true },
  },
  emits: ['view-interview'],
  methods: {
    formatDate,
    formatTime(isoString) {
      if (!isoString) return '';
      const date = new Date(isoString);
      return date.toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit', hour12: false });
    },
  },
};
</script>
