<template>
  <TransitionRoot appear :show="open" as="template">
    <Dialog as="div" class="relative z-50" @close="$emit('close')">
      <!-- Backdrop with blur -->
      <TransitionChild
        as="template"
        enter="ease-out duration-300"
        enter-from="opacity-0"
        enter-to="opacity-100"
        leave="ease-in duration-200"
        leave-from="opacity-100"
        leave-to="opacity-0"
      >
        <div class="fixed inset-0 bg-black/30 backdrop-blur-sm" />
      </TransitionChild>

      <!-- Modal container -->
      <div class="fixed inset-0 overflow-y-auto">
        <div class="flex min-h-full items-center justify-center p-4">
          <TransitionChild
            as="template"
            enter="ease-out duration-300"
            enter-from="opacity-0 scale-95"
            enter-to="opacity-100 scale-100"
            leave="ease-in duration-200"
            leave-from="opacity-100 scale-100"
            leave-to="opacity-0 scale-95"
          >
            <DialogPanel
              class="w-full max-w-4xl rounded-3xl bg-white p-8 shadow-lg dark:bg-neutral-900 max-h-[90vh] overflow-y-auto"
            >
              <!-- Header -->
              <div class="flex items-center justify-between mb-8">
                <div class="flex items-center gap-4">
                  <div class="w-14 h-14 rounded-full bg-gradient-to-br from-blue-400 to-blue-600"></div>
                  <div>
                    <DialogTitle class="text-2xl font-semibold text-gray-900 dark:text-white">
                      {{ candidate.name }}
                    </DialogTitle>
                    <p class="text-sm text-gray-600 dark:text-gray-400 mt-1">{{ candidate.email }}</p>
                  </div>
                </div>
                <button
                  @click="$emit('close')"
                  class="text-gray-500 hover:text-gray-700 dark:text-gray-400 dark:hover:text-gray-200 transition-colors"
                >
                  <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
                  </svg>
                </button>
              </div>

              <!-- Content -->
              <div class="space-y-6">
                <!-- Loading State -->
                <div v-if="loading" class="flex justify-center py-12">
                  <div class="animate-spin rounded-full h-8 w-8 border-b-2 border-primary"></div>
                </div>

                <!-- Error State -->
                <div v-else-if="error" class="bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 rounded-lg p-4">
                  <p class="text-red-600 dark:text-red-400">{{ error }}</p>
                </div>

                <!-- Profile Data -->
                <template v-else-if="profile">
                  <!-- Quick Stats -->
                  <div class="grid grid-cols-3 gap-4 mb-6">
                    <div class="card p-4 flex flex-col justify-between">
                      <p class="text-xs text-gray-600 dark:text-gray-400 uppercase tracking-wider font-medium">Match Score</p>
                      <p class="text-2xl font-bold text-gray-700 dark:text-white mt-3">
                        {{ normalizeScore(candidate.match) }}
                      </p>
                    </div>
                    <div class="card p-4 flex flex-col justify-between">
                      <p class="text-xs text-gray-600 dark:text-gray-400 uppercase tracking-wider font-medium">Experience</p>
                      <p class="text-2xl font-bold text-gray-700 dark:text-white mt-3">
                        {{ profile.profile.experience || candidate.experience || 'N/A' }} yrs
                      </p>
                    </div>
                    <div class="card p-4 flex flex-col justify-between">
                      <p class="text-xs text-gray-600 dark:text-gray-400 uppercase tracking-wider font-medium">Location</p>
                      <p class="text-lg font-bold text-gray-700 dark:text-white mt-3">
                        {{ candidate.location || 'N/A' }}
                      </p>
                    </div>
                  </div>

                  <!-- Professional Summary -->
                  <div v-if="profile.profile.professional_summary" class="border-l-4 border-primary bg-gray-50 dark:bg-neutral-800/50 p-4 rounded-r-lg">
                    <h3 class="text-sm font-semibold text-gray-900 dark:text-white mb-2">Professional Summary</h3>
                    <p class="text-sm text-gray-700 dark:text-gray-300 leading-relaxed">
                      {{ profile.profile.professional_summary }}
                    </p>
                  </div>

                  <!-- Skills -->
                  <div v-if="candidate.skills && candidate.skills.length > 0">
                    <h3 class="text-lg font-semibold text-gray-900 dark:text-white mb-4">Skills</h3>
                    <div class="flex flex-wrap gap-2">
                      <span
                        v-for="skill in candidate.skills"
                        :key="skill"
                        class="px-3 py-1.5 rounded-full bg-blue-100 dark:bg-blue-900/30 text-blue-700 dark:text-blue-300 text-sm font-medium"
                      >
                        {{ skill }}
                      </span>
                    </div>
                  </div>

                  <!-- Education -->
                  <div v-if="profile.profile.education && profile.profile.education.length > 0">
                    <h3 class="text-lg font-semibold text-gray-900 dark:text-white mb-4">Education</h3>
                    <div class="space-y-3">
                      <div
                        v-for="(edu, idx) in profile.profile.education"
                        :key="idx"
                        class="border border-gray-200 dark:border-neutral-700 rounded-2xl p-5 bg-gray-50/50 dark:bg-neutral-800/30"
                      >
                        <div class="flex items-start justify-between">
                          <div>
                            <h4 class="font-medium text-gray-900 dark:text-white">
                              {{ edu.degree || edu.program || 'Degree' }}
                            </h4>
                            <p class="text-sm text-gray-600 dark:text-gray-400">
                              {{ edu.institution || edu.school || '' }}
                            </p>
                            <p v-if="edu.field_of_study" class="text-xs text-gray-500 dark:text-gray-500 mt-1">
                              {{ edu.field_of_study }}
                            </p>
                          </div>
                          <span v-if="edu.year" class="text-sm font-medium text-gray-600 dark:text-gray-400">
                            {{ edu.year }}
                          </span>
                        </div>
                      </div>
                    </div>
                  </div>

                  <!-- Professional Experience -->
                  <div v-if="profile.profile.professional_experience && profile.profile.professional_experience.length > 0">
                    <h3 class="text-lg font-semibold text-gray-900 dark:text-white mb-4">Professional Experience</h3>
                    <div class="space-y-4">
                      <div
                        v-for="(exp, idx) in profile.profile.professional_experience"
                        :key="idx"
                        class="border border-gray-200 dark:border-neutral-700 rounded-2xl p-5 bg-gray-50/50 dark:bg-neutral-800/30"
                      >
                        <div class="flex items-start justify-between mb-2">
                          <div>
                            <h4 class="font-medium text-gray-900 dark:text-white">
                              {{ exp.title || exp.position || 'Position' }}
                            </h4>
                            <p class="text-sm text-gray-600 dark:text-gray-400">
                              {{ exp.organization || exp.company || '' }}
                            </p>
                          </div>
                          <span class="text-xs font-medium text-gray-500 dark:text-gray-400 whitespace-nowrap ml-2">
                            {{ formatDateRange(exp.start_date, exp.end_date) }}
                          </span>
                        </div>
                        <p v-if="exp.summary || exp.description" class="text-sm text-gray-600 dark:text-gray-400 mt-2">
                          {{ exp.summary || exp.description }}
                        </p>
                        <p v-if="exp.location" class="text-xs text-gray-500 dark:text-gray-500 mt-2">
                          📍 {{ exp.location }}
                        </p>
                      </div>
                    </div>
                  </div>

                  <!-- Projects -->
                  <div
                    v-if="
                      profile.profile.projects &&
                      (Array.isArray(profile.profile.projects)
                        ? profile.profile.projects.length > 0
                        : profile.profile.projects.toString().trim())
                    "
                  >
                    <h3 class="text-lg font-semibold text-gray-900 dark:text-white mb-4">Projects</h3>
                    <div class="space-y-4">
                      <div
                        v-for="(proj, idx) in Array.isArray(profile.profile.projects)
                          ? profile.profile.projects
                          : profile.profile.projects
                              .split(';')
                              .map((p) => p.trim())
                              .filter((p) => p)"
                        :key="idx"
                        class="border border-gray-200 dark:border-neutral-700 rounded-2xl p-5 bg-gray-50/50 dark:bg-neutral-800/30"
                      >
                        <div v-if="typeof proj === 'object' && (proj.name || proj.title)">
                          <h4 class="font-medium text-gray-900 dark:text-white">
                            {{ proj.name || proj.title }}
                          </h4>
                          <p v-if="proj.summary || proj.description" class="text-sm text-gray-600 dark:text-gray-400 mt-2">
                            {{ proj.summary || proj.description }}
                          </p>
                          <div v-if="proj.technologies && proj.technologies.length > 0" class="flex flex-wrap gap-1 mt-2">
                            <span
                              v-for="tech in proj.technologies"
                              :key="tech"
                              class="px-2 py-1 text-xs rounded bg-gray-200 dark:bg-gray-700 text-gray-800 dark:text-gray-200"
                            >
                              {{ tech }}
                            </span>
                          </div>
                        </div>
                        <div v-else class="text-sm text-gray-600 dark:text-gray-400">
                          {{ proj }}
                        </div>
                      </div>
                    </div>
                  </div>

                  <!-- Achievements -->
                  <div v-if="profile.profile.achievements && profile.profile.achievements.length > 0">
                    <h3 class="text-lg font-semibold text-gray-900 dark:text-white mb-4">Achievements</h3>
                    <ul class="space-y-2">
                      <li
                        v-for="(achievement, idx) in profile.profile.achievements"
                        :key="idx"
                        class="flex items-start gap-3"
                      >
                        <IconCheck class="w-4 h-4 text-primary flex-shrink-0" :stroke-width="2.5" />
                        <span class="text-sm text-gray-700 dark:text-gray-300">{{ achievement }}</span>
                      </li>
                    </ul>
                  </div>
                </template>

                <!-- Footer -->
                <div class="mt-8 flex justify-end">
                  <button @click="$emit('close')" class="btn-secondary">
                    Close
                  </button>
                </div>
              </div>
            </DialogPanel>
          </TransitionChild>
        </div>
      </div>
    </Dialog>
  </TransitionRoot>
