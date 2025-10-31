<template>
  <div class="bg-background-light dark:bg-background-dark min-h-screen">
    <AppHeader />
    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      <div class="flex justify-between items-center mb-8">
        <h1 class="heading-1">HR Dashboard</h1>
        <button @click="$router.push('/jobs')" class="btn-primary">
          Manage Jobs
        </button>
      </div>

      <!-- Statistics Section -->
      <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
        <div class="card">
          <div class="text-center">
            <p class="text-2xl font-bold text-gray-900 dark:text-white mb-1">{{ stats.totalJobs }}</p>
            <p class="text-muted">Total Jobs</p>
          </div>
        </div>

        <div class="card">
          <div class="text-center">
            <p class="text-2xl font-bold text-gray-900 dark:text-white mb-1">{{ stats.totalApplications }}</p>
            <p class="text-muted">Total Applications</p>
          </div>
        </div>

        <div class="card">
          <div class="text-center">
            <p class="text-2xl font-bold text-gray-900 dark:text-white mb-1">{{ stats.pendingReviews }}</p>
            <p class="text-muted">Pending Reviews</p>
          </div>
        </div>

        <div class="card">
          <div class="text-center">
            <p class="text-2xl font-bold text-gray-900 dark:text-white mb-1">{{ stats.activeCandidates }}</p>
            <p class="text-muted">Active Candidates</p>
          </div>
        </div>
      </div>

      <!-- Recent Applications -->
      <div class="card">
        <h2 class="heading-2 mb-6">Recent Applications</h2>
        <div class="space-y-4">
          <div
            v-for="application in recentApplications"
            :key="application.id"
            class="flex items-center justify-between p-4 bg-accent dark:bg-gray-700 rounded-lg"
          >
            <div>
              <p class="font-medium text-gray-900 dark:text-white">
                {{ application.applicantName }}
              </p>
              <p class="text-body">
                {{ application.jobTitle }} at {{ application.company }}
              </p>
              <p class="text-muted text-xs">
                {{ formatDate(application.appliedDate) }}
              </p>
            </div>
            <span
              :class="getStatusClass(application.status)"
              class="badge"
            >
              {{ application.status }}
            </span>
          </div>
        </div>
        <div v-if="recentApplications.length === 0" class="text-center py-12">
          <p class="text-muted">No recent applications</p>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import AppHeader from '../components/AppHeader.vue';

export default {
  name: 'HRDashboardView',
  components: {
    AppHeader,
  },
  data() {
    return {
      stats: {
        totalJobs: 6,
        totalApplications: 24,
        pendingReviews: 8,
        activeCandidates: 15,
      },
      recentApplications: [
        {
          id: 1,
          applicantName: 'John Doe',
          jobTitle: 'Frontend Developer',
          company: 'Infosys',
          appliedDate: '2024-01-15',
          status: 'Under Review',
        },
        {
          id: 2,
          applicantName: 'Jane Smith',
          jobTitle: 'Backend Engineer',
          company: 'TCS',
          appliedDate: '2024-01-14',
          status: 'Pending',
        },
        {
          id: 3,
          applicantName: 'Bob Johnson',
          jobTitle: 'Full Stack Developer',
          company: 'Wipro',
          appliedDate: '2024-01-13',
          status: 'Accepted',
        },
      ],
    };
  },
  methods: {
    formatDate(dateString) {
      return new Date(dateString).toLocaleDateString();
    },
    getStatusClass(status) {
      switch (status) {
        case 'Accepted':
          return 'badge bg-green-100 text-green-800';
        case 'Rejected':
          return 'badge bg-red-100 text-red-800';
        case 'Under Review':
          return 'badge bg-blue-100 text-blue-800';
        case 'Pending':
          return 'badge bg-yellow-100 text-yellow-800';
        default:
          return 'badge bg-gray-100 text-gray-800';
      }
    },
  },
};
</script>
