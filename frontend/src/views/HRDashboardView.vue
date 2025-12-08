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
      <div class="grid grid-cols-1 md:grid-cols-3 gap-6 mt-8 mb-8">
        <StatsCard
          title="Total Jobs"
          :value="stats.totalJobs"
          :trend-data="getTrendData()"
        />
        <StatsCard
          title="Total Applications"
          :value="stats.totalApplications"
          :trend-data="getTrendData()"
        />
        <StatsCard
          title="Unique Applicants"
          :value="stats.uniqueApplicants"
          :trend-data="getTrendData()"
        />
      </div>

      <!-- Recent Applications -->
      <div class="mt-8">
        <h2 class="heading-2 mb-6">Recent Applications</h2>
        <div class="bg-white dark:bg-gray-800 rounded-3xl border border-gray-100 dark:border-gray-700 overflow-hidden shadow-sm">
          <template v-if="recentApplications.length === 0">
            <div class="h-96 flex flex-col items-center justify-center text-center px-6">
              <IconInbox class="w-12 h-12 text-gray-400 dark:text-gray-500 mb-4" />
              <p class="text-lg font-medium text-gray-700 dark:text-gray-300 mb-2">No applications yet</p>
              <p class="text-sm text-gray-500 dark:text-gray-400">Applications will appear here once candidates apply to your jobs</p>
            </div>
          </template>
          <template v-else>
            <table class="w-full">
              <thead class="bg-gray-50 dark:bg-gray-700/50 border-b border-gray-100 dark:border-gray-700">
                <tr>
                  <th class="px-6 py-4 text-left text-xs font-semibold text-gray-600 dark:text-gray-400 uppercase tracking-wide">Name</th>
                  <th class="px-6 py-4 text-left text-xs font-semibold text-gray-600 dark:text-gray-400 uppercase tracking-wide">Position</th>
                  <th class="px-6 py-4 text-left text-xs font-semibold text-gray-600 dark:text-gray-400 uppercase tracking-wide">Applied</th>
                  <th class="px-6 py-4 text-left text-xs font-semibold text-gray-600 dark:text-gray-400 uppercase tracking-wide">Email</th>
                </tr>
              </thead>
              <tbody class="divide-y divide-gray-100 dark:divide-gray-700">
                <tr
                  v-for="application in recentApplications"
                  :key="application.id"
                  class="hover:bg-gray-50/50 dark:hover:bg-gray-700/30 transition-colors duration-150 cursor-pointer"
                >
                  <td class="px-6 py-4">
                    <div class="flex items-center gap-3">
                      <div class="w-10 h-10 rounded-full bg-gradient-to-br from-blue-400 to-blue-600 flex items-center justify-center text-white font-semibold text-sm flex-shrink-0">
                        {{ application.applicantName.split(' ').map(n => n[0]).join('').toUpperCase().slice(0, 2) }}
                      </div>
                      <p class="font-medium text-gray-900 dark:text-white">{{ application.applicantName }}</p>
                    </div>
                  </td>
                  <td class="px-6 py-4">
                    <span class="inline-block px-3 py-1 text-sm font-medium text-blue-700 dark:text-blue-300 bg-blue-50 dark:bg-blue-900/30 rounded-lg">
                      {{ application.jobTitle }}
                    </span>
                  </td>
                  <td class="px-6 py-4">
                    <p class="text-sm text-gray-500 dark:text-gray-400 font-mono">{{ getRelativeTime(application.appliedDate) }}</p>
                  </td>
                  <td class="px-6 py-4">
                    <a :href="`mailto:${application.email}`" class="inline-flex items-center justify-center w-9 h-9 rounded-lg text-gray-400 hover:text-blue-600 hover:bg-blue-50 dark:hover:bg-blue-900/30 dark:hover:text-blue-400 transition-all">
                      <IconMail class="w-5 h-5" />
                    </a>
                  </td>
                </tr>
              </tbody>
            </table>
          </template>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { useDashboardStore } from '@/stores/dashboardStore';
import LoadingSpinner from '@/components/LoadingSpinner.vue';
import StatsCard from '@/components/StatsCard.vue';
import { IconInbox, IconMail } from '@tabler/icons-vue';

export default {
  name: 'HRDashboardView',
  components: {
    LoadingSpinner,
    StatsCard,
    IconInbox,
    IconMail,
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
    getRelativeTime(dateString) {
      const now = new Date();
      const date = new Date(dateString);
      const seconds = Math.floor((now - date) / 1000);
      
      if (seconds < 60) return 'just now';
      if (seconds < 3600) return `${Math.floor(seconds / 60)}m ago`;
      if (seconds < 86400) return `${Math.floor(seconds / 3600)}h ago`;
      if (seconds < 604800) return `${Math.floor(seconds / 86400)}d ago`;
      
      return date.toLocaleDateString();
    },
    getTrendData() {
      // Generate last 7 days trend data based on applications
      const days = 7;
      const data = [];
      const now = new Date();
      
      for (let i = days - 1; i >= 0; i--) {
        const date = new Date(now);
        date.setDate(date.getDate() - i);
        const dayStart = new Date(date).setHours(0, 0, 0, 0);
        const dayEnd = new Date(date).setHours(23, 59, 59, 999);
        
        const count = this.recentApplications.filter(app => {
          const appDate = new Date(app.appliedDate).getTime();
          return appDate >= dayStart && appDate <= dayEnd;
        }).length;
        
        data.push(count);
      }
      return data;
    },

  },
};
</script>
