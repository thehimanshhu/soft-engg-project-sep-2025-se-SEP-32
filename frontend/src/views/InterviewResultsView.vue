<template>
  <div
    class="bg-background-light dark:bg-background-dark min-h-screen flex items-center justify-center px-4 sm:px-6 lg:px-8 py-12"
  >
    <div class="max-w-3xl w-full bg-white/70 dark:bg-gray-900/40 rounded-2xl">
      <!-- Header -->
      <header class="mb-10 text-center">
        <div class="flex justify-center mb-4">
          <div class="w-16 h-16 bg-amber-100 dark:bg-amber-900/30 rounded-full flex items-center justify-center">
            <svg class="w-9 h-9 text-amber-600 dark:text-amber-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
            </svg>
          </div>
        </div>
        <h1 class="text-3xl font-semibold text-gray-900 dark:text-white tracking-tight mb-3">
          Interview Complete
        </h1>
        <p class="text-lg text-gray-700 dark:text-gray-300 leading-relaxed mb-2">
          Thank you for participating in the AI screening interview.
        </p>
        <p class="text-base text-gray-600 dark:text-gray-400 leading-relaxed">
          Your responses have been carefully reviewed by our AI system. We’ve evaluated your qualifications, experience, and fit for the role.
        </p>
      </header>

      <!-- Status (ORANGE THEME) -->
      <section class="mb-10">
        <h2 class="text-sm uppercase font-semibold text-gray-500 tracking-wider mb-3">
          Application Status
        </h2>

        <div class="flex items-start gap-4 border-3 border-amber-500 bg-amber-50/70 dark:bg-amber-900/20 p-6 rounded-xl">
          <div>
            <p class="text-xl font-medium text-gray-900 dark:text-white mb-2">
              Your interview has been successfully completed
            </p>
            <span class="inline-flex items-center gap-1.5 px-2 py-0.5 text-xs font-medium text-amber-700 bg-amber-100 dark:bg-amber-800/40 dark:text-amber-300 rounded-md mb-4">
              <ClockIcon class="w-3.5 h-3.5" /> Under Review
            </span>
            <p class="text-base text-gray-700 dark:text-gray-300 leading-relaxed mb-3">
              <strong>Current Status:</strong> <span class="font-semibold text-amber-700">Pending HR Review</span>
            </p>
            <p class="text-base text-gray-700 dark:text-gray-300 leading-relaxed mb-3">
              Our HR team will contact you within the next <strong>3–5 business days</strong> with details about next steps.
            </p>
            <p class="text-base text-gray-600 dark:text-gray-400 leading-relaxed">
              Meanwhile, make sure your contact info is up to date in your profile, and feel free to reach out if you have questions.
            </p>
          </div>
        </div>
      </section>

      <!-- Summary -->
      <section class="mb-10">
        <h2 class="text-sm uppercase font-semibold text-gray-500 tracking-wider mb-3">
          Interview Summary
        </h2>
        <div class="bg-white dark:bg-gray-800/50 rounded-xl p-6 border border-gray-100 dark:border-gray-700/30">
          <p class="text-base text-gray-700 dark:text-gray-300 mb-4 leading-relaxed">
            Your interview covered background, experience, problem-solving, and career goals. The AI evaluated your responses relative to company values and job requirements.
          </p>
          <p class="text-base text-gray-700 dark:text-gray-300 leading-relaxed">
            To review your responses or prepare for future interviews, consider updating your profile with more details about your projects and achievements.
          </p>
        </div>
      </section>

      <!-- Actions -->
      <div class="flex gap-3 mt-10">
        <router-link
          to="/explore"
          class="border border-gray-300 hover:bg-gray-50 px-5 py-2.5 btn-secondary inline-flex items-center justify-center"
        >
          Browse More Jobs
        </router-link>
        <button
          @click="goToProfile"
          class="bg-blue-600 hover:bg-blue-700 text-white px-5 py-2.5 btn-primary"
        >
          View My Profile
        </button>
      </div>
    </div>
  </div>
</template>

<script>
import { useApplicationStore } from '../stores/applicationStore';
import { useAuthStore } from '../stores/authStore';
import { useLoadingStore } from '../stores/loadingStore';
import { formatSalary } from '@/utils/formatters';
import apiClient from '../services/api';
import { toast } from 'vue-sonner';
import { IconClock as ClockIcon } from '@tabler/icons-vue';

export default {
  name: 'InterviewResultsView',
  components: { ClockIcon },
  data() {
    return {
      application: null,
      job: null,
      result: 'Pending',
      jobs: [],
    };
  },
  computed: {
    authStore() {
      return useAuthStore();
    },
  },
  mounted() {
    this.fetchJobs();
  },
  methods: {
    async fetchJobs() {
      const loadingStore = useLoadingStore();
      const appStore = useApplicationStore();
      const applicationId = this.$route.params.applicationId;
      
      try {
        loadingStore.startLoading();
        const response = await apiClient.get('/api/job-descriptions');
        this.jobs = response.data.job_descriptions.map(job => ({
          id: job.id,
          title: job.title,
          description: job.description,
          location: job.location,
          jobType: job.employment_type,
          status: job.status,
          salary: job.salary_range,
        }));
        
        // Get the actual application from the store to find the real job ID
        const actualApplication = appStore.applications.find(app => app.id === applicationId);
        const jobId = actualApplication?.job?.id || 1;
        
        this.application = {
          id: applicationId,
          jobId: jobId,
          status: this.result,
        };
        
        this.job = this.jobs.find((job) => job.id === this.application.jobId);
        appStore.completeInterview(applicationId, this.result);
      } catch (error) {
        console.error('Error fetching jobs:', error);
        toast.error('Failed to load interview results');
      } finally {
        loadingStore.stopLoading();
      }
    },
    formatSalary,
    goBack() {
      this.$router.push('/explore');
    },
    goToProfile() {
      this.$router.push('/profile');
    },
  },
};
</script>