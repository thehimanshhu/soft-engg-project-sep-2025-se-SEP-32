<template>
  <div class="bg-background-light dark:bg-background-dark min-h-screen">
    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pt-6 pb-12">

      <!-- Back Button -->
      <button @click="goBack" class="btn-secondary mb-6 flex items-center text-sm">
        <svg class="w-4 h-4 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 19l-7-7 7-7"></path>
        </svg>
        Back
      </button>

      <!-- Job Header -->
      <div class="mb-8">
        <h1 class="text-3xl font-bold text-gray-900 dark:text-white mb-2">{{ job.title }}</h1>
        <div class="flex flex-wrap gap-2 text-sm">
          <span class="px-3 py-1 rounded-full bg-gray-100 dark:bg-gray-800 text-gray-700 dark:text-gray-300">
            Level: {{ job.level || 'Senior' }}
          </span>
          <span v-for="skill in job.requiredSkills" :key="skill"
            class="px-3 py-1 rounded-full bg-primary/10 text-primary dark:bg-primary/20">
            {{ skill }}
          </span>
        </div>
      </div>

      <!-- TABS – YOUR EXACT STYLING -->
      <TabGroup as="div">
        <TabList class="relative flex mb-8 border-b border-border/50 dark:border-border-dark/50 space-x-8">
          <Tab v-slot="{ selected }" as="template">
            <button
              class="relative inline-flex items-center justify-center pb-2 text-lg font-semibold font-display tracking-tight focus:outline-none transition-colors"
              :class="selected
                ? 'text-black dark:text-white border-b-2 border-black dark:border-white'
                : 'text-gray-400 dark:text-gray-400 hover:text-gray-600 dark:hover:text-gray-300'
              "
            >
              Candidates
            </button>
          </Tab>

          <Tab v-slot="{ selected }" as="template">
            <button
              class="relative inline-flex items-center justify-center pb-2 text-lg font-semibold font-display tracking-tight focus:outline-none transition-colors"
              :class="selected
                ? 'text-black dark:text-white border-b-2 border-black dark:border-white'
                : 'text-gray-400 dark:text-gray-400 hover:text-gray-600 dark:hover:text-gray-300'
              "
            >
              AI Screening
            </button>
          </Tab>

          <Tab v-slot="{ selected }" as="template">
            <button
              class="relative inline-flex items-center justify-center pb-2 text-lg font-semibold font-display tracking-tight focus:outline-none transition-colors"
              :class="selected
                ? 'text-black dark:text-white border-b-2 border-black dark:border-white'
                : 'text-gray-400 dark:text-gray-400 hover:text-gray-600 dark:hover:text-gray-300'
              "
            >
              Interviews
            </button>
          </Tab>
        </TabList>

        <!-- Tab Panels -->
        <TabPanels>
          <TabPanel>
            <!-- Candidates Table -->
            <div class="bg-white dark:bg-gray-800 rounded-lg shadow overflow-hidden">
              <table class="w-full">
                <thead class="bg-gray-50 dark:bg-gray-700">
                  <tr>
                    <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-300 uppercase tracking-wider">
                      <input type="checkbox" class="rounded" />
                    </th>
                    <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-300 uppercase tracking-wider">
                      Candidate Name
                    </th>
                    <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-300 uppercase tracking-wider">
                      Match %
                    </th>
                    <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-300 uppercase tracking-wider">
                      Email
                    </th>
                    <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-300 uppercase tracking-wider">
                      Experience
                    </th>
                    <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-300 uppercase tracking-wider">
                      Location
                    </th>
                    <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-300 uppercase tracking-wider">
                      Applied Date
                    </th>
                    <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-300 uppercase tracking-wider">
                      Skills
                    </th>
                    <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-300 uppercase tracking-wider">
                      Action
                    </th>
                  </tr>
                </thead>
                <tbody class="divide-y divide-gray-200 dark:divide-gray-700">
                  <tr v-for="candidate in candidates" :key="candidate.id" class="hover:bg-gray-50 dark:hover:bg-gray-700">
                    <td class="px-6 py-4 whitespace-nowrap">
                      <input type="checkbox" class="rounded" />
                    </td>
                    <td class="px-6 py-4 whitespace-nowrap">
                      <div class="flex items-center">
                        <div class="w-8 h-8 rounded-full bg-gray-300 dark:bg-gray-600 mr-3"></div>
                        <div>
                          <div class="text-sm font-medium text-gray-900 dark:text-white">{{ candidate.name }}</div>
                          <a :href="candidate.linkedin" target="_blank"
                             class="text-xs text-primary hover:underline">linkedin.com/in/{{ candidate.id }}</a>
                        </div>
                      </div>
                    </td>
                    <td class="px-6 py-4 whitespace-nowrap">
                      <span class="text-sm font-medium" :class="candidate.match >= 90 ? 'text-emerald-600' : 'text-amber-600'">
                        {{ candidate.match }}%
                      </span>
                    </td>
                    <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-600 dark:text-gray-300">
                      {{ candidate.email }}
                    </td>
                    <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-600 dark:text-gray-300">
                      {{ candidate.experience }} years
                    </td>
                    <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-600 dark:text-gray-300">
                      {{ candidate.location }}
                    </td>
                    <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-600 dark:text-gray-300">
                      {{ formatDate(candidate.appliedDate) }}
                    </td>
                    <td class="px-6 py-4 whitespace-nowrap">
                      <div class="flex flex-wrap gap-1">
                        <span v-for="skill in candidate.skills" :key="skill"
                          class="px-2 py-0.5 text-xs rounded-full bg-primary/10 text-primary">
                          {{ skill }}
                        </span>
                      </div>
                    </td>
                    <td class="px-6 py-4 whitespace-nowrap">
                      <button class="text-sm text-primary hover:underline">View</button>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
          </TabPanel>

          <TabPanel>
            <div class="text-center py-12 text-gray-500 dark:text-gray-400">
              AI Screening coming soon...
            </div>
          </TabPanel>

          <TabPanel>
            <div class="text-center py-12 text-gray-500 dark:text-gray-400">
              Interviews coming soon...
            </div>
          </TabPanel>
        </TabPanels>
      </TabGroup>

    </div>
  </div>
