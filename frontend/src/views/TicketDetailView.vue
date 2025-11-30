<template>
  <div class="bg-background-light dark:bg-background-dark min-h-screen">
    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pt-5 pb-8">
      <div v-if="ticket" class="max-w-4xl">
        <div class="mb-6">
          <button @click="$router.go(-1)"
            class="px-4 py-2 bg-gray-300 dark:bg-gray-600 text-gray-800 dark:text-white rounded-lg hover:bg-gray-400 dark:hover:bg-gray-500 transition-colors">
            ← Back
          </button>
        </div>

        <div class="bg-white dark:bg-gray-800 rounded-lg border border-gray-200 dark:border-gray-700 p-6 mb-6">
          <h1 class="text-2xl font-bold text-gray-900 dark:text-white mb-4">
            {{ ticket.subject }}
          </h1>
          <div class="grid md:grid-cols-2 gap-4 mb-4">
            <div>
              <label class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">Status</label>
              <select v-model="editableStatus"
                class="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-800 text-gray-900 dark:text-white">
                <option value="Open">Open</option>
                <option value="In Progress">In Progress</option>
                <option value="Resolved">Resolved</option>
              </select>
            </div>
          </div>
          <button @click="updateTicket" class="btn-primary">
            Update Ticket
          </button>
        </div>
        <div class="card">
          <h2 class="heading-3 mb-4">
            Description
          </h2>
          <p class="text-body mb-4">
            {{ ticket.description }}
          </p>
          <div class="text-sm text-muted">
            <p>Created: {{ formatDate(ticket.created_at) }}</p>
            <p>
              <span>User ID: {{ ticket.sender_id.slice(0, 8) }}...
                <button @click.stop="copyId(ticket.sender_id)"
                  class="text-xs text-gray-500 hover:text-primary underline">
                  <IconCopy class="inline-block w-4 h-4" />
                </button>
              </span>

            </p>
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
import { useTicketStore } from '../stores/ticketStore';
import { toast } from 'vue-sonner';
import { IconCopy } from '@tabler/icons-vue';
export default {
  name: 'TicketDetailView',
  data() {
    return {
      editableStatus: '',
    };
  },
  async mounted() {
    const store = useTicketStore();
    if (!store.tickets.length) {
      await store.fetchTickets();
    }
  },
  components: {
    IconCopy,
  },
  computed: {
    ticket() {
      const ticketStore = useTicketStore();
      return ticketStore.getTicketById(this.$route.params.id);
    },
  },
  watch: {
    ticket: {
      immediate: true,
      handler(newTicket) {
        if (newTicket) {
          this.editableStatus = newTicket.status;
        }
      },
    },
  },
  methods: {
    copyId(id) {
      navigator.clipboard.writeText(id);

      toast.success('User ID copied');
    },

    formatDate(dateString) {
      return new Date(dateString).toLocaleDateString();
    },
    async updateTicket() {
      const store = useTicketStore();  // correct instance

      const success = await store.updateTicket(this.$route.params.id, {
        status: this.editableStatus,
      });

      if (success) {
        toast.success("Ticket updated!");
      } else {
        toast.error("Failed to update ticket");
      }
    }

  },
};
</script>