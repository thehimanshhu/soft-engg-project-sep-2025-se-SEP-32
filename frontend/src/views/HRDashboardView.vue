<template>
  <div class="bg-background-light dark:bg-background-dark min-h-screen">
    <LoadingSpinner v-if="loading" message="Loading dashboard..." />
    <div v-else class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pt-5 pb-8">
      <div class="flex justify-between items-center mb-8">
        <h1 class="heading-1">Dashboard</h1>
        <!-- <button @click="$router.push('/jobs')" class="btn-primary">
          Manage Jobs
        </button> -->
      </div>

      <!-- Error Message -->
      <div v-if="error" class="bg-red-50 dark:bg-red-900 border border-red-200 dark:border-red-700 rounded-lg p-4 mb-8">
        <p class="text-red-800 dark:text-red-200">{{ error }}</p>
      </div>

      <!-- Statistics Section -->
      <div class="grid grid-cols-2 sm:grid-cols-3 gap-8 mt-8 mb-8">
        <div
          class="card flex flex-col justify-between rounded-3xl px-8 pt-10 pb-6"
        >
          <p
            class="text-7xl sm:text-7xl font-semibold tracking-[-0.03em] text-gray-700 dark:text-white leading-none font-display"
          >
            {{ stats.totalJobs }}
          </p>
          <p class="mt-4 text-sm text-gray-500 dark:text-gray-400">
            total jobs
          </p>
        </div>

        <div
          class="card flex flex-col justify-between rounded-3xl px-8 pt-10 pb-6"
        >
          <p
            class="text-6xl sm:text-7xl font-semibold tracking-[-0.03em] text-gray-700 dark:text-white leading-none font-display"
          >
            {{ stats.totalApplications }}
          </p>
          <p class="mt-4 text-sm text-gray-500 dark:text-gray-400">
            total applications
          </p>
        </div>

        <div
          class="card flex flex-col justify-between rounded-3xl px-8 pt-10 pb-6"
        >
          <p
            class="text-6xl sm:text-7xl font-semibold tracking-[-0.03em] text-gray-700 dark:text-white leading-none font-display"
          >
            {{ stats.uniqueApplicants }}
          </p>
          <p class="mt-4 text-sm text-gray-500 dark:text-gray-400">
            unique applicants
          </p>
        </div>
      </div>

      <!-- Recent Applications -->
      <h2 class="heading-2 mb-6">Recent Applications</h2>
      <div
        class="bg-white dark:bg-gray-800 rounded-xl border border-gray-100 dark:border-gray-600 overflow-hidden"
      >
        <table class="w-full border-collapse">
          <thead class="bg-gray-50 border-b border-gray-200 dark:bg-gray-700">
            <tr>
              <th
                class="px-6 py-3 text-left text-xs font-medium text-neutral-500 dark:text-gray-300"
              >
                Applicant Name
              </th>
              <th
                class="px-6 py-3 text-left text-xs font-medium text-neutral-500 dark:text-gray-300"
              >
                Title
              </th>
              <th
                class="px-6 py-3 text-left text-xs font-medium text-neutral-500 dark:text-gray-300"
              >
                Applied Date
              </th>
              <th
                class="px-6 py-3 text-left text-xs font-medium text-neutral-500 dark:text-gray-300"
              >
                Status
              </th>
            </tr>
          </thead>
          <tbody
            class="bg-white dark:bg-gray-800 divide-y divide-gray-100 dark:divide-gray-700"
          >
            <template v-if="recentApplications.length === 0">
              <tr class="h-[360px]">
                <td
                  colspan="5"
                  class="text-center text-neutral-600 dark:text-gray-400 align-middle"
                >
                  No recent applications
                </td>
              </tr>
            </template>
            <template v-else>
              <tr
                v-for="application in recentApplications"
                :key="application.id"
                class="hover:bg-gray-50 dark:hover:bg-gray-700 cursor-pointer transition-colors duration-75 h-[56px]"
              >
                <td
                  class="px-6 py-3 text-sm font-medium text-neutral-700 dark:text-white truncate hover:link"
                >
                  {{ application.applicantName }}
                </td>
                <td
                  class="px-6 py-3 text-sm text-neutral-600 dark:text-gray-300"
                >
                  {{ application.jobTitle }}
                </td>
                <td
                  class="px-6 py-3 text-sm text-neutral-600 dark:text-gray-300"
                >
                  {{ formatDate(application.appliedDate) }}
                </td>
                <td class="px-6 py-3 text-sm">
                  <span
                    :class="[
                      'inline-flex px-2 py-1 text-xs font-medium rounded-full',
                      application.status === 'Accepted'
                        ? 'bg-green-100 text-green-800 dark:bg-green-900 dark:text-green-200'
                        : application.status === 'Rejected'
                        ? 'bg-red-100 text-red-800 dark:bg-red-900 dark:text-red-200'
                        : application.status === 'Under Review'
                        ? 'bg-blue-100 text-blue-800 dark:bg-blue-900 dark:text-blue-200'
                        : 'bg-yellow-100 text-yellow-800 dark:bg-yellow-900 dark:text-yellow-200',
                    ]"
                  >
                    {{ application.status }}
                  </span>
                </td>
              </tr>
            </template>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>

<script>
import { useDashboardStore } from '@/stores/dashboardStore';
import LoadingSpinner from '@/components/LoadingSpinner.vue';

export default {
  name: 'HRDashboardView',
  components: {
    LoadingSpinner,
  },
  setup() {
    const dashboardStore = useDashboardStore();
    return { dashboardStore };
  },
  computed: {
    stats() {
      return this.dashboardStore.stats;
    },
    recentApplications() {
      return this.dashboardStore.recentApplications;
    },
    loading() {
      return this.dashboardStore.loading;
    },
    error() {
      return this.dashboardStore.error;
    },
  },
  mounted() {
    this.dashboardStore.fetchDashboardData();
  },
  methods: {
    formatDate(dateString) {
      return new Date(dateString).toLocaleDateString();
    },
  },
};
</script>