</template>

<script>
import { useAuthStore } from '../stores/authStore';
import { formatDate } from '@/utils/formatters';
import jobsData from '@/assets/jobs.json';
import { TabGroup, TabList, Tab, TabPanels, TabPanel } from '@headlessui/vue';

// Mock candidates
const mockCandidates = [
  {
    id: 'liam-johnson',
    name: 'Liam Johnson',
    linkedin: 'https://linkedin.com/in/liamjohnson',
    match: 92,
    email: 'liam.j@example.com',
    experience: 8,
    location: 'San Francisco',
    appliedDate: '2024-06-25',
    skills: ['Python', 'Data Science', 'SQL'],
  },
  {
    id: 'olivia-chen',
    name: 'Olivia Chen',
    linkedin: 'https://linkedin.com/in/oliviachen',
    match: 88,
    email: 'olivia.c@example.com',
    experience: 6,
    location: 'New York',
    appliedDate: '2024-06-24',
    skills: ['Python', 'SQL'],
  },
];

export default {
  name: 'JobDetailView',
  components: {
    TabGroup,
    TabList,
    Tab,
    TabPanels,
    TabPanel,
  },
  data() {
    return {
      candidates: mockCandidates,
    };
  },
  computed: {
    authStore() {
      return useAuthStore();
    },
    job() {
      const jobId = parseInt(this.$route.params.id, 10);
      return jobsData.find(j => j.id === jobId) || {};
    },
  },
  methods: {
    goBack() {
      const from = this.$route.path.includes('/explore') ? '/explore' : '/jobs';
      this.$router.push(from);
    },
    formatDate,
  },
};
</script>

<style scoped>
/* Optional: ensure font-display is loaded */
.font-display {
  font-family: var(--font-display, ui-sans-serif, system-ui, sans-serif);
}
</style>