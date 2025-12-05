<template>
   <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3 sm:gap-4 lg:gap-6">
     <div
       v-for="interview in interviews"
       :key="interview.id"
       class="bg-white dark:bg-gray-800 rounded-lg sm:rounded-xl shadow-sm border border-gray-200 dark:border-gray-700 p-3 sm:p-5"
     >
       <h3 class="text-base sm:text-lg font-medium text-gray-900 dark:text-white mb-2">
         {{ interview.name }}
       </h3>
       <p class="text-xs sm:text-sm text-gray-600 dark:text-gray-400">
         Date: {{ formatDate(interview.date) }}
       </p>
       <p class="text-xs sm:text-sm text-gray-600 dark:text-gray-400">
         Time: {{ interview.time }}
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
         <button
           class="flex-1 px-2 sm:px-3 py-1.5 text-xs sm:text-sm border border-gray-300 dark:border-gray-600 rounded-lg text-gray-700 dark:text-gray-300 hover:bg-gray-50 dark:hover:bg-gray-700 transition-colors"
         >
           Join Meet
         </button>
         <button
           @click="$emit('view-interview', interview)"
           class="flex-1 px-2 sm:px-3 py-1.5 text-xs sm:text-sm border border-gray-300 dark:border-gray-600 rounded-lg text-gray-700 dark:text-gray-300 hover:bg-gray-50 dark:hover:bg-gray-700 transition-colors"
         >
           View
         </button>
       </div>
     </div>
   </div>
 </template>

<script>
import { formatDate } from '@/utils/formatters';

export default {
  name: 'InterviewsPanel',
  props: {
    interviews: { type: Array, required: true },
  },
  emits: ['view-interview'],
  methods: {
    formatDate,
  },
};
</script>
