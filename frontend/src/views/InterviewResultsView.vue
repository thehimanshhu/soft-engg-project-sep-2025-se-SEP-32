<template>
  <div
    class="bg-background-light dark:bg-background-dark min-h-screen"
    :class="{ 'pt-20': !authStore.isLoggedIn }"
  >
    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pt-12 pb-20">
      <!-- Back Button -->
      <button @click="goBack" class="btn-secondary mb-12 flex items-center">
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

      <!-- Results Header -->
      <div class="mb-16">
        <h1 class="heading-1 mb-6">Interview Complete</h1>
        <p class="text-xl text-gray-700 dark:text-gray-300 mb-4">
          Thank you for participating in the AI screening interview.
        </p>
        <p class="text-lg text-gray-600 dark:text-gray-400">
          Your responses have been carefully reviewed by our AI system. We've
          evaluated your qualifications, experience, and fit for the role.
        </p>
      </div>

      <!-- Application Status -->
      <section class="mb-16">
        <h2 class="heading-2 mb-6">Application Status</h2>
        <div class="flex items-start">
          <span
            class="text-3xl mr-6 mt-1"
            :class="result === 'Accepted' ? 'text-green-500' : 'text-red-500'"
          >
            {{ result === 'Accepted' ? '✓' : '✗' }}
          </span>
          <div class="flex-1">
            <p class="text-xl font-medium text-gray-900 dark:text-white mb-4">
              {{
                result === 'Accepted'
                  ? 'Congratulations! You have been accepted for the position.'
                  : 'Unfortunately, you have not been selected at this time.'
              }}
            </p>
            <p class="text-base text-gray-700 dark:text-gray-300 mb-4">
              {{
                result === 'Accepted'
                  ? 'Our HR team will contact you within the next 3-5 business days with detailed information about your start date, onboarding process, and any additional paperwork required.'
                  : 'We appreciate your interest in our company and the time you invested in the interview process. We encourage you to apply for other positions that may be a better fit for your skills and experience.'
              }}
            </p>
            <p class="text-base text-gray-600 dark:text-gray-400">
              {{
                result === 'Accepted'
                  ? 'In the meantime, please ensure your contact information is up to date in your profile, and feel free to reach out if you have any questions.'
                  : 'Your profile will remain active in our system, and you may receive notifications about future opportunities that match your qualifications.'
              }}
            </p>
          </div>
        </div>
      </section>

      <!-- Interview Summary -->
      <section class="mb-16">
        <h2 class="heading-2 mb-6">Interview Summary</h2>
        <div class="bg-white dark:bg-gray-800/50 rounded-xl pt-8">
          <p class="text-base text-gray-700 dark:text-gray-300 mb-4">
            Your interview covered key aspects including your background,
            relevant experience, problem-solving skills, and career goals. The
            AI system evaluated your responses based on our company values and
            job requirements.
          </p>
          <p class="text-base text-gray-700 dark:text-gray-300">
            If you'd like to review your responses or prepare for future
            interviews, we recommend updating your profile with additional
            details about your projects and achievements.
          </p>
        </div>
      </section>

      <!-- Actions -->
      <div class="flex gap-3 mt-10">
        <button @click="goBack" class="btn-secondary">Browse More Jobs</button>
        <button @click="goToProfile" class="btn-primary">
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

export default {
  name: 'InterviewResultsView',
  data() {
    return {
      application: null,
      job: null,
      result: 'Accepted', // Dummy result - alternate between Accepted/Rejected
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

    // For demo, find or create dummy application
    this.application = {
      id: applicationId,
      jobId: 1,
      status: this.result,
    };

    this.job = jobsData.find((job) => job.id === this.application.jobId);

    // Simulate completing interview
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
