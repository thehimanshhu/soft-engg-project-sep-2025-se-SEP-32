<template>
  <div
    class="fixed inset-0 bg-black bg-opacity-50 z-50 flex items-center justify-center p-4 backdrop-blur-sm"
    @click.self="$emit('close')"
  >
    <div
      class="bg-background-light dark:bg-background-dark rounded-xl shadow-2xl max-w-4xl w-full max-h-[90vh] overflow-y-auto"
    >
      <!-- Sticky Header -->
      <div
        class="sticky top-0 bg-background-light dark:bg-background-dark p-6 border-b border-gray-200 dark:border-gray-700 flex items-center justify-between"
      >
        <div>
          <h2 class="text-2xl font-bold text-gray-900 dark:text-white">
            {{ candidate.name }}
          </h2>
          <p class="text-sm text-text-muted mt-1">
            Applied on {{ formatDate(candidate.appliedDate) }}
          </p>
        </div>
        <button
          @click="$emit('close')"
          class="text-gray-400 hover:text-gray-600 dark:text-gray-400 dark:hover:text-gray-200 transition-colors"
          aria-label="Close modal"
        >
          <svg
            class="w-6 h-6"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
          >
            <path
              stroke-linecap="round"
              stroke-linejoin="round"
              stroke-width="2"
              d="M6 18L18 6M6 6l12 12"
            />
          </svg>
        </button>
      </div>

      <!-- Content -->
      <div class="p-6 space-y-6">
        <!-- Match Breakdown -->
        <div class="space-y-4">
          <div class="flex items-start justify-between">
            <div>
              <h3 class="text-lg font-semibold text-gray-900 dark:text-white">
                Match Analysis
              </h3>
              <p v-if="aiSummary" class="text-sm text-text-body mt-2">
                {{ aiSummary }}
              </p>
            </div>
            <div class="text-right flex-shrink-0">
              <div class="text-3xl font-bold text-gray-900 dark:text-white">
                {{ overallScore }}%
              </div>
              <p class="text-xs text-text-muted mt-1 font-medium">
                Overall Match
              </p>
            </div>
          </div>



          <!-- Red Flags & Tags -->
          <div class="space-y-4 pt-4 border-t border-gray-200 dark:border-gray-800">
            <div v-if="redFlags.length > 0">
              <h4 class="text-xs font-semibold text-gray-700 dark:text-gray-300 uppercase tracking-wide mb-2">
                Red Flags
              </h4>
              <ul class="space-y-1">
                <li v-for="(flag, idx) in redFlags" :key="idx" class="text-xs text-gray-600 dark:text-gray-400">
                  • {{ flag }}
                </li>
              </ul>
            </div>
            <div v-if="redFlags.length === 0">
              <p class="text-xs text-gray-500 dark:text-gray-500">No red flags detected</p>
            </div>
            <div v-if="aiTags.length > 0">
              <h4 class="text-xs font-semibold text-gray-700 dark:text-gray-300 uppercase tracking-wide mb-2">
                AI Tags
              </h4>
              <div class="flex flex-wrap gap-1">
                <span
                  v-for="tag in aiTags"
                  :key="tag"
                  class="px-2 py-1 text-xs bg-gray-200 dark:bg-gray-700 text-gray-700 dark:text-gray-300 rounded"
                >
                  {{ tag }}
                </span>
              </div>
            </div>
          </div>
        </div>

        <!-- Resume Section -->
        <div class="space-y-4">
          <h3 class="text-lg font-semibold text-gray-900 dark:text-white">
            Resume
          </h3>

          <!-- Professional Summary -->
          <div v-if="candidateInfo.summary" class="bg-gray-50 dark:bg-gray-900/50 rounded-lg p-4 border border-gray-200 dark:border-gray-800">
            <h5 class="font-semibold text-gray-900 dark:text-white text-sm mb-2">
              Professional Summary
            </h5>
            <p class="text-sm text-text-body">
              {{ candidateInfo.summary }}
            </p>
          </div>

          <!-- Experience -->
          <div v-if="candidateInfo.experience && candidateInfo.experience.length > 0">
            <h5 class="font-semibold text-gray-900 dark:text-white mb-3 text-sm">
              Experience
            </h5>
            <div class="space-y-3">
              <div
                v-for="(exp, idx) in candidateInfo.experience"
                :key="idx"
                class="bg-gray-50 dark:bg-gray-900/50 rounded-lg p-4 border border-gray-200 dark:border-gray-800"
              >
                <div class="flex items-start justify-between mb-2">
                  <div>
                    <h6 class="font-semibold text-gray-900 dark:text-white text-sm">
                      {{ exp.position }}
                    </h6>
                    <p class="text-xs text-text-muted">
                      {{ exp.company }} • {{ exp.period }}
                    </p>
                  </div>
                </div>
                <p class="text-sm text-text-body mb-3">
                  {{ exp.description }}
                </p>
                <div v-if="exp.technologies && exp.technologies.length > 0" class="flex flex-wrap gap-1">
                  <span
                    v-for="tech in exp.technologies"
                    :key="tech"
                    class="px-2 py-0.5 text-xs bg-gray-200 dark:bg-gray-800 text-gray-700 dark:text-gray-300 rounded"
                  >
                    {{ tech }}
                  </span>
                </div>
              </div>
            </div>
          </div>

          <!-- Skills -->
          <div v-if="candidateInfo.skills && candidateInfo.skills.length > 0">
            <h5 class="font-semibold text-gray-900 dark:text-white mb-3 text-sm">
              Skills
            </h5>
            <div class="space-y-3">
              <div v-for="skillGroup in candidateInfo.skills" :key="skillGroup.category">
                <h6 class="font-medium text-gray-900 dark:text-white text-sm mb-2">
                  {{ skillGroup.category }}
                </h6>
                <div class="flex flex-wrap gap-1">
                  <span
                    v-for="item in skillGroup.items"
                    :key="item"
                    class="px-2 py-0.5 text-xs bg-blue-100 dark:bg-blue-900/30 text-blue-700 dark:text-blue-300 rounded-full"
                  >
                    {{ item }}
                  </span>
                </div>
              </div>
            </div>
          </div>

          <!-- Education -->
          <div v-if="candidateInfo.education && candidateInfo.education.length > 0">
            <h5 class="font-semibold text-gray-900 dark:text-white mb-3 text-sm">
              Education
            </h5>
            <div class="space-y-2">
              <div
                v-for="(edu, idx) in candidateInfo.education"
                :key="idx"
                class="text-sm"
              >
                <p class="font-medium text-gray-900 dark:text-white">
                  {{ edu.degree }}
                </p>
                <p class="text-xs text-text-muted">
                  {{ edu.institution }} • {{ edu.year }}
                </p>
              </div>
            </div>
          </div>

          <!-- Certifications -->
          <div v-if="candidateInfo.certifications && candidateInfo.certifications.length > 0">
            <h5 class="font-semibold text-gray-900 dark:text-white mb-3 text-sm">
              Certifications
            </h5>
            <ul class="list-disc list-inside space-y-1">
              <li
                v-for="cert in candidateInfo.certifications"
                :key="cert"
                class="text-sm text-text-body"
              >
                {{ cert }}
              </li>
            </ul>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { formatDate } from '@/utils/formatters';

