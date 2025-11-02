<template>
  <div class="bg-background-light dark:bg-background-dark min-h-screen">
    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pt-5 pb-8">
      <div class="flex justify-between items-center mb-8">
        <h1 class="heading-1">Application Dashboard</h1>
        <button @click="showTicketModal = true" class="btn-primary">
          Contact Support
        </button>
      </div>

      <div
        class="bg-white dark:bg-gray-800 rounded-lg border border-gray-200 dark:border-gray-700 overflow-hidden"
      >
        <!-- Table Header -->
        <div
          class="bg-gray-50 dark:bg-gray-700 px-6 py-4 border-b border-gray-200 dark:border-gray-700"
        >
          <div
            class="grid grid-cols-3 gap-4 text-sm font-medium text-gray-500 dark:text-gray-300"
          >
            <div>Job Title</div>
            <div>Applied Date</div>
            <div>Status</div>
          </div>
        </div>

        <!-- Table Rows -->
        <div
          v-for="(application, index) in applications"
          :key="application.id"
          class="border-b border-gray-200 dark:border-gray-700 last:border-b-0"
        >
          <div class="px-6 py-4">
            <div class="flex items-center justify-between">
              <div class="grid grid-cols-3 gap-4 flex-1 items-center">
                <div class="text-sm font-medium text-gray-900 dark:text-white">
                  {{ application.job.title }}
                </div>
                <div class="text-sm text-gray-500 dark:text-gray-400">
                  {{ formatDate(application.appliedDate) }}
                </div>
                <div class="flex items-center justify-between">
                  <span :class="statusClasses(application.status)">
                    {{ application.status }}
                  </span>
                  <Menu as="div" class="relative inline-block text-left ml-4">
                    <MenuButton
                      class="inline-flex justify-center rounded-md p-1 text-gray-400 hover:text-gray-700 hover:bg-gray-100 dark:text-gray-400 dark:hover:text-gray-200 focus:outline-none focus:ring-2 focus:ring-primary focus:ring-offset-1 dark:focus:ring-offset-gray-800"
                    >
                      <svg
                        xmlns="http://www.w3.org/2000/svg"
                        class="h-5 w-5"
                        viewBox="0 0 24 24"
                        fill="currentColor"
                      >
                        <circle cx="12" cy="5" r="1.5" />
                        <circle cx="12" cy="12" r="1.5" />
                        <circle cx="12" cy="19" r="1.5" />
                      </svg>
                    </MenuButton>

                    <MenuItems
                      :class="
                        index >= applications.length - 2
                          ? 'absolute right-0 bottom-full mb-2 z-50 w-32 origin-bottom-right rounded-md border border-gray-200 dark:border-gray-700 bg-white dark:bg-gray-800 focus:outline-none px-2 py-1 shadow-sm'
                          : 'absolute right-0 z-50 mt-2 w-32 origin-top-right rounded-md border border-gray-200 dark:border-gray-700 bg-white dark:bg-gray-800 focus:outline-none px-2 py-1 shadow-sm'
                      "
                    >
                      <div class="py-1">
                        <MenuItem>
                          <button
                            @click="withdrawApplication(application.id)"
                            class="flex w-full items-center gap-2 text-left px-2 py-2 text-sm text-red-600 dark:text-red-400 hover:bg-red-50 dark:hover:bg-red-700 rounded-md font-display"
                          >
                            <svg
                              class="w-4 h-4"
                              fill="none"
                              stroke="currentColor"
                              viewBox="0 0 24 24"
                            >
                              <path
                                stroke-linecap="round"
                                stroke-linejoin="round"
                                stroke-width="2"
                                d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16"
                              ></path>
                            </svg>
                            Withdraw
                          </button>
                        </MenuItem>
                      </div>
                    </MenuItems>
                  </Menu>
                </div>
              </div>
            </div>
          </div>
        </div>
        <div v-if="applications.length === 0" class="text-center py-12">
          <p class="text-muted">
            No applications yet. Start by applying to some jobs!
          </p>
        </div>
      </div>

      <!-- Ticket Creation Modal -->
      <div
        v-if="showTicketModal"
        @click.self="showTicketModal = false"
        class="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50"
        role="dialog"
        aria-modal="true"
      >
        <div @click.stop class="card max-w-md w-full mx-4">
          <div class="p-6">
            <h2 class="heading-3">Contact Support</h2>
            <form @submit.prevent="submitTicket">
              <div class="mb-4">
                <label
                  class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1"
                  >Subject</label
                >
                <input
                  v-model="ticketSubject"
                  type="text"
                  required
                  class="input"
                />
              </div>
              <div class="mb-4">
                <label
                  class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1"
                  >Description</label
                >
                <textarea
                  v-model="ticketDescription"
                  rows="4"
                  required
                  class="textarea"
                ></textarea>
              </div>
              <div class="flex justify-end gap-4">
                <button
                  type="button"
                  @click="showTicketModal = false"
                  class="btn-secondary"
                >
                  Cancel
                </button>
                <button type="submit" class="btn-primary">Submit</button>
              </div>
            </form>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { useApplicationStore } from '../stores/applicationStore';
import { useTicketStore } from '../stores/ticketStore';
import { Menu, MenuButton, MenuItems, MenuItem } from '@headlessui/vue';

export default {
  name: 'DashboardView',
  components: {
    Menu,
    MenuButton,
    MenuItems,
    MenuItem,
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
          return 'badge bg-yellow-100 text-yellow-800';
        case 'Under Review':
          return 'badge bg-blue-100 text-blue-800';
        case 'Accepted':
          return 'badge bg-green-100 text-green-800';
        case 'Rejected':
          return 'badge bg-red-100 text-red-800';
        default:
          return 'badge bg-gray-100 text-gray-800';
      }
    },
    withdrawApplication(applicationId) {
      if (confirm('Are you sure you want to withdraw this application?')) {
        const applicationStore = useApplicationStore();
        applicationStore.removeApplication(applicationId);
        // Could show a toast here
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
