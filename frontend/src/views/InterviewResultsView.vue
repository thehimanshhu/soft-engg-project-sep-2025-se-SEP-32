<template>
  <div
    class="bg-background-light dark:bg-background-dark min-h-screen flex items-center justify-center px-4 sm:px-6 lg:px-8"
    :class="{ 'pt-20': !authStore.isLoggedIn }"
  >
    <div class="max-w-3xl w-full bg-white/70 dark:bg-gray-900/40 rounded-2xl">
      <!-- Back -->
      <button
        @click="goBack"
        class="mb-6 flex items-center text-sm text-gray-600 dark:text-gray-400 hover:text-gray-900 dark:hover:text-white transition btn-secondary"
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
        Back to Jobs
      </button>

      <!-- Header -->
      <header class="mb-10 text-center">
        <div class="flex justify-center mb-4"></div>
        <h1
          class="text-3xl font-semibold text-gray-900 dark:text-white tracking-tight mb-3"
        >
          Interview Complete
        </h1>
        <p
          class="text-lg text-gray-700 dark:text-gray-300 leading-relaxed mb-2"
        >
          Thank you for participating in the AI screening interview.
        </p>
        <p class="text-base text-gray-600 dark:text-gray-400 leading-relaxed">
          Your responses have been carefully reviewed by our AI system. We’ve
          evaluated your qualifications, experience, and fit for the role.
        </p>
      </header>

      <!-- Status -->
      <section class="mb-10">
        <h2
          class="text-sm uppercase font-semibold text-gray-500 tracking-wider mb-3"
        >
          Application Status
        </h2>

        <div
          class="flex items-start gap-4 border-3 border-green-500 bg-green-50/70 dark:bg-green-900/20 p-6 rounded-xl"
        >
          <div>
            <p class="text-xl font-medium text-gray-900 dark:text-white mb-2">
              Congratulations! You’ve been accepted for the position.
            </p>
            <span
              class="inline-flex items-center gap-1.5 px-2 py-0.5 text-xs font-medium text-green-700 bg-green-100 dark:bg-green-800/40 dark:text-green-300 rounded-md mb-4"
            >
              <CheckCircle class="w-3.5 h-3.5" /> Excellent Fit
            </span>
            <p
              class="text-base text-gray-700 dark:text-gray-300 leading-relaxed mb-3"
            >
              Our HR team will contact you within the next 3–5 business days
              with details about your start date, onboarding, and any required
              paperwork.
            </p>
            <p
              class="text-base text-gray-600 dark:text-gray-400 leading-relaxed"
            >
              Meanwhile, make sure your contact info is up to date in your
              profile, and feel free to reach out if you have questions.
            </p>
          </div>
        </div>
      </section>

      <!-- Summary -->
      <section class="mb-10">
        <h2
          class="text-sm uppercase font-semibold text-gray-500 tracking-wider mb-3"
        >
          Interview Summary
        </h2>
        <div
          class="bg-white dark:bg-gray-800/50 rounded-xl p-6 border border-gray-100 dark:border-gray-700/30"
        >
          <p
            class="text-base text-gray-700 dark:text-gray-300 mb-4 leading-relaxed"
          >
            Your interview covered background, experience, problem-solving, and
            career goals. The AI evaluated your responses relative to company
            values and job requirements.
          </p>
          <p class="text-base text-gray-700 dark:text-gray-300 leading-relaxed">
            To review your responses or prepare for future interviews, consider
            updating your profile with more details about your projects and
            achievements.
          </p>
        </div>
      </section>

      <!-- Actions -->
      <div class="flex gap-3 mt-10">
        <button
          @click="goBack"
          class="border border-gray-300 hover:bg-gray-50 px-5 py-2.5 btn-secondary"
        >
          Browse More Jobs
        </button>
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
import { formatSalary } from '@/utils/formatters';
import jobsData from '@/assets/jobs.json';
import { CheckCircle } from 'lucide-vue-next';

export default {
  name: 'InterviewResultsView',
  components: { CheckCircle },
  data() {
    return {
      application: null,
      job: null,
      result: 'Accepted',
    };
  },
  computed: {
    authStore() {
      return useAuthStore();
    },
  },
  mounted() {
    const applicationId = this.$route.params.applicationId;
    const appStore = useApplicationStore();

    this.application = {
      id: applicationId,
      jobId: 1,
      status: this.result,
    };

    this.job = jobsData.find((job) => job.id === this.application.jobId);
    appStore.completeInterview(applicationId, this.result);
  },
  methods: {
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
