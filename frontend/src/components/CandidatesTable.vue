<template>
  <div class="space-y-4">
    <div class="bg-background-light dark:bg-background-dark rounded-xl border border-gray-200 dark:border-gray-700 overflow-x-auto shadow-sm">
      <table class="w-full min-w-max">
        <thead class="bg-gray-50 dark:bg-gray-900 border-b border-gray-200 dark:border-gray-700">
          <tr>
            <th class="px-3 sm:px-6 py-3 sm:py-4 text-left">
              <span class="text-xs font-semibold text-gray-600 dark:text-gray-400 uppercase tracking-wide">
                Name
              </span>
            </th>
            <th class="px-3 sm:px-6 py-3 sm:py-4 text-left">
              <span class="text-xs font-semibold text-gray-600 dark:text-gray-400 uppercase tracking-wide">
                Match
              </span>
            </th>
            <th class="hidden sm:table-cell px-3 sm:px-6 py-3 sm:py-4 text-left">
              <span class="text-xs font-semibold text-gray-600 dark:text-gray-400 uppercase tracking-wide">
                Email
              </span>
            </th>
            <th class="hidden md:table-cell px-3 sm:px-6 py-3 sm:py-4 text-left">
              <span class="text-xs font-semibold text-gray-600 dark:text-gray-400 uppercase tracking-wide">
                Exp.
              </span>
            </th>
            <th class="hidden lg:table-cell px-3 sm:px-6 py-3 sm:py-4 text-left">
              <span class="text-xs font-semibold text-gray-600 dark:text-gray-400 uppercase tracking-wide">
                Location
              </span>
            </th>
            <th class="hidden lg:table-cell px-3 sm:px-6 py-3 sm:py-4 text-left">
              <span class="text-xs font-semibold text-gray-600 dark:text-gray-400 uppercase tracking-wide">
                Applied
              </span>
            </th>
          </tr>
        </thead>

        <tbody class="divide-y divide-gray-100 dark:divide-gray-800">
          <template v-if="candidates.length === 0">
            <tr class="h-64">
              <td colspan="6" class="text-center text-gray-500 dark:text-gray-400 align-middle">
                <div class="flex flex-col items-center justify-center h-full">
                  <svg class="w-12 h-12 text-gray-300 dark:text-gray-600 mb-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M17 20h5v-2a3 3 0 00-5.856-1.487M15 10a3 3 0 11-6 0 3 3 0 016 0zM6 20a9 9 0 018-8.949M9 20H3v-2a6 6 0 0112 0v2z" />
                  </svg>
                  <p class="text-sm font-medium">No candidates found</p>
                </div>
              </td>
            </tr>
          </template>

          <template v-else>
            <tr
               v-for="candidate in candidates"
               :key="candidate.id"
               @click="openDetailsModal(candidate)"
               class="group hover:bg-gray-50 dark:hover:bg-gray-900/50 cursor-pointer transition-colors duration-150"
             >
               <td class="px-3 sm:px-6 py-3 sm:py-4 whitespace-nowrap">
                 <div class="flex items-center gap-2 sm:gap-3">
                   <div class="w-8 h-8 sm:w-10 sm:h-10 rounded-full bg-gradient-to-br from-blue-400 to-blue-600 flex items-center justify-center text-white text-xs sm:text-sm font-semibold flex-shrink-0">
                     {{ candidate.name.charAt(0).toUpperCase() }}
                   </div>
                   <div class="min-w-0">
                     <p class="link text-xs sm:text-sm font-medium truncate">
                       {{ candidate.name }}
                     </p>
                     <a
                       v-if="candidate.linkedin"
                       :href="candidate.linkedin"
                       target="_blank"
                       rel="noopener noreferrer"
                       @click.stop
                       class="hidden sm:block text-xs text-primary hover:underline"
                     >
                       LinkedIn →
                     </a>
                   </div>
                 </div>
               </td>
               <td class="px-3 sm:px-6 py-3 sm:py-4 whitespace-nowrap">
                 <span class="text-xs sm:text-sm text-text-body font-mono">
                   {{ normalizeScore(candidate.match) }}%
                 </span>
               </td>
               <td class="hidden sm:table-cell px-3 sm:px-6 py-3 sm:py-4 whitespace-nowrap">
                 <a
                   :href="`mailto:${candidate.email}`"
                   @click.stop
                   class="text-xs sm:text-sm text-primary hover:underline truncate"
                 >
                   {{ candidate.email }}
                 </a>
               </td>
               <td class="hidden md:table-cell px-3 sm:px-6 py-3 sm:py-4 whitespace-nowrap">
                 <span class="text-xs sm:text-sm text-text-body font-mono">
                   {{ candidate.experience || '—' }}
                 </span>
               </td>
               <td class="hidden lg:table-cell px-3 sm:px-6 py-3 sm:py-4 whitespace-nowrap">
                 <span class="text-xs sm:text-sm text-text-body">
                   {{ candidate.location || '—' }}
                 </span>
               </td>
               <td class="hidden lg:table-cell px-3 sm:px-6 py-3 sm:py-4 whitespace-nowrap">
                 <span class="text-xs sm:text-sm text-text-muted">
                   {{ formatDate(candidate.appliedDate) }}
                 </span>
               </td>
             </tr>
          </template>
        </tbody>
      </table>
    </div>

    <!-- Candidate Profile Modal -->
    <CandidateProfileModal
      v-if="showDetailsModal"
      :candidate="selectedCandidate"
      @close="closeDetailsModal"
    />
  </div>
</template>

<script>
import { formatDate } from '@/utils/formatters';
import CandidateProfileModal from './CandidateProfileModal.vue';

export default {
  name: 'CandidatesTable',
  components: {
    CandidateProfileModal,
  },
  props: {
    candidates: { type: Array, required: true },
  },
  emits: ['view-candidate'],
  data() {
    return {
      showDetailsModal: false,
      selectedCandidate: null,
    };
  },
  methods: {
    formatDate,
    normalizeScore(score) {
      if (!score && score !== 0) return '—';
      const num = Number(score);
      return Math.round(num > 1 ? num / 100 : num * 100);
    },
    openDetailsModal(candidate) {
      this.selectedCandidate = candidate;
      this.showDetailsModal = true;
    },
    closeDetailsModal() {
      this.showDetailsModal = false;
      this.selectedCandidate = null;
    },
  },
};
</script>