</template>

<script>
import apiClient from '@/services/api';
import { IconCheck } from '@tabler/icons-vue';
import {
  Dialog,
  DialogPanel,
  DialogTitle,
  TransitionRoot,
  TransitionChild,
} from '@headlessui/vue';

export default {
  name: 'CandidateProfileModal',
  components: {
    Dialog,
    DialogPanel,
    DialogTitle,
    TransitionRoot,
    TransitionChild,
    IconCheck,
  },
  props: {
    candidate: { type: Object, required: true },
  },
  emits: ['close'],
  data() {
    return {
      profile: null,
      loading: true,
      error: null,
      open: true,
    };
  },
  methods: {
    normalizeScore(score) {
      if (!score) return 'N/A';
      return score > 1 ? (score / 100).toFixed(2) : score.toFixed(2);
    },
    formatDateRange(startDate, endDate) {
      if (!startDate) return '';
      const start = startDate ? new Date(startDate).getFullYear() : '';
      const end = endDate && endDate.toLowerCase() !== 'present' ? new Date(endDate).getFullYear() : 'Present';
      return `${start} - ${end}`;
    },
    async fetchProfile() {
      try {
        this.loading = true;
        this.error = null;
        const response = await apiClient.get(`/api/profile/${this.candidate.id}`);
        console.log('[CandidateDetailsModal] Full response:', response.data);
        console.log('[CandidateDetailsModal] Projects from response:', response.data?.profile?.projects);
        this.profile = response.data;
      } catch (err) {
        console.error('Error fetching profile:', err);
        this.error = err.response?.data?.error || 'Failed to load candidate profile';
      } finally {
        this.loading = false;
      }
    },
  },
  mounted() {
    this.fetchProfile();
  },
};
</script>
