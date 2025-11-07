<template>
  <div
    class="bg-white dark:bg-gray-800 rounded-xl shadow-sm border border-gray-200 dark:border-gray-700 p-8"
  >
    <div class="flex items-center justify-between mb-6">
      <h2 class="text-2xl font-semibold text-gray-900 dark:text-white">
        Job Description
      </h2>
      <button
        @click="copyDescription"
        class="btn-secondary text-sm flex items-center space-x-1 relative z-10"
      >
        <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8 16H6a2 2 0 01-2-2V6a2 2 0 012-2h8a2 2 0 012 2v2m-6 12h8a2 2 0 002-2v-8a2 2 0 00-2-2h-8a2 2 0 00-2 2v8a2 2 0 002 2z" />
        </svg>
        <span>Copy</span>
      </button>
    </div>
    <pre
      class="whitespace-pre-wrap font-sans text-gray-700 dark:text-gray-300 leading-relaxed"
      >{{ jobDescription }}</pre
    >
  </div>
</template>

<script>
export default {
  name: 'JobDescriptionPanel',
  props: {
    jobDescription: { type: String, required: true },
  },
  emits: ['copy-description'],
  methods: {
    copyDescription() {
      this.$emit('copy-description');
    },
  },
};
</script>
