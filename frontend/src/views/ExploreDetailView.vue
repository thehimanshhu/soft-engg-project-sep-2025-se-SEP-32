<template>
  <div
    class="bg-background-light dark:bg-background-dark min-h-screen"
    :class="{ 'pt-12': !authStore.isLoggedIn }"
  >
    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pt-6 pb-12">


      <!-- Error State -->
      <div v-if="error" class="flex items-center justify-center h-96">
        <div class="text-center">
          <p class="text-red-600 dark:text-red-400">{{ error }}</p>
          <button @click="goBack" class="btn-secondary mt-4">Go Back</button>
        </div>
      </div>

      <!-- Content -->
      <template v-else-if="jobData">
      <!-- Back Button -->
      <button @click="goBack" class="btn-secondary mb-6 flex items-center">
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

      <!-- Job Details -->
      <div>
        <div
          class="flex flex-col lg:flex-row lg:items-start lg:justify-between gap-4 mb-6"
        >
          <div class="flex-1">
            <h1 class="heading-1 mb-3">{{ job.title }}</h1>

            <div
              class="flex flex-wrap gap-2 text-sm text-gray-700 dark:text-gray-300"
            >
              <span
                class="px-2 py-0.5 rounded-md bg-gray-100 dark:bg-gray-800/70"
              >
                {{ job.location }}
              </span>
              <span
                class="px-2 py-0.5 rounded-md bg-gray-100 dark:bg-gray-800/70"
              >
                {{ formatSalary(job.salary) }}
              </span>
              <span
                class="px-2 py-0.5 rounded-md bg-gray-100 dark:bg-gray-800/70 capitalize"
              >
                {{ job.jobType }}
              </span>
              <span
                class="px-2 py-0.5 rounded-md bg-gray-100 dark:bg-gray-800/70"
              >
                Posted {{ formatDate(job.postDate) }}
              </span>
              <span
                class="px-2 py-0.5 rounded-md font-medium"
                :class="
                  job.status === 'open'
                    ? 'bg-emerald-50 text-emerald-700 dark:bg-emerald-900/40 dark:text-emerald-300'
                    : 'bg-rose-50 text-rose-700 dark:bg-rose-900/40 dark:text-rose-300'
                "
              >
                {{ job.status }}
              </span>
            </div>
          </div>
        </div>

        <!-- <hr class="border-gray-200 dark:border-gray-700 mb-8" /> -->

        <!-- Job Description -->
        <section class="mb-8">
          <h2 class="heading-2 mb-3">Job Description</h2>
          <p
            class="text-gray-700 dark:text-gray-300 leading-relaxed whitespace-pre-line"
          >
            {{ job.description }}
          </p>
        </section>

        <!-- <hr class="border-gray-200 dark:border-gray-700 mb-8" /> -->

        <!-- Requirements -->
        <section>
          <h2 class="heading-2 mb-3">Requirements</h2>
          <ul
            class="list-disc list-inside space-y-1.5 text-gray-700 dark:text-gray-300"
          >
            <li v-for="req in job.requirements" :key="req">{{ req }}</li>
          </ul>
        </section>

        <!-- Actions -->
        <div class="flex gap-3 mt-10">
          <button
            v-if="!authStore.isHR"
            @click="startInterview(job)"
            :disabled="isInterviewed(job.id) || job.status === 'closed'"
            class="btn-primary disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {{
              job.status === 'closed'
                ? 'Job Closed'
                : !authStore.isLoggedIn
                ? 'Login to apply'
                : !authStore.hasProfile
                ? 'Complete Profile to apply'
                : isInterviewed(job.id)
                ? 'Interview Completed'
                : 'Apply'
            }}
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
      </template>
    </div>
  </div>
</template>

<script>
import { toast } from 'vue-sonner';
import { useApplicationStore } from '../stores/applicationStore';
import { useAuthStore } from '../stores/authStore';
import { useConfirmationModalStore } from '../stores/confirmationModalStore';
import { formatSalary, formatDate } from '@/utils/formatters';
import apiClient from '../services/api';
import { useLoadingStore } from '../stores/loadingStore';

export default {
  name: 'JobDetailView',
  data() {
    return {
      jobData: null,
      error: null,
    };
  },
  mounted() {
    this.fetchJobDetails();
  },
  computed: {
    authStore() {
      return useAuthStore();
    },
    confirmationModalStore() {
      return useConfirmationModalStore();
    },
    job() {
      return this.jobData;
    },
    isApplied() {
      return (jobId) => {
        const applicationStore = useApplicationStore();
        return applicationStore.isApplied(jobId);
      };
    },
    isInterviewed() {
      return (jobId) => {
        const applicationStore = useApplicationStore();
        return applicationStore.applications.some(
          (app) =>
            app.job.id === jobId &&
            (app.status === 'Accepted' || app.status === 'Rejected')
        );
      };
    },
  },
  methods: {
    async fetchJobDetails() {
      const loadingStore = useLoadingStore();
      try {
        loadingStore.startLoading();
        const jobId = this.$route.params.id;
        const response = await apiClient.get(`/api/job-descriptions/${jobId}`);
        const job = response.data.job_description;
        this.jobData = {
           id: job.id,
           title: job.title,
           description: job.description,
           location: job.location,
           jobType: job.employment_type,
           status: job.status.toLowerCase(),
           salary: job.salary_range,
           postDate: job.created_at,
           requirements: job.required_skills ? job.required_skills.split(',').map(s => s.trim()) : [],
         };
      } catch (error) {
        console.error('Error fetching job details:', error);
        this.error = 'Failed to load job details';
        toast.error('Failed to load job details');
      } finally {
        loadingStore.stopLoading();
      }
    },
    startInterview(job) {
      const authStore = useAuthStore();
      if (job.status === 'closed') return;
      if (!authStore.isLoggedIn) return this.$router.push('/login');
      if (!authStore.hasProfile)
        return this.$router.push({
          path: '/profile-setup',
          query: { redirect: this.$route.fullPath },
        });
      const appStore = useApplicationStore();
      if (!appStore.isApplied(job.id)) {
        appStore.addApplication(job);
      }
      // Redirect to job detail page after applying
      this.$router.push(`/jobs/${job.id}`);
    },
    goBack() {
      const backRoute = this.$route.path.startsWith('/explore')
        ? '/explore'
        : '/jobs';
      this.$router.push(backRoute);
    },
    editJob() {
      toast.info('Edit functionality coming soon!');
    },
    deleteJob(jobId) {
      this.confirmationModalStore.open({
        title: 'Delete job posting?',
        description: `"${this.job.title}" will be permanently deleted. This cannot be undone.`,
        confirmLabel: 'Delete',
        cancelLabel: 'Cancel',
        isDestructive: true,
        onConfirm: () => this.executeDelete(jobId),
      });
    },
    executeDelete() {
      toast.success('Job deleted successfully');
      this.goBack();
    },
    formatSalary,
    formatDate,
  },
};
</script>
