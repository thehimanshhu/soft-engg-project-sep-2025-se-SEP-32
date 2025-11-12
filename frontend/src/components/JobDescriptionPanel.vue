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
        <IconCopy
          v-if="!isCopied"
          class="w-4 h-4 transition-all duration-200"
          :stroke-width="1.5"
        />
        <IconCheck
          v-else
          class="w-4 h-4 transition-all duration-200"
          :stroke-width="1.5"
        />
        <span>{{ isCopied ? 'Copied!' : 'Copy' }}</span>
      </button>
    </div>
    <pre
      class="whitespace-pre-wrap font-sans text-gray-700 dark:text-gray-300 leading-relaxed"
      >{{ jobDescription }}</pre
    >
  </div>
</template>

<script>
import { IconCopy, IconCheck } from '@tabler/icons-vue';

export default {
  name: 'JobDescriptionPanel',
  components: {
    IconCopy,
    IconCheck,
  },
  props: {
    jobDescription: { type: String, required: true },
  },
  emits: ['copy-description'],
  data() {
    return {
      isCopied: false,
    };
  },
  methods: {
    copyDescription() {
      this.$emit('copy-description');
      this.isCopied = true;
      setTimeout(() => {
        this.isCopied = false;
      }, 2000);
    },
  },
};
</script>
