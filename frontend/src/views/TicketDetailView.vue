<template>
  <div class="bg-background-light dark:bg-background-dark min-h-screen">
    <AppHeader />
    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      <div v-if="ticket" class="max-w-4xl">
        <div class="mb-6">
          <button
            @click="$router.go(-1)"
            class="px-4 py-2 bg-gray-300 dark:bg-gray-600 text-gray-800 dark:text-white rounded-lg hover:bg-gray-400 dark:hover:bg-gray-500 transition-colors"
          >
            ← Back
          </button>
        </div>

        <div class="bg-white dark:bg-gray-800 rounded-lg border border-gray-200 dark:border-gray-700 p-6 mb-6">
          <h1 class="text-2xl font-bold text-gray-900 dark:text-white mb-4">{{ ticket.subject }}</h1>
          <div class="grid md:grid-cols-2 gap-4 mb-4">
            <div>
              <label class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">Status</label>
              <select
                v-model="editableStatus"
                class="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-800 text-gray-900 dark:text-white"
              >
                <option value="open">Open</option>
                <option value="in-progress">In Progress</option>
                <option value="resolved">Resolved</option>
              </select>
            </div>
            <div>
              <label class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">Assigned To</label>
              <input
                v-model="editableAssignedTo"
                type="text"
                class="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-800 text-gray-900 dark:text-white"
              />
            </div>
          </div>
          <div class="mb-4">
            <label class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">Tags (comma-separated)</label>
            <input
              v-model="editableTags"
              type="text"
              class="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-800 text-gray-900 dark:text-white"
            />
          </div>
          <button
            @click="updateTicket"
            class="px-4 py-2 bg-primary text-white rounded-lg hover:bg-primary/90 transition-colors"
          >
            Update Ticket
          </button>
        </div>

        <div class="bg-white dark:bg-gray-800 rounded-lg border border-gray-200 dark:border-gray-700 p-6">
          <h2 class="text-xl font-semibold text-gray-900 dark:text-white mb-4">Description</h2>
          <p class="text-gray-700 dark:text-gray-300 mb-4">{{ ticket.description }}</p>
          <div class="text-sm text-gray-500 dark:text-gray-400">
            <p>Created: {{ formatDate(ticket.created_at) }}</p>
            <p>Last Updated: {{ formatDate(ticket.updated_at) }}</p>
            <p>User ID: {{ ticket.user_id }}</p>
          </div>
        </div>
      </div>
      <div v-else class="text-center py-12">
        <p class="text-gray-500 dark:text-gray-400">Ticket not found.</p>
      </div>
    </div>
  </div>
</template>

<script>
import AppHeader from '../components/AppHeader.vue';
import { useTicketStore } from '../stores/ticketStore';

export default {
  name: 'TicketDetailView',
  components: {
    AppHeader,
  },
  data() {
    return {
      editableStatus: '',
      editableAssignedTo: '',
      editableTags: '',
    };
  },
  computed: {
    ticket() {
      const ticketStore = useTicketStore();
      return ticketStore.getTicketById(parseInt(this.$route.params.id));
    },
  },
  watch: {
    ticket: {
      immediate: true,
      handler(newTicket) {
        if (newTicket) {
          this.editableStatus = newTicket.status;
          this.editableAssignedTo = newTicket.assigned_to || '';
          this.editableTags = newTicket.tags.join(', ');
        }
      },
    },
  },
  methods: {
    formatDate(dateString) {
      return new Date(dateString).toLocaleDateString();
    },
    updateTicket() {
      const ticketStore = useTicketStore();
      const updates = {
        status: this.editableStatus,
        assigned_to: this.editableAssignedTo || null,
        tags: this.editableTags.split(',').map(tag => tag.trim()).filter(tag => tag),
      };
      ticketStore.updateTicket(parseInt(this.$route.params.id), updates);
      // Could show success message
    },
  },
};
</script>
