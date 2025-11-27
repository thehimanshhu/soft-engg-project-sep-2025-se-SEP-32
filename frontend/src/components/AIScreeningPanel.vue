<template>
  <div class="space-y-8">
    <!-- AI Interview Summaries -->
    <div>
      <h2 class="text-2xl font-semibold text-gray-900 dark:text-white mb-4">
        AI Interview Summaries
      </h2>
      <div class="space-y-4">
        <div
          v-for="summary in aiSummaries"
          :key="summary.id"
          class="bg-white dark:bg-gray-800 rounded-lg shadow-sm border border-gray-200 dark:border-gray-700 p-5"
        >
          <div class="flex items-start justify-between mb-2">
            <h3 class="text-lg font-medium text-gray-900 dark:text-white">
              {{ summary.name }} —
              <span
                :class="
                  summary.match >= 90
                    ? 'text-emerald-600'
                    : 'text-amber-600'
                "
                >{{ summary.match }}% Match</span
              >
            </h3>
            <button
              @click="$emit('view-ai-summary', summary)"
              class="btn-secondary text-xs px-3 py-1"
            >
              Details
            </button>
          </div>
          <p class="text-sm text-gray-700 dark:text-gray-300 mb-1">
            <strong>Strengths:</strong> {{ summary.strengths }}
          </p>
          <p class="text-sm text-gray-700 dark:text-gray-300">
            <strong>AI Feedback:</strong> {{ summary.feedback }}
          </p>
        </div>
      </div>
    </div>

    <!-- Schedule AI Interview -->
    <div
      class="bg-white dark:bg-gray-800 rounded-lg shadow-sm border border-gray-200 dark:border-gray-700 p-6"
    >
      <h2 class="text-2xl font-semibold text-gray-900 dark:text-white mb-4">
        Schedule AI Interview
      </h2>
      <div class="grid grid-cols-1 md:grid-cols-4 gap-4 items-end">
        <div>
          <label
            class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1"
            >Filter by AI Match Score (%)</label
          >
          <input
          :value="aiFilter.score"
          @input="$emit('update-ai-filter', { ...aiFilter, score: Number($event.target.value) })"
          type="number"
          min="0"
          max="100"
            class="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:ring-primary focus:border-primary"
                      />
        </div>
        <div>
          <label
            class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1"
            >Select Date</label
          >
          <input
            :value="aiFilter.date"
            @input="$emit('update-ai-filter', { ...aiFilter, date: $event.target.value })"
            type="date"
            class="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:ring-primary focus:border-primary"
          />
        </div>
        <div>
          <label
            class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1"
            >Select Time</label
          >
          <input
            :value="aiFilter.time"
            @input="$emit('update-ai-filter', { ...aiFilter, time: $event.target.value })"
            type="time"
            class="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:ring-primary focus:border-primary"
          />
        </div>
        <div>
          <button
            @click="scheduleInterview"
            class="w-full px-4 py-2 bg-primary text-white rounded-lg hover:bg-primary/90 transition-colors font-medium"
          >
            Schedule Interview
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'AIScreeningPanel',
  props: {
    aiSummaries: { type: Array, required: true },
    aiFilter: { type: Object, required: true },
  },
  emits: ['view-ai-summary', 'schedule-ai-interview', 'update-ai-filter'],
  methods: {
    scheduleInterview() {
      this.$emit('schedule-ai-interview');
    },
  },
};
</script>
