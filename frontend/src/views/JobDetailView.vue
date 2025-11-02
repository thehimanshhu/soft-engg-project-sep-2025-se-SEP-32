<template>
  <div class="bg-background-light dark:bg-background-dark min-h-screen">
    <div
      v-if="authStore.isLoggedIn"
      class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pt-5 pb-8"
    >
      <!-- Back Button -->
      <button
        @click="$router.push('/jobs')"
        class="btn-secondary mb-8 flex items-center"
      >
        <svg
          class="w-4 h-4 mr-2"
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
        Back
      </button>

      <!-- Job Details Card -->
      <div class="card">
        <!-- Job Header -->
        <div class="mb-8">
          <div
            class="flex flex-col lg:flex-row lg:items-start lg:justify-between gap-6"
          >
            <div class="flex-1">
              <h1 class="heading-1 mb-6">
                {{ job.title }}
              </h1>
              <div class="text-sm text-gray-600 dark:text-gray-400 mb-4">
                <span>{{ job.location }}</span>
                <span class="mx-2 text-gray-400">•</span>
                <span>{{ formatSalary(job.salary) }}</span>
                <span class="mx-2 text-gray-400">•</span>
                <span class="capitalize">{{ job.jobType }}</span>
                <span class="mx-2 text-gray-400">•</span>
                <span>Posted {{ formatDate(job.postDate) }}</span>
                <span class="mx-2 text-gray-400">•</span>
                <span
                  :class="[
                    'font-semibold',
                    job.status === 'open'
                      ? 'text-green-600 dark:text-green-400'
                      : 'text-red-600 dark:text-red-400',
                  ]"
                >
                  {{ job.status }}
                </span>
              </div>
            </div>
          </div>
        </div>

        <hr class="border-gray-200 dark:border-gray-700 mb-8" />

        <!-- Job Description -->
        <div class="mb-8">
          <h2 class="heading-2 mb-6">Job Description</h2>
          <div class="prose dark:prose-invert max-w-none">
            <p
              class="text-gray-700 dark:text-gray-300 leading-relaxed whitespace-pre-line"
            >
              {{ job.description }}
            </p>
          </div>
        </div>

        <hr class="border-gray-200 dark:border-gray-700 mb-8" />

        <!-- Requirements -->
        <div>
          <h2 class="heading-2 mb-6">Requirements</h2>
          <ul
            class="list-disc list-inside space-y-2 text-gray-700 dark:text-gray-300"
          >
            <li v-for="req in job.requirements" :key="req">{{ req }}</li>
          </ul>
        </div>
      </div>

      <!-- Action Buttons -->
      <div class="flex justify-start gap-3 mt-6">
        <button
          v-if="!authStore.isHR"
          @click="applyToJob(job)"
          :disabled="isApplied(job.id)"
          class="btn-primary disabled:opacity-50 disabled:cursor-not-allowed"
        >
          {{ isApplied(job.id) ? 'Already Applied' : 'Apply Now' }}
        </button>
        <button
          v-if="authStore.isHR"
          @click="editJob(job)"
          class="btn-secondary"
        >
          Edit Job
        </button>
        <button
          v-if="authStore.isHR"
          @click="deleteJob(job.id)"
          class="btn-secondary text-red-600 hover:text-red-700 dark:text-red-400 dark:hover:text-red-300"
        >
          Delete Job
        </button>
      </div>
    </div>
  </div>
</template>

<script>
import { useApplicationStore } from '../stores/applicationStore';
import { useAuthStore } from '../stores/authStore';
import { formatSalary, formatDate } from '@/utils/formatters';
import jobsData from '@/assets/jobs.json';

export default {
  name: 'JobDetailView',
  beforeRouteEnter(to, from, next) {
    const authStore = useAuthStore();
    if (!authStore.isLoggedIn) {
      next('/login');
    } else {
      next();
    }
  },
  computed: {
    authStore() {
      return useAuthStore();
    },
    job() {
      const jobId = parseInt(this.$route.params.id);
      return jobsData.find((job) => job.id === jobId);
    },
    isApplied() {
      return (jobId) => {
        const applicationStore = useApplicationStore();
        return applicationStore.isApplied(jobId);
      };
    },
  },
  methods: {
    applyToJob(job) {
      const authStore = useAuthStore();
      if (!authStore.isLoggedIn) {
        this.$router.push('/login');
        return;
      }
      if (!authStore.hasProfile) {
        this.$router.push('/profile-setup');
        return;
      }
      const applicationStore = useApplicationStore();
      applicationStore.addApplication(job);
      // Could add a toast notification here
    },
    editJob() {
      // Stub for editing
      alert('Edit functionality coming soon!');
    },
    deleteJob() {
      if (confirm('Are you sure you want to delete this job?')) {
        // Stub for deletion
        alert('Delete functionality coming soon!');
      }
    },
    formatSalary,
    formatDate,
  },
};
</script>
