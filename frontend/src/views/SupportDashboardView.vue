<template>
  <div class="bg-background-light dark:bg-background-dark min-h-screen">
    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pt-5 pb-8">
      <h1 class="text-3xl font-bold text-gray-900 dark:text-white mb-6">Support Dashboard</h1>

      <!-- Filters -->
      <div class="bg-white dark:bg-gray-800 rounded-lg border border-gray-200 dark:border-gray-700 p-4 mb-6">
        <div class="flex flex-col md:flex-row gap-4">
          <div class="flex-1">
            <input
              type="text"
              placeholder="Search tickets..."
              v-model="searchQuery"
              class="w-full px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-primary"
            />
          </div>
          <div>
            <select
              v-model="selectedCategory"
              class="px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-primary"
            >
              <option value="">Category: All</option>
              <option value="Technical Issue">Technical Issue</option>
              <option value="Account Help">Account Help</option>
              <option value="Application Inquiry">Application Inquiry</option>
            </select>
          </div>
          <div>
            <select
              v-model="selectedPriority"
              class="px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-primary"
            >
              <option value="">Priority: All</option>
              <option value="High">High</option>
              <option value="Medium">Medium</option>
              <option value="Low">Low</option>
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
                <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-300 uppercase tracking-wider">
                  Ticket ID
                </th>
                <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-300 uppercase tracking-wider">
                  Sender
                </th>
                <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-300 uppercase tracking-wider">
                  Category
                </th>
                <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-300 uppercase tracking-wider">
                  Priority
                </th>
                <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-300 uppercase tracking-wider">
                  Subject
                </th>
                <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-300 uppercase tracking-wider">
                  Status
                </th>
                <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-300 uppercase tracking-wider">
                  Date
                </th>
              </tr>
            </thead>
            <tbody class="bg-white dark:bg-gray-800 divide-y divide-gray-200 dark:divide-gray-700">
              <tr
                v-for="ticket in filteredTickets"
                :key="ticket.id"
                class="hover:bg-gray-50 dark:hover:bg-gray-700 cursor-pointer"
                @click="$router.push(`/support/tickets/${ticket.id}`)"
              >
                <td class="px-6 py-4 whitespace-nowrap text-sm font-medium text-primary">
                  #{{ ticket.id }}
                </td>
                <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-900 dark:text-white">
                  {{ ticket.sender }}
                </td>
                <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-600 dark:text-gray-300">
                  {{ ticket.category }}
                </td>
                <td class="px-6 py-4 whitespace-nowrap">
                  <span
                    class="inline-flex items-center px-3 py-1 rounded-full text-xs font-medium"
                    :class="priorityClass(ticket.priority)"
                  >
                    {{ ticket.priority }}
                  </span>
                </td>
                <td class="px-6 py-4 text-sm text-gray-900 dark:text-white">
                  {{ ticket.subject }}
                </td>
                <td class="px-6 py-4 whitespace-nowrap">
                  <span
                    class="inline-flex items-center px-3 py-1 rounded-full text-xs font-medium"
                    :class="statusClass(ticket.status)"
                  >
                    {{ statusLabel(ticket.status) }}
                  </span>
                </td>
                <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-500 dark:text-gray-400">
                  {{ formatDate(ticket.date) }}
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
export default {
  name: 'SupportDashboardView',
  data() {
    return {
      searchQuery: '',
      selectedCategory: '',
      selectedPriority: '',
      tickets: [
        {
          id: 12345,
          sender: 'John Doe (Applicant)',
          category: 'Technical Issue',
          priority: 'High',
          subject: "Can't upload my resume",
          status: 'open',
          date: '2023-10-27',
        },
        {
          id: 12346,
          sender: 'HR Department',
          category: 'Account Help',
          priority: 'Medium',
          subject: 'Password reset required',
          status: 'in-progress',
          date: '2023-10-27',
        },
        {
          id: 12347,
          sender: 'Jane Roe (Applicant)',
          category: 'Application Inquiry',
          priority: 'Low',
          subject: 'Question about job description',
          status: 'closed',
          date: '2023-10-26',
        },
        {
          id: 12348,
          sender: 'HR Department',
          category: 'Technical Issue',
          priority: 'High',
          subject: 'System access issue',
          status: 'open',
          date: '2023-10-26',
        },
        {
          id: 12349,
          sender: 'Sam Wilson (Applicant)',
          category: 'Account Help',
          priority: 'Medium',
          subject: 'Unable to log in',
          status: 'open',
          date: '2023-10-25',
        },
      ],
    };
  },
  computed: {
    filteredTickets() {
      return this.tickets.filter((ticket) => {
        const matchesSearch =
          !this.searchQuery ||
          ticket.subject.toLowerCase().includes(this.searchQuery.toLowerCase()) ||
          ticket.sender.toLowerCase().includes(this.searchQuery.toLowerCase()) ||
          ticket.id.toString().includes(this.searchQuery);

        const matchesCategory = !this.selectedCategory || ticket.category === this.selectedCategory;
        const matchesPriority = !this.selectedPriority || ticket.priority === this.selectedPriority;

        return matchesSearch && matchesCategory && matchesPriority;
      });
    },
  },
  methods: {
    formatDate(dateString) {
      const date = new Date(dateString);
      const year = date.getFullYear();
      const month = String(date.getMonth() + 1).padStart(2, '0');
      const day = String(date.getDate()).padStart(2, '0');
      return `${year}-${month}-${day}`;
    },
    priorityClass(priority) {
      switch (priority) {
        case 'High':
          return 'bg-red-100 text-red-800 dark:bg-red-900 dark:text-red-200';
        case 'Medium':
          return 'bg-yellow-100 text-yellow-800 dark:bg-yellow-900 dark:text-yellow-200';
        case 'Low':
          return 'bg-green-100 text-green-800 dark:bg-green-900 dark:text-green-200';
        default:
          return 'bg-gray-100 text-gray-800 dark:bg-gray-700 dark:text-gray-300';
      }
    },
    statusClass(status) {
      switch (status) {
        case 'open':
          return 'bg-yellow-100 text-yellow-800 dark:bg-yellow-900 dark:text-yellow-200';
        case 'in-progress':
          return 'bg-blue-100 text-blue-800 dark:bg-blue-900 dark:text-blue-200';
        case 'closed':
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