import { defineStore } from 'pinia';

export const useTicketStore = defineStore('ticketStore', {
  state: () => ({
    tickets: JSON.parse(localStorage.getItem('tickets')) || [
      {
        id: 1,
        user_id: 1,
        subject: 'Login issue with email',
        description: 'I cannot log in using my email. It says invalid credentials.',
        status: 'open',
        tags: ['auth', 'login'],
        assigned_to: null,
        created_at: '2025-10-31T10:00:00Z',
        updated_at: '2025-10-31T10:00:00Z',
      },
      {
        id: 2,
        user_id: 2,
        subject: 'Job application not submitting',
        description: 'When I try to apply for a job, the form doesn\'t submit.',
        status: 'in-progress',
        tags: ['jobs', 'application'],
        assigned_to: 'support1',
        created_at: '2025-10-30T14:00:00Z',
        updated_at: '2025-10-31T09:00:00Z',
      },
      {
        id: 3,
        user_id: 3,
        subject: 'Profile update not saving',
        description: 'Changes to my profile are not being saved.',
        status: 'resolved',
        tags: ['profile'],
        assigned_to: 'support2',
        created_at: '2025-10-29T16:00:00Z',
        updated_at: '2025-10-30T12:00:00Z',
      },
      {
        id: 4,
        user_id: 1,
        subject: 'Password reset not working',
        description: 'I requested a password reset but didn\'t receive the email.',
        status: 'open',
        tags: ['auth', 'password'],
        assigned_to: null,
        created_at: '2025-10-31T08:00:00Z',
        updated_at: '2025-10-31T08:00:00Z',
      },
      {
        id: 5,
        user_id: 4,
        subject: 'Dashboard not loading',
        description: 'My dashboard is stuck on loading screen.',
        status: 'open',
        tags: ['dashboard'],
        assigned_to: null,
        created_at: '2025-10-31T11:00:00Z',
        updated_at: '2025-10-31T11:00:00Z',
      },
    ],
  }),
  getters: {
    getTickets: (state) => state.tickets,
    getTicketById: (state) => (id) => state.tickets.find(ticket => ticket.id === id),
    groupedTickets: (state) => {
      const groups = {};
      state.tickets.forEach(ticket => {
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
        id: Date.now(),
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
      const ticket = this.tickets.find(t => t.id === id);
      if (ticket) {
        Object.assign(ticket, updates, { updated_at: new Date().toISOString() });
        localStorage.setItem('tickets', JSON.stringify(this.tickets));
      }
    },
    groupSimilar() {
      // Simple grouping by first tag or keyword in subject
      // For demo, already grouped in getter
    },
  },
});
