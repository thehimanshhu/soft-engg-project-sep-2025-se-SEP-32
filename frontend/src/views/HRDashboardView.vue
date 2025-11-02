<template>
  <div class="bg-background-light dark:bg-background-dark min-h-screen">
    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pt-5 pb-8">
      <div class="flex justify-between items-center mb-8">
        <h1 class="heading-1">Dashboard</h1>
        <button @click="$router.push('/jobs')" class="btn-primary">
          Manage Jobs
        </button>
      </div>

      <!-- Statistics Section -->
      <div class="grid grid-cols-2 sm:grid-cols-4 gap-8 mt-8 mb-8">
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
            {{ stats.pendingReviews }}
          </p>
          <p class="mt-4 text-sm text-gray-500 dark:text-gray-400">
            pending reviews
          </p>
        </div>

        <div
          class="card flex flex-col justify-between rounded-3xl px-8 pt-10 pb-6"
        >
          <p
            class="text-6xl sm:text-7xl font-semibold tracking-[-0.03em] text-gray-700 dark:text-white leading-none font-display"
          >
            {{ stats.activeCandidates }}
          </p>
          <p class="mt-4 text-sm text-gray-500 dark:text-gray-400">
            active candidates
          </p>
        </div>
      </div>

      <!-- Recent Applications -->
      <h2 class="heading-2 mb-6">Recent Applications</h2>
      <div
        class="bg-white dark:bg-gray-800 rounded-2xl border border-neutral-100 dark:border-neutral-800 overflow-hidden"
      >
        <table class="w-full border-collapse">
          <thead>
            <tr>
              <th
                class="px-6 py-3 text-left text-xs font-medium text-neutral-500 dark:text-gray-300"
              >
                Applicant Name
              </th>
              <th
                class="px-6 py-3 text-left text-xs font-medium text-neutral-500 dark:text-gray-300"
              >
                Job Title
              </th>
              <th
                class="px-6 py-3 text-left text-xs font-medium text-neutral-500 dark:text-gray-300"
              >
                Company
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
          <tbody class="bg-white dark:bg-gray-800">
            <template v-if="recentApplications.length === 0">
              <tr>
                <td
                  colspan="5"
                  class="px-6 py-12 text-center text-neutral-600 dark:text-gray-400"
                >
                  No recent applications
                </td>
              </tr>
            </template>
            <template v-else>
              <tr
                v-for="application in recentApplications"
                :key="application.id"
                class="hover:bg-gray-50 dark:hover:bg-gray-700 cursor-pointer transition-colors duration-75"
              >
                <td
                  class="px-6 py-4 text-sm font-medium text-neutral-700 dark:text-white"
                >
                  {{ application.applicantName }}
                </td>
                <td
                  class="px-6 py-4 text-sm text-neutral-600 dark:text-gray-300"
                >
                  {{ application.jobTitle }}
                </td>
                <td
                  class="px-6 py-4 text-sm text-neutral-600 dark:text-gray-300"
                >
                  {{ application.company }}
                </td>
                <td
                  class="px-6 py-4 text-sm text-neutral-600 dark:text-gray-300"
                >
                  {{ formatDate(application.appliedDate) }}
                </td>
                <td class="px-6 py-4 text-sm">
                  <span
                    :class="getStatusClass(application.status)"
                    class="badge"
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
export default {
  name: 'HRDashboardView',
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
