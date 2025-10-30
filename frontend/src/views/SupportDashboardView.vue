<template>
  <div class="bg-background-light dark:bg-background-dark min-h-screen">
    <AppHeader />
    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      <h1 class="text-3xl font-bold text-gray-900 dark:text-white mb-6">Support Dashboard</h1>

      <div class="grid md:grid-cols-3 gap-6 mb-8">
        <div class="bg-white dark:bg-gray-800 rounded-lg border border-gray-200 dark:border-gray-700 p-6">
          <h3 class="text-lg font-semibold text-gray-900 dark:text-white mb-2">Total Tickets</h3>
          <p class="text-3xl font-bold text-primary">{{ totalTickets }}</p>
        </div>
        <div class="bg-white dark:bg-gray-800 rounded-lg border border-gray-200 dark:border-gray-700 p-6">
          <h3 class="text-lg font-semibold text-gray-900 dark:text-white mb-2">Open Tickets</h3>
          <p class="text-3xl font-bold text-yellow-600">{{ openTickets }}</p>
        </div>
        <div class="bg-white dark:bg-gray-800 rounded-lg border border-gray-200 dark:border-gray-700 p-6">
          <h3 class="text-lg font-semibold text-gray-900 dark:text-white mb-2">Resolved Tickets</h3>
          <p class="text-3xl font-bold text-green-600">{{ resolvedTickets }}</p>
        </div>
      </div>

      <div class="bg-white dark:bg-gray-800 rounded-lg border border-gray-200 dark:border-gray-700 p-6">
        <div class="flex justify-between items-center mb-4">
          <h2 class="text-xl font-semibold text-gray-900 dark:text-white">Recent Tickets</h2>
          <router-link
            to="/support/tickets"
            class="px-4 py-2 bg-primary text-white rounded-lg hover:bg-primary/90 transition-colors"
          >
            View All Tickets
          </router-link>
        </div>
        <div v-if="recentTickets.length === 0" class="text-center py-8">
          <p class="text-gray-500 dark:text-gray-400">No tickets yet.</p>
        </div>
        <div v-else class="space-y-4">
          <div
            v-for="ticket in recentTickets"
            :key="ticket.id"
            class="border border-gray-200 dark:border-gray-700 rounded-lg p-4 hover:bg-gray-50 dark:hover:bg-gray-700 cursor-pointer"
            @click="$router.push(`/support/tickets/${ticket.id}`)"
          >
            <div class="flex justify-between items-start">
              <div>
                <h3 class="font-semibold text-gray-900 dark:text-white">{{ ticket.subject }}</h3>
                <p class="text-sm text-gray-600 dark:text-gray-400 mt-1">{{ ticket.description.slice(0, 100) }}...</p>
                <div class="flex items-center gap-2 mt-2">
                  <span
                    class="px-2 py-1 text-xs rounded-full"
                    :class="statusClass(ticket.status)"
                  >
                    {{ ticket.status }}
                  </span>
                  <span v-if="ticket.tags.length > 0" class="text-xs text-gray-500 dark:text-gray-400">
                    Tags: {{ ticket.tags.join(', ') }}
                  </span>
                </div>
              </div>
              <div class="text-right text-sm text-gray-500 dark:text-gray-400">
                {{ formatDate(ticket.created_at) }}
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import AppHeader from '../components/AppHeader.vue';
import { useTicketStore } from '../stores/ticketStore';

export default {
  name: 'SupportDashboardView',
  components: {
    AppHeader,
  },
  computed: {
    totalTickets() {
      return this.ticketStore.getTickets.length;
    },
    openTickets() {
      return this.ticketStore.getTickets.filter(t => t.status === 'open').length;
    },
    resolvedTickets() {
      return this.ticketStore.getTickets.filter(t => t.status === 'resolved').length;
    },
    recentTickets() {
      return this.ticketStore.getTickets.slice(0, 5);
    },
    ticketStore() {
      return useTicketStore();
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
  },
};
</script>