export default {
  name: 'CandidateAIModal',
  components: {},
  props: {
    candidate: {
      type: Object,
      required: true,
    },
    candidateInfo: {
      type: Object,
      required: true,
    },
  },
  emits: ['close'],

  computed: {
    aiOutput() {
      return this.candidateInfo?.aiOutput || null;
    },

    aiAssessment() {
      return this.aiOutput?.ai_assessment || null;
    },

    matchBreakdown() {
      return this.aiAssessment?.match_breakdown || null;
    },

    extractionSummary() {
      return this.aiOutput?.extraction_summary || null;
    },

    overallScore() {
      const score = this.aiAssessment?.overall_fit_score || this.candidate.match || 0;
      const num = Number(score);
      return Math.round(num > 1 ? num / 100 : num * 100);
    },

    aiSummary() {
      return this.aiAssessment?.ai_summary || null;
    },

    redFlags() {
      return this.extractionSummary?.red_flags || [];
    },

    aiTags() {
      return this.extractionSummary?.ai_tags || [];
    },
  },

  methods: {
    formatDate,

    getScoreColorClass(score) {
      if (score >= 75) return 'text-green-600 dark:text-green-400';
      if (score >= 50) return 'text-yellow-600 dark:text-yellow-400';
      return 'text-red-600 dark:text-red-400';
    },
  },
};
</script>
