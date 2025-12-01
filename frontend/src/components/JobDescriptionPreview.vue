<script setup>
defineProps({
  jd: {
    type: Object,
    required: true,
  },
});
</script>

<template>
  <div class="space-y-6">
    <!-- Title -->
    <div v-if="jd.title" class="border-b dark:border-gray-800 pb-4">
      <h2 class="text-2xl font-bold text-gray-900 dark:text-white">{{ jd.title }}</h2>
    </div>

    <!-- Overview -->
    <div v-if="jd.overview" class="space-y-2">
      <h3 class="font-semibold text-gray-700 dark:text-gray-300">Overview</h3>
      <p class="text-gray-600 dark:text-gray-400">{{ jd.overview }}</p>
    </div>

    <!-- Key Details Grid -->
    <div class="grid grid-cols-2 gap-4 md:grid-cols-4">
      <div v-if="jd.location" class="space-y-1">
        <p class="text-xs font-semibold text-gray-500 dark:text-gray-400 uppercase">Location</p>
        <p class="text-gray-900 dark:text-white">{{ jd.location }}</p>
      </div>
      <div v-if="jd.employment_type" class="space-y-1">
        <p class="text-xs font-semibold text-gray-500 dark:text-gray-400 uppercase">Type</p>
        <p class="text-gray-900 dark:text-white">{{ jd.employment_type }}</p>
      </div>
      <div v-if="jd.experience_years" class="space-y-1">
        <p class="text-xs font-semibold text-gray-500 dark:text-gray-400 uppercase">Experience</p>
        <p class="text-gray-900 dark:text-white">{{ jd.experience_years }}</p>
      </div>
      <div v-if="jd.salary_range" class="space-y-1">
        <p class="text-xs font-semibold text-gray-500 dark:text-gray-400 uppercase">Salary</p>
        <p class="text-gray-900 dark:text-white">{{ jd.salary_range }}</p>
      </div>
    </div>

    <!-- Responsibilities -->
    <div v-if="jd.responsibilities && jd.responsibilities.length" class="space-y-2">
      <h3 class="font-semibold text-gray-700 dark:text-gray-300">Responsibilities</h3>
      <ul class="list-disc list-inside space-y-1">
        <li v-for="(item, idx) in jd.responsibilities" :key="idx" class="text-gray-600 dark:text-gray-400">
          {{ item }}
        </li>
      </ul>
    </div>

    <!-- Core Qualifications -->
    <div v-if="jd.core_qualifications && jd.core_qualifications.length" class="space-y-2">
      <h3 class="font-semibold text-gray-700 dark:text-gray-300">Qualifications</h3>
      <ul class="list-disc list-inside space-y-1">
        <li v-for="(item, idx) in jd.core_qualifications" :key="idx" class="text-gray-600 dark:text-gray-400">
          {{ item }}
        </li>
      </ul>
    </div>

    <!-- Tech Stack -->
    <div v-if="jd.tech_stack && jd.tech_stack.length" class="space-y-2">
      <h3 class="font-semibold text-gray-700 dark:text-gray-300">Tech Stack</h3>
      <ul class="list-disc list-inside space-y-1">
        <li v-for="(item, idx) in jd.tech_stack" :key="idx" class="text-gray-600 dark:text-gray-400">
          {{ item }}
        </li>
      </ul>
    </div>

    <!-- Benefits -->
    <div v-if="jd.benefits && jd.benefits.length" class="space-y-2">
      <h3 class="font-semibold text-gray-700 dark:text-gray-300">Benefits</h3>
      <ul class="list-disc list-inside space-y-1">
        <li v-for="(item, idx) in jd.benefits" :key="idx" class="text-gray-600 dark:text-gray-400">
          {{ item }}
        </li>
      </ul>
    </div>

    <!-- Why Join -->
    <div v-if="jd.why_join" class="space-y-2">
      <h3 class="font-semibold text-gray-700 dark:text-gray-300">Why Join Us</h3>
      <p class="text-gray-600 dark:text-gray-400">{{ jd.why_join }}</p>
    </div>
  </div>
</template>
