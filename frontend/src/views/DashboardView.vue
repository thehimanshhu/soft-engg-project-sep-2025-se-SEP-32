<template>
  <div class="bg-background-light dark:bg-background-dark min-h-screen">
    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pt-5 pb-8">
      <div class="flex justify-between items-center mb-8">
        <h1 class="heading-1">Application</h1>
        <button @click="showTicketModal = true" class="btn-primary">
          Contact Support
        </button>
      </div>

      <div
        class="bg-white dark:bg-gray-800 rounded-xl border border-gray-100 dark:border-gray-600 overflow-hidden"
      >
        <table class="w-full border-collapse">
          <thead class="bg-gray-50 border-b border-gray-200 dark:bg-gray-700">
            <tr>
              <th
                class="px-6 py-3 text-left text-xs font-medium text-neutral-500 dark:text-gray-300"
              >
                Job Title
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
              <th class="px-6 py-3"><span class="sr-only">Actions</span></th>
            </tr>
          </thead>

          <tbody
            class="bg-white dark:bg-gray-800 divide-y divide-gray-100 dark:divide-gray-700"
          >
            <template v-if="applications.length === 0">
              <tr class="h-[360px]">
                <td
                  colspan="4"
                  class="text-center text-neutral-600 dark:text-gray-400 align-middle"
                >
                  No applications yet. Start by applying to some jobs!
                </td>
              </tr>
            </template>

            <template v-else>
              <tr
                v-for="(application, index) in applications"
                :key="application.id"
                class="hover:bg-gray-50 dark:hover:bg-gray-700 cursor-pointer transition-colors duration-75 h-[56px]"
              >
                <td
                  class="px-6 py-3 text-sm font-medium text-neutral-700 dark:text-white"
                >
                  {{ application.job.title }}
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
                      statusClasses(application.status),
                    ]"
                  >
                    {{ application.status }}
                  </span>
                </td>

                <td
                  class="px-6 py-3 text-right text-sm font-medium w-[64px]"
                  @click.stop
                >
                  <div class="relative inline-block">
                    <Menu as="div" class="relative">
                      <MenuButton
                        class="inline-flex items-center justify-center w-8 h-8 rounded-full hover:bg-gray-100 dark:hover:bg-gray-700 text-neutral-600 dark:text-gray-400 focus:outline-none"
                      >
                        <svg
                          xmlns="http://www.w3.org/2000/svg"
                          class="h-4 w-4"
                          viewBox="0 0 24 24"
                          fill="currentColor"
                        >
                          <circle cx="12" cy="5" r="1.5" />
                          <circle cx="12" cy="12" r="1.5" />
                          <circle cx="12" cy="19" r="1.5" />
                        </svg>
                      </MenuButton>
                      <transition
                        enter-active-class="transition ease-out duration-100"
                        enter-from-class="opacity-0 scale-95"
                        enter-to-class="opacity-100 scale-100"
                        leave-active-class="transition ease-in duration-75"
                        leave-from-class="opacity-100 scale-100"
                        leave-to-class="opacity-0 scale-95"
                      >
                        <MenuItems
                          :class="[
                            'absolute z-[100] bg-white dark:bg-gray-800 border border-gray-200 dark:border-gray-700 rounded-2xl shadow-lg p-2 w-32',
                            index >= applications.length - 2
                              ? 'bottom-full right-0 mb-2'
                              : 'top-full right-0 -mt-2',
                          ]"
                        >
                          <MenuItem>
                            <button
                              @click="withdrawApplication(application.id)"
                              class="flex w-full items-center gap-2 text-left px-3 py-2 text-sm text-red-600 dark:text-red-400 hover:bg-red-50 dark:hover:bg-red-700 rounded-lg"
                            >
                              <IconTrash class="w-4 h-4" /> Withdraw
                            </button>
                          </MenuItem>
                        </MenuItems>
                      </transition>
                    </Menu>
                  </div>
                </td>
              </tr>
            </template>
          </tbody>
        </table>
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
import { useConfirmationModalStore } from '../stores/confirmationModalStore';
import { toast } from 'vue-sonner';
import { Menu, MenuButton, MenuItems, MenuItem } from '@headlessui/vue';
import { IconTrash } from '@tabler/icons-vue';

export default {
  name: 'DashboardView',
  components: {
    Menu,
    MenuButton,
    MenuItems,
    MenuItem,
    IconTrash,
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
    confirmationModalStore() {
      return useConfirmationModalStore();
    },
  },
  methods: {
    formatDate(dateString) {
      return new Date(dateString).toLocaleDateString();
    },
    statusClasses(status) {
      switch (status) {
        case 'Pending':
          return 'bg-yellow-100 text-yellow-800 dark:bg-yellow-900 dark:text-yellow-200';
        case 'Under Review':
          return 'bg-blue-100 text-blue-800 dark:bg-blue-900 dark:text-blue-200';
        case 'Accepted':
          return 'bg-green-100 text-green-800 dark:bg-green-900 dark:text-green-200';
        case 'Rejected':
          return 'bg-red-100 text-red-800 dark:bg-red-900 dark:text-red-200';
        default:
          return 'bg-gray-100 text-gray-800 dark:bg-gray-900 dark:text-gray-200';
      }
    },
    withdrawApplication(applicationId) {
      const application = this.applications.find((app) => app.id === applicationId);
      this.confirmationModalStore.open({
        title: 'Withdraw application?',
        description: `You will withdraw your application for "${application.job.title}". This action cannot be undone.`,
        confirmLabel: 'Withdraw',
        cancelLabel: 'Cancel',
        isDestructive: true,
        onConfirm: () => this.executeWithdraw(applicationId),
      });
    },
    executeWithdraw(applicationId) {
      const applicationStore = useApplicationStore();
      applicationStore.removeApplication(applicationId);
      toast.success('Application withdrawn successfully');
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
      toast.success('Support ticket submitted successfully!');
    },
  },
};
</script>
