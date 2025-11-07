<template>
  <div
    class="fixed inset-0 bg-black bg-opacity-50 z-50 flex items-center justify-center p-4"
  >
    <div
      class="bg-white dark:bg-gray-800 rounded-xl shadow-2xl max-w-2xl w-full max-h-[90vh] overflow-y-auto"
    >
      <div
        class="sticky top-0 bg-white dark:bg-gray-800 p-6 border-b border-gray-200 dark:border-gray-700 flex items-center justify-between"
      >
        <div class="flex items-center space-x-4">
          <button
            @click="$emit('close')"
            class="flex items-center text-gray-600 dark:text-gray-400 hover:text-gray-800 dark:hover:text-gray-200 transition-colors"
          >
            <svg
              class="w-5 h-5 mr-1"
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
            >
              <path
                stroke-linecap="round"
                stroke-linejoin="round"
                stroke-width="2"
                d="M15 19l-7-7 7-7"
              ></path>
            </svg>
            <span class="text-sm">Back</span>
          </button>
          <div>
            <h2 class="text-2xl font-semibold text-gray-900 dark:text-white">
              AI Interview Summary
            </h2>
            <p class="text-sm text-gray-600 dark:text-gray-400">
              {{ summary.name }} — Match Score: <span class="text-primary font-medium">{{ summary.match }}%</span>
            </p>
          </div>
        </div>
        <button
          @click="$emit('close')"
          class="text-gray-400 hover:text-gray-600 dark:text-gray-400 dark:hover:text-gray-200"
        >
          <svg
            class="w-6 h-6"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
          >
            <path
              stroke-linecap="round"
              stroke-linejoin="round"
              stroke-width="2"
              d="M6 18L18 6M6 6l12 12"
            />
          </svg>
        </button>
      </div>
      <div class="p-6">
        <div class="space-y-4">
          <div>
            <h3 class="text-lg font-medium text-gray-900 dark:text-white mb-2">
              Strengths
            </h3>
            <p class="text-gray-700 dark:text-gray-300">
              {{ summary.strengths }}
            </p>
          </div>
          <div>
            <h3 class="text-lg font-medium text-gray-900 dark:text-white mb-2">
              AI Feedback
            </h3>
            <p class="text-gray-700 dark:text-gray-300">
              {{ summary.feedback }}
            </p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'AISummaryModal',
  props: {
    summary: { type: Object, required: true },
  },
  emits: ['close'],
};
</script>
