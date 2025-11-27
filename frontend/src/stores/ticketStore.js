import { defineStore } from 'pinia';
import defaultTickets from '@/assets/ticketsData.json';

export const useTicketStore = defineStore('ticketStore', {
  state: () => ({
    tickets: JSON.parse(localStorage.getItem('tickets')) || defaultTickets,
  }),
  getters: {
    getTickets: (state) => state.tickets,
    getTicketById: (state) => (id) =>
      state.tickets.find((ticket) => ticket.id === id),
    groupedTickets: (state) => {
      const groups = {};
      state.tickets.forEach((ticket) => {
        const key = ticket.tags.length > 0 ? ticket.tags[0] : 'untagged';
        if (!groups[key]) groups[key] = [];
        groups[key].push(ticket);
      });
      return groups;
    },
  },
  actions: {
    addTicket(ticket) {
      const newTicket = {
        id: Math.max(0, ...this.tickets.map(t => t.id)) + 1,
        user_id: ticket.user_id,
        subject: ticket.subject,
        description: ticket.description,
        status: 'open',
        tags: [],
        assigned_to: null,
        created_at: new Date().toISOString(),
        updated_at: new Date().toISOString(),
      };
      this.tickets.push(newTicket);
      localStorage.setItem('tickets', JSON.stringify(this.tickets));
    },
    updateTicket(id, updates) {
      const ticket = this.tickets.find((t) => t.id === id);
      if (ticket) {
        Object.assign(ticket, updates, {
          updated_at: new Date().toISOString(),
        });
        localStorage.setItem('tickets', JSON.stringify(this.tickets));
      }
    },
    groupSimilar() {
      // Simple grouping by first tag or keyword in subject
      // For demo, already grouped in getter
    },
  },
});
