<template>
  <div class="bg-white dark:bg-gray-800 rounded-xl border border-gray-100 dark:border-gray-600 overflow-hidden">
    <table class="w-full border-collapse">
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

      <tbody class="bg-white dark:bg-gray-800 divide-y divide-gray-100 dark:divide-gray-700">
        <template v-if="candidates.length === 0">
          <tr class="h-[360px]">
            <td colspan="9" class="text-center text-neutral-600 dark:text-gray-400 align-middle">
              No candidates found.
            </td>
          </tr>
        </template>

        <template v-else>
          <tr
            v-for="candidate in candidates"
            :key="candidate.id"
            class="hover:bg-gray-50 dark:hover:bg-gray-700"
          >
            <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-600 dark:text-gray-400">
              <input type="checkbox" class="rounded" />
            </td>
            <td class="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900 dark:text-white">
              <div class="flex items-center">
                <div class="w-8 h-8 rounded-full bg-gray-300 dark:bg-gray-600 mr-3"></div>
                <div>
                  <div class="text-sm font-medium text-gray-900 dark:text-white">
                    {{ candidate.name }}
                  </div>
                  <a
                    :href="candidate.linkedin"
                    target="_blank"
                    class="text-xs text-primary hover:underline"
                  >
                    linkedin.com/in/{{ candidate.id }}
                  </a>
                </div>
              </div>
            </td>
            <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-600 dark:text-gray-400">
              <span
                class="text-sm font-medium"
                :class="
                  candidate.match >= 90
                    ? 'text-emerald-600'
                    : 'text-amber-600'
                "
              >
                {{ candidate.match }}%
              </span>
            </td>
            <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-600 dark:text-gray-400">
              {{ candidate.email }}
            </td>
            <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-600 dark:text-gray-400">
              {{ candidate.experience }} years
            </td>
            <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-600 dark:text-gray-400">
              {{ candidate.location }}
            </td>
            <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-600 dark:text-gray-400">
              {{ formatDate(candidate.appliedDate) }}
            </td>
            <td class="px-6 py-4 whitespace-nowrap">
              <div class="flex flex-wrap gap-1">
                <span
                  v-for="skill in candidate.skills"
                  :key="skill"
                  class="px-2 py-0.5 text-xs rounded-full bg-primary/10 text-primary"
                >
                  {{ skill }}
                </span>
              </div>
            </td>
            <td class="px-6 py-4 whitespace-nowrap text-sm">
              <button
                @click="$emit('view-candidate', candidate)"
                class="btn-secondary text-xs px-3 py-1"
              >
                View
              </button>
            </td>
          </tr>
        </template>
      </tbody>
    </table>
  </div>
</template>

<script>
import { formatDate } from '@/utils/formatters';

export default {
  name: 'CandidatesTable',
  props: {
    candidates: { type: Array, required: true },
  },
  emits: ['view-candidate'],
  methods: {
    formatDate,
  },
};
</script>
