<template>
  <div
    class="fixed inset-0 bg-black bg-opacity-50 z-50 flex items-center justify-center p-4"
  >
    <div
      class="bg-white dark:bg-gray-800 rounded-xl shadow-2xl max-w-4xl w-full max-h-[90vh] overflow-y-auto"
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
              Interview Details
            </h2>
            <p class="text-sm text-gray-600 dark:text-gray-400">
              {{ interview.name }} • {{ formatDate(interview.date) }} at {{ interview.time }}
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
        <!-- Interview Status -->
        <div class="mb-6">
          <div class="flex items-center justify-between">
            <h3 class="text-lg font-medium text-gray-900 dark:text-white">Status</h3>
            <span
              :class="[
                'inline-flex px-2 py-1 text-xs font-medium rounded-full',
                interview.status === 'Done'
                  ? 'bg-green-100 text-green-800 dark:bg-green-900 dark:text-green-200'
                  : 'bg-yellow-100 text-yellow-800 dark:bg-yellow-900 dark:text-yellow-200',
              ]"
            >
              {{ interview.status }}
            </span>
          </div>
        </div>

        <!-- Candidate Info -->
        <div class="mb-6">
          <h4 class="text-xl font-semibold text-gray-900 dark:text-white mb-4">
            Candidate Information
          </h4>
          <div
            class="bg-gray-50 dark:bg-gray-900 rounded-lg p-4 border border-gray-200 dark:border-gray-700"
          >
            <div class="grid grid-cols-1 md:grid-cols-2 gap-4 mb-4">
              <div>
                <p class="text-sm text-gray-600 dark:text-gray-400">Full Name</p>
                <p class="font-medium text-gray-900 dark:text-white">{{ candidateInfo.fullName }}</p>
              </div>
              <div>
                <p class="text-sm text-gray-600 dark:text-gray-400">Email</p>
                <p class="font-medium text-gray-900 dark:text-white">{{ candidateInfo.email }}</p>
              </div>
              <div>
                <p class="text-sm text-gray-600 dark:text-gray-400">Phone</p>
                <p class="font-medium text-gray-900 dark:text-white">{{ candidateInfo.phone }}</p>
              </div>
              <div>
                <p class="text-sm text-gray-600 dark:text-gray-400">Location</p>
                <p class="font-medium text-gray-900 dark:text-white">{{ candidateInfo.location }}</p>
              </div>
            </div>
            <div>
              <p class="text-sm text-gray-600 dark:text-gray-400 mb-1">Summary</p>
              <p class="text-gray-700 dark:text-gray-300">{{ candidateInfo.summary }}</p>
            </div>
          </div>
        </div>

        <!-- Interview Notes -->
        <div>
          <h4 class="text-xl font-semibold text-gray-900 dark:text-white mb-4">
            Interview Notes
          </h4>
          <div
            class="bg-gray-50 dark:bg-gray-900 rounded-lg p-4 border border-gray-200 dark:border-gray-700"
          >
            <p class="text-gray-700 dark:text-gray-300">
              {{ interview.notes }}
            </p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { formatDate } from '@/utils/formatters';

export default {
  name: 'InterviewModal',
  props: {
    interview: { type: Object, required: true },
    candidateInfo: { type: Object, required: true },
  },
  emits: ['close'],
  methods: {
    formatDate,
  },
};
</script>
