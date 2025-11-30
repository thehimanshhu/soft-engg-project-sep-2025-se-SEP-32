import { defineStore } from 'pinia';
import apiClient from '@/services/api';  

export const useTicketStore = defineStore('ticketStore', {
  state: () => ({
    tickets: [],  
    loading: false,
  }),

  getters: {
    getTickets: (state) => state.tickets,
    getTicketById: (state) => (id) => state.tickets.find((t) => t.ticket_id == id),
  },

  actions: {
    async fetchTickets() {
      try {
        this.loading = true;
        const res = await apiClient.get('/support/tickets');
        this.tickets = res.data.tickets; 
      } catch (err) {
        console.error("Failed to load tickets:", err);
      } finally {
        this.loading = false;
      }
    },
    async updateTicket(ticket_id, updates) {
      try {
        const res = await apiClient.put( `/support/ticket/${ticket_id}`, updates);
        const index = this.tickets.findIndex(t => t.ticket_id === ticket_id);
        if (index !== -1) {
          this.tickets[index] = { ...this.tickets[index], ...updates };
        }

        return true;

      } catch (err) {
        console.error("Update failed:", err);
        return false;
      }
    }

  }
});