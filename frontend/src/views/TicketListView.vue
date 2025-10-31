<template>
  <div class="bg-background-light dark:bg-background-dark min-h-screen">
    <AppHeader />
    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      <div class="flex justify-between items-center mb-6">
        <h1 class="text-3xl font-bold text-gray-900 dark:text-white">
          All Tickets
        </h1>
        <button
          @click="groupSimilar"
          class="px-4 py-2 bg-primary text-white rounded-lg hover:bg-primary/90 transition-colors"
        >
          Group Similar
        </button>
      </div>

      <!-- Filters -->
      <div class="mb-6 flex gap-4">
        <select
          v-model="statusFilter"
          class="px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-800 text-gray-900 dark:text-white"
        >
          <option value="">All Statuses</option>
          <option value="open">Open</option>
          <option value="in-progress">In Progress</option>
          <option value="resolved">Resolved</option>
        </select>
        <input
          v-model="searchQuery"
          type="text"
          placeholder="Search tickets..."
          class="input"
        />
      </div>

      <!-- Tickets List -->
      <div
        v-if="!groupedView"
        class="bg-white dark:bg-gray-800 rounded-lg border border-gray-200 dark:border-gray-700 overflow-hidden"
      >
        <table class="w-full">
          <thead class="bg-gray-50 dark:bg-gray-700">
            <tr>
              <th
                class="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-300 uppercase tracking-wider"
              >
                Subject
              </th>
              <th
                class="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-300 uppercase tracking-wider"
              >
                Status
              </th>
              <th
                class="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-300 uppercase tracking-wider"
              >
                Tags
              </th>
              <th
                class="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-300 uppercase tracking-wider"
              >
                Created
              </th>
            </tr>
          </thead>
          <tbody
            class="bg-white dark:bg-gray-800 divide-y divide-gray-200 dark:divide-gray-700"
          >
            <tr
              v-for="ticket in filteredTickets"
              :key="ticket.id"
              class="hover:bg-gray-50 dark:hover:bg-gray-700 cursor-pointer"
              @click="$router.push(`/support/tickets/${ticket.id}`)"
            >
              <td
                class="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900 dark:text-white"
              >
                {{ ticket.subject }}
              </td>
              <td class="px-6 py-4 whitespace-nowrap">
                <span
                  class="px-2 inline-flex text-xs leading-5 font-semibold rounded-full"
                  :class="statusClass(ticket.status)"
                >
                  {{ ticket.status }}
                </span>
              </td>
              <td
                class="px-6 py-4 whitespace-nowrap text-sm text-gray-500 dark:text-gray-400"
              >
                {{ ticket.tags.join(', ') }}
              </td>
              <td
                class="px-6 py-4 whitespace-nowrap text-sm text-gray-500 dark:text-gray-400"
              >
                {{ formatDate(ticket.created_at) }}
              </td>
            </tr>
          </tbody>
        </table>
        <div v-if="filteredTickets.length === 0" class="text-center py-12">
          <p class="text-gray-500 dark:text-gray-400">No tickets found.</p>
        </div>
      </div>

      <!-- Grouped View -->
      <div v-else class="space-y-6">
        <div
          v-for="(tickets, group) in groupedTickets"
          :key="group"
          class="bg-white dark:bg-gray-800 rounded-lg border border-gray-200 dark:border-gray-700 p-6"
        >
          <h3 class="text-lg font-semibold text-gray-900 dark:text-white mb-4">
            {{ group }} ({{ tickets.length }} tickets)
          </h3>
          <div class="space-y-3">
            <div
              v-for="ticket in tickets"
              :key="ticket.id"
              class="border border-gray-200 dark:border-gray-700 rounded-lg p-4 hover:bg-gray-50 dark:hover:bg-gray-700 cursor-pointer"
              @click="$router.push(`/support/tickets/${ticket.id}`)"
            >
              <div class="flex justify-between items-start">
                <div>
                  <h4 class="font-semibold text-gray-900 dark:text-white">
                    {{ ticket.subject }}
                  </h4>
                  <p class="text-sm text-gray-600 dark:text-gray-400 mt-1">
                    {{ ticket.description.slice(0, 100) }}...
                  </p>
                  <div class="flex items-center gap-2 mt-2">
                    <span
                      class="px-2 py-1 text-xs rounded-full"
                      :class="statusClass(ticket.status)"
                    >
                      {{ ticket.status }}
                    </span>
                  </div>
                </div>
                <div
                  class="text-right text-sm text-gray-500 dark:text-gray-400"
                >
                  {{ formatDate(ticket.created_at) }}
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <div class="mt-4">
        <button
          v-if="groupedView"
          @click="groupedView = false"
          class="px-4 py-2 bg-gray-300 dark:bg-gray-600 text-gray-800 dark:text-white rounded-lg hover:bg-gray-400 dark:hover:bg-gray-500 transition-colors"
        >
          Back to List View
        </button>
      </div>
    </div>
  </div>
</template>

<script>
import AppHeader from '../components/AppHeader.vue';
import { useTicketStore } from '../stores/ticketStore';

export default {
  name: 'TicketListView',
  components: {
    AppHeader,
  },
  data() {
    return {
      statusFilter: '',
      searchQuery: '',
      groupedView: false,
    };
  },
  computed: {
    ticketStore() {
      return useTicketStore();
    },
    filteredTickets() {
      let tickets = this.ticketStore.getTickets;
      if (this.statusFilter) {
        tickets = tickets.filter((t) => t.status === this.statusFilter);
      }
      if (this.searchQuery) {
        const query = this.searchQuery.toLowerCase();
        tickets = tickets.filter(
          (t) =>
            t.subject.toLowerCase().includes(query) ||
            t.description.toLowerCase().includes(query) ||
            t.tags.some((tag) => tag.toLowerCase().includes(query))
        );
      }
      return tickets;
    },
    groupedTickets() {
      return this.ticketStore.groupedTickets;
    },
  },
  methods: {
    formatDate(dateString) {
      return new Date(dateString).toLocaleDateString();
    },
    statusClass(status) {
      switch (status) {
        case 'open':
          return 'bg-yellow-100 text-yellow-800';
        case 'in-progress':
          return 'bg-blue-100 text-blue-800';
        case 'resolved':
          return 'bg-green-100 text-green-800';
        default:
          return 'bg-gray-100 text-gray-800';
      }
    },
    groupSimilar() {
      this.ticketStore.groupSimilar();
      this.groupedView = true;
    },
  },
};
</script>
