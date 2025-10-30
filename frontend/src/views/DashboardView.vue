<template>
  <div class="bg-background-light dark:bg-background-dark min-h-screen">
    <AppHeader />
    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
    <div class="flex justify-between items-center mb-6">
        <h1 class="text-3xl font-bold text-gray-900 dark:text-white">Application Dashboard</h1>
        <button
          @click="showTicketModal = true"
          class="px-4 py-2 bg-primary text-white rounded-lg hover:bg-primary/90 transition-colors"
        >
          Contact Support
        </button>
      </div>

      <div class="bg-white dark:bg-gray-800 rounded-lg border border-gray-200 dark:border-gray-700 overflow-hidden">
        <table class="w-full">
          <thead class="bg-gray-50 dark:bg-gray-700">
            <tr>
              <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-300 uppercase tracking-wider">
                <div class="flex items-center gap-1">
                  <BriefcaseIcon class="w-4 h-4" />
                  Job Title
                </div>
              </th>
              <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-300 uppercase tracking-wider">
                <div class="flex items-center gap-1">
                  <OfficeBuildingIcon class="w-4 h-4" />
                  Company
                </div>
              </th>
              <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-300 uppercase tracking-wider">
                <div class="flex items-center gap-1">
                  <CalendarIcon class="w-4 h-4" />
                  Applied Date
                </div>
              </th>
              <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-300 uppercase tracking-wider">Status</th>
            </tr>
          </thead>
          <tbody class="bg-white dark:bg-gray-800 divide-y divide-gray-200 dark:divide-gray-700">
            <tr v-for="application in applications" :key="application.id">
              <td class="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900 dark:text-white">{{ application.job.title }}</td>
              <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-500 dark:text-gray-400">{{ application.job.company }}</td>
              <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-500 dark:text-gray-400">{{ formatDate(application.appliedDate) }}</td>
              <td class="px-6 py-4 whitespace-nowrap">
                <span
                  class="px-2 inline-flex items-center gap-1 text-xs leading-5 font-semibold rounded-full"
                  :class="statusClasses(application.status)"
                >
                  <component :is="statusIcon(application.status)" class="w-3 h-3" />
                  {{ application.status }}
                </span>
              </td>
            </tr>
          </tbody>
        </table>
        <div v-if="applications.length === 0" class="text-center py-12">
          <p class="text-gray-500 dark:text-gray-400">No applications yet. Start by applying to some jobs!</p>
        </div>
      </div>

      <!-- Ticket Creation Modal -->
      <div v-if="showTicketModal" @click.self="showTicketModal = false" class="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50" role="dialog" aria-modal="true">
        <div @click.stop class="bg-white dark:bg-gray-800 rounded-lg border border-gray-200 dark:border-gray-700 max-w-md w-full mx-4">
          <div class="p-6">
            <h2 class="text-xl font-bold text-gray-900 dark:text-white mb-4">Contact Support</h2>
            <form @submit.prevent="submitTicket">
              <div class="mb-4">
                <label class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">Subject</label>
                <input
                  v-model="ticketSubject"
                  type="text"
                  required
                  class="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary focus:border-transparent bg-white dark:bg-gray-800 text-gray-900 dark:text-white"
                />
              </div>
              <div class="mb-4">
                <label class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">Description</label>
                <textarea
                  v-model="ticketDescription"
                  rows="4"
                  required
                  class="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary focus:border-transparent bg-white dark:bg-gray-800 text-gray-900 dark:text-white"
                ></textarea>
              </div>
              <div class="flex justify-end gap-4">
                <button
                  type="button"
                  @click="showTicketModal = false"
                  class="px-4 py-2 bg-gray-300 dark:bg-gray-600 text-gray-800 dark:text-white rounded-lg hover:bg-gray-400 dark:hover:bg-gray-500 transition-colors"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  class="px-4 py-2 bg-primary text-white rounded-lg hover:bg-primary/90 transition-colors"
                >
                  Submit
                </button>
              </div>
            </form>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import AppHeader from '../components/AppHeader.vue';
import { useApplicationStore } from '../stores/applicationStore';
import { useTicketStore } from '../stores/ticketStore';
import { BriefcaseIcon, BuildingOfficeIcon as OfficeBuildingIcon, CalendarIcon, CheckCircleIcon, ClockIcon, XCircleIcon } from '@heroicons/vue/24/outline';

export default {
  name: 'DashboardView',
  components: {
    AppHeader,
    BriefcaseIcon,
    OfficeBuildingIcon,
    CalendarIcon,
    CheckCircleIcon,
    ClockIcon,
    XCircleIcon,
  },
  data() {
    return {
      showTicketModal: false,
      ticketSubject: '',
      ticketDescription: '',
    };
  },
  computed: {
    applications() {
      const store = useApplicationStore();
      return store.getApplications;
    },
  },
  methods: {
    formatDate(dateString) {
      return new Date(dateString).toLocaleDateString();
    },
    statusClasses(status) {
      switch (status) {
        case 'Pending':
          return 'bg-yellow-100 text-yellow-800';
        case 'Under Review':
          return 'bg-blue-100 text-blue-800';
        case 'Accepted':
          return 'bg-green-100 text-green-800';
        case 'Rejected':
          return 'bg-red-100 text-red-800';
        default:
          return 'bg-gray-100 text-gray-800';
      }
    },
    statusIcon(status) {
      switch (status) {
        case 'Pending':
          return ClockIcon;
        case 'Under Review':
          return ClockIcon;
        case 'Accepted':
          return CheckCircleIcon;
        case 'Rejected':
          return XCircleIcon;
        default:
          return ClockIcon;
      }
    },
    submitTicket() {
      const ticketStore = useTicketStore();
      ticketStore.addTicket({
        user_id: 1, // Mock user ID
        subject: this.ticketSubject,
        description: this.ticketDescription,
      });
      this.showTicketModal = false;
      this.ticketSubject = '';
      this.ticketDescription = '';
      // Could show a toast here
    },
  },
};
</script>
