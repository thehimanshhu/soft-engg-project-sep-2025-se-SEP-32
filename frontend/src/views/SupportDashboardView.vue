<template>
  <div class="bg-background-light dark:bg-background-dark min-h-screen">
    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pt-5 pb-8">
      <h1 class="text-3xl font-bold text-gray-900 dark:text-white mb-6">Support Dashboard</h1>

      <!-- Filters -->
      <div class="bg-white dark:bg-gray-800 rounded-lg border border-gray-200 dark:border-gray-700 p-4 mb-6">
        <div class="flex flex-col md:flex-row gap-4">
          <div class="flex-1">
            <input type="text" placeholder="Search tickets..." v-model="searchQuery"
              class="w-full px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-primary" />
          </div>
          <div>
            <select v-model="selectedCategory"
              class="px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-primary">
              <option value="">Category: All</option>
              <option value="Functional">Functional</option>
              <option value="Technical">Technical</option>
              <option value="Non-Functional">Non-Functional</option>
            </select>
          </div>
          <div>
            <select v-model="selectedPriority"
              class="px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-primary">
              <option value="">Priority: All</option>
              <option value="1">1</option>
              <option value="2">2</option>
              <option value="3">3</option>
            </select>
          </div>
          <div>
            <select v-model="selectedStatus"
              class="px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-primary">
              <option value="">Status: All</option>
              <option value="Open">Open</option>
              <option value="In Progress">In Progress</option>
              <option value="Resolved">Resolved</option>
            </select>
          </div>
        </div>
      </div>

      <!-- Tickets Table -->
      <div class="bg-white dark:bg-gray-800 rounded-lg border border-gray-200 dark:border-gray-700 overflow-hidden">
        <div class="overflow-x-auto">
          <table class="min-w-full divide-y divide-gray-200 dark:divide-gray-700">
            <thead class="bg-gray-50 dark:bg-gray-700">
              <tr>
                <th
                  class="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-300 uppercase tracking-wider">
                  Ticket ID
                </th>
                <th
                  class="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-300 uppercase tracking-wider">
                  Sender
                </th>
                <th
                  class="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-300 uppercase tracking-wider">
                  Category
                </th>
                <th
                  class="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-300 uppercase tracking-wider">
                  Priority
                </th>
                <th
                  class="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-300 uppercase tracking-wider">
                  Subject
                </th>
                <th
                  class="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-300 uppercase tracking-wider">
                  Status
                </th>
                <th
                  class="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-300 uppercase tracking-wider">
                  Date
                </th>
              </tr>
            </thead>
            <tbody class="bg-white dark:bg-gray-800 divide-y divide-gray-200 dark:divide-gray-700">
              <tr v-for="ticket in filteredTickets" :key="ticket.ticket_id"
                class="hover:bg-gray-50 dark:hover:bg-gray-700 cursor-pointer"
                @click="$router.push(`/support/tickets/${ticket.ticket_id}`)">
                <td class="px-6 py-4 whitespace-nowrap text-sm font-medium text-primary">
                  <span class="font-mono text-xs">
                    #{{ ticket.ticket_id.slice(0, 8) }}…
                  </span>
                  <button @click.stop="copyId(ticket.ticket_id)"
                    class="text-xs text-gray-500 hover:text-primary underline">
                    <IconCopy class="inline-block w-4 h-4" />
                  </button>
                </td>
                <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-900 dark:text-white">
                  {{ ticket.sender_name }}
                </td>
                <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-600 dark:text-gray-300">
                  {{ ticket.ai_category }}
                </td>
                <td class="px-6 py-4 whitespace-nowrap">
                  <span class="inline-flex items-center px-3 py-1 rounded-full text-xs font-medium"
                    :class="priorityClass(ticket.ai_priority)">
                    {{ ticket.ai_priority }}
                  </span>
                </td>
                <td class="px-6 py-4 text-sm text-gray-900 dark:text-white">
                  {{ ticket.subject }}
                </td>
                <td class="px-6 py-4 whitespace-nowrap">
                  <span class="inline-flex items-center px-3 py-1 rounded-full text-xs font-medium"
                    :class="statusClass(ticket.status)">
                    {{ statusLabel(ticket.status) }}
                  </span>
                </td>
                <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-500 dark:text-gray-400">
                  {{ formatDate(ticket.created_at) }}
                </td>
              </tr>
            </tbody>
          </table>
        </div>

        <!-- No Results -->
        <div v-if="filteredTickets.length === 0" class="text-center py-12">
          <p class="text-gray-500 dark:text-gray-400">No tickets found matching your filters.</p>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { useTicketStore } from '../stores/ticketStore';
import { toast } from 'vue-sonner';
import {IconCopy} from "@tabler/icons-vue"
export default {
  name: 'SupportDashboardView',
  data() {
    return {
      searchQuery: '',
      selectedCategory: '',
      selectedPriority: '',
      selectedStatus: '',
    };
  },
  components: {
    IconCopy,
  },
  mounted() {
    const store = useTicketStore();
    store.fetchTickets(); 
  },
  computed: {
    tickets() {
      return useTicketStore().getTickets;
    },
    filteredTickets() {
      return this.tickets.filter((ticket) => {
        const matchesSearch =
          !this.searchQuery ||
          ticket.subject.toLowerCase().includes(this.searchQuery.toLowerCase()) ||
          ticket.sender_name.toLowerCase().includes(this.searchQuery.toLowerCase()) ||
          ticket.ticket_id.toString().includes(this.searchQuery);

        const matchesCategory = !this.selectedCategory || ticket.ai_category === this.selectedCategory;
        const matchesPriority = !this.selectedPriority || ticket.ai_priority === this.selectedPriority;
        const matchesStatus = !this.selectedStatus || ticket.status === this.selectedStatus;

        return matchesSearch && matchesCategory && matchesPriority && matchesStatus;
      });
    },
  },
  methods: {
    copyId(id) {
      navigator.clipboard.writeText(id);
      toast.success('Ticket ID copied');
    },

    formatDate(dateString) {
      const date = new Date(dateString);
      const year = date.getFullYear();
      const month = String(date.getMonth() + 1).padStart(2, '0');
      const day = String(date.getDate()).padStart(2, '0');
      return `${year}-${month}-${day}`;
    },
    priorityClass(priority) {
      switch (priority) {
        case '1':
          return 'bg-red-100 text-red-800 dark:bg-red-900 dark:text-red-200';
        case '2':
          return 'bg-yellow-100 text-yellow-800 dark:bg-yellow-900 dark:text-yellow-200';
        case '3':
          return 'bg-green-100 text-green-800 dark:bg-green-900 dark:text-green-200';
        default:
          return 'bg-gray-100 text-gray-800 dark:bg-gray-700 dark:text-gray-300';
      }
    },
    statusClass(status) {
      switch (status) {
        case 'Open':
          return 'bg-yellow-100 text-yellow-800 dark:bg-yellow-900 dark:text-yellow-200';
        case 'In Progress':
          return 'bg-blue-100 text-blue-800 dark:bg-blue-900 dark:text-blue-200';
        case 'Closed':
          return 'bg-gray-100 text-gray-800 dark:bg-gray-700 dark:text-gray-300';
        default:
          return 'bg-gray-100 text-gray-800';
      }
    },
    statusLabel(status) {
      switch (status) {
        case 'open':
          return 'Open';
        case 'in-progress':
          return 'In Progress';
        case 'closed':
          return 'Closed';
        default:
          return status;
      }
    },
  },
};
</script>

<style scoped>
/* Optional: Add subtle hover effect on rows */
tr {
  transition: background-color 0.2s ease;
}
</style>