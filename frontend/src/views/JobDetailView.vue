<template>
  <div class="bg-background-light dark:bg-background-dark min-h-screen">
    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pt-6 pb-12">
      <!-- HR View -->
      <template v-if="authStore.isHR">
        <!-- Back Button -->
        <button
          @click="goBack"
          class="btn-secondary mb-6 flex items-center text-sm"
        >
          <svg
            class="w-4 h-4 mr-2"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
          >
            <path
              stroke-linecap="round"
              stroke-linejoin="round"
              stroke-width="2"
              d="M15 19l-7-7 7-7"
            ></path>
          </svg>
          Back to Jobs
        </button>

        <!-- Job Header -->
        <div class="mb-8">
          <h1 class="text-3xl font-bold text-gray-900 dark:text-white mb-2">
            {{ job.title }}
          </h1>
          <div class="flex flex-wrap gap-2 text-sm">
            <span
              class="px-3 py-1 rounded-full bg-gray-100 dark:bg-gray-800 text-gray-700 dark:text-gray-300"
            >
              Level: {{ job.level || 'Senior' }}
            </span>
            <span
              v-for="skill in job.requiredSkills"
              :key="skill"
              class="px-3 py-1 rounded-full bg-primary/10 text-primary dark:bg-primary/20"
            >
              {{ skill }}
            </span>
          </div>
        </div>

        <!-- TABS -->
        <TabGroup as="div">
          <TabList
            class="relative flex mb-8 dark:border-border-dark/50 space-x-8 border-b-[1px] w-full"
          >
            <!-- JD TAB -->
            <Tab v-slot="{ selected }" as="template">
              <button
                class="relative inline-flex items-center justify-center pb-4 text-md font-medium focus:outline-none"
                :class="
                  selected
                    ? 'text-gray-800 dark:text-blue-400 border-b-2 border-blue-600 dark:border-blue-400'
                    : 'text-gray-500 dark:text-gray-400 border-b-2 border-transparent'
                "
              >
                <IconFileText class="w-5 h-5 mr-2" :stroke-width="1.5" />
                JD
              </button>
            </Tab>

            <!-- Candidates -->
            <Tab v-slot="{ selected }" as="template">
              <button
                class="relative inline-flex items-center justify-center pb-4 text-md font-medium focus:outline-none"
                :class="
                  selected
                    ? 'text-gray-800 dark:text-blue-400 border-b-2 border-blue-600 dark:border-blue-400'
                    : 'text-gray-500 dark:text-gray-400 border-b-2 border-transparent'
                "
              >
                <IconUsers class="w-5 h-5 mr-2" :stroke-width="1.5" />
                Candidates
                <span
                  v-if="candidates.length > 0"
                  class="ml-1 px-1.5 py-0.5 text-xs bg-gray-200 dark:bg-gray-700 text-gray-800 dark:text-gray-200 rounded-full font-mono"
                  >{{ candidates.length }}</span
                >
              </button>
            </Tab>

            <!-- AI Screening -->
            <Tab v-slot="{ selected }" as="template">
              <button
                class="relative inline-flex items-center justify-center pb-4 text-md font-medium focus:outline-none"
                :class="
                  selected
                    ? 'text-gray-800 dark:text-blue-400 border-b-2 border-blue-600 dark:border-blue-400'
                    : 'text-gray-500 dark:text-gray-400 border-b-2 border-transparent'
                "
              >
                <IconBrain class="w-5 h-5 mr-2" :stroke-width="1.5" />
                AI Screening
              </button>
            </Tab>

            <!-- Interviews -->
            <Tab v-slot="{ selected }" as="template">
              <button
                class="relative inline-flex items-center justify-center pb-4 text-md font-medium focus:outline-none"
                :class="
                  selected
                    ? 'text-gray-800 dark:text-blue-400 border-b-2 border-blue-600 dark:border-blue-400'
                    : 'text-gray-500 dark:text-gray-400 border-b-2 border-transparent'
                "
              >
                <IconVideo class="w-5 h-5 mr-2" :stroke-width="1.5" />
                Interviews
                <span
                  v-if="interviews.length > 0"
                  class="ml-1 px-1.5 py-0.5 text-xs bg-gray-200 dark:bg-gray-700 text-gray-800 dark:text-gray-200 rounded-full font-mono"
                  >{{ interviews.length }}</span
                >
              </button>
            </Tab>
          </TabList>

          <TabPanels>
            <!-- JD PANEL -->
            <TabPanel>
              <JobDescriptionPanel
                :job-description="jobDescription"
                @copy-description="copyDescription"
              />
            </TabPanel>

            <!-- CANDIDATES PANEL -->
            <TabPanel>
              <CandidatesTable
                :candidates="candidates"
                @view-candidate="openCandidateModal"
              />
            </TabPanel>

            <!-- AI SCREENING PANEL -->
            <TabPanel>
              <AIScreeningPanel
                :ai-summaries="aiSummaries"
                :ai-filter="aiFilter"
                @view-ai-summary="openAISummaryModal"
                @schedule-ai-interview="scheduleAIInterview"
                @update-ai-filter="aiFilter = $event"
              />
            </TabPanel>

            <!-- INTERVIEWS PANEL -->
            <TabPanel>
              <InterviewsPanel
                :interviews="interviews"
                @view-interview="openInterviewModal"
              />
            </TabPanel>
          </TabPanels>
        </TabGroup>

        <!-- MODALS -->
        <CandidateModal
          v-if="showCandidateModal"
          :candidate="selectedCandidate"
          :candidate-info="selectedCandidateInfo"
          @close="closeCandidateModal"
        />

        <AISummaryModal
          v-if="showAISummaryModal"
          :summary="selectedSummary"
          @close="closeAISummaryModal"
        />

        <InterviewModal
          v-if="showInterviewModal"
          :interview="selectedInterview"
          :candidate-info="
            selectedInterview ? selectedInterview.candidateInfo : {}
          "
          @close="closeInterviewModal"
        />
      </template>

      <!-- Applicant View -->
      <template v-else>
        <!-- Back Button -->
        <button
          @click="goBack"
          class="btn-secondary mb-6 flex items-center text-sm"
        >
          <svg
            class="w-4 h-4 mr-2"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
          >
            <path
              stroke-linecap="round"
              stroke-linejoin="round"
              stroke-width="2"
              d="M15 19l-7-7 7-7"
            ></path>
          </svg>
          Back to Jobs
        </button>

        <!-- Job Header -->
        <div class="mb-8">
          <h1 class="text-3xl font-bold text-gray-900 dark:text-white mb-2">
            {{ job.title }}
          </h1>
          <div class="flex flex-wrap gap-2 text-sm">
            <span
              class="px-3 py-1 rounded-full bg-gray-100 dark:bg-gray-800 text-gray-700 dark:text-gray-300"
            >
              Level: {{ job.level || 'Senior' }}
            </span>
            <span
              v-for="skill in job.requiredSkills"
              :key="skill"
              class="px-3 py-1 rounded-full bg-primary/10 text-primary dark:bg-primary/20"
            >
              {{ skill }}
            </span>
          </div>
        </div>

        <!-- Application Status -->
        <div
          v-if="applicationStatus"
          class="mb-8 p-4 rounded-lg border"
          :class="[
            applicationStatus === 'Accepted'
              ? 'bg-green-50 dark:bg-green-900/20 border-green-200 dark:border-green-800 text-green-800 dark:text-green-200'
              : applicationStatus === 'Rejected'
              ? 'bg-red-50 dark:bg-red-900/20 border-red-200 dark:border-red-800 text-red-800 dark:text-red-200'
              : 'bg-blue-50 dark:bg-blue-900/20 border-blue-200 dark:border-blue-800 text-blue-800 dark:text-blue-200',
          ]"
        >
          <div class="flex items-center">
            <div
              class="w-3 h-3 rounded-full mr-3"
              :class="[
                applicationStatus === 'Accepted'
                  ? 'bg-green-500'
                  : applicationStatus === 'Rejected'
                  ? 'bg-red-500'
                  : 'bg-blue-500',
              ]"
            ></div>
            <span class="font-medium">
              Application Status: {{ applicationStatus }}
            </span>
          </div>
        </div>

        <!-- Job Description -->
        <div
          class="bg-white dark:bg-gray-800 rounded-xl shadow-sm border border-gray-200 dark:border-gray-700 p-8"
        >
          <div class="flex items-center justify-between mb-6">
            <h2 class="text-2xl font-semibold text-gray-900 dark:text-white">
              Job Description
            </h2>
            <button
              @click="startInterview"
              v-if="applicationStatus === 'Under Review'"
              class="btn-primary"
            >
              Start Interview
            </button>
          </div>
          <pre
            class="whitespace-pre-wrap font-sans text-gray-700 dark:text-gray-300 leading-relaxed"
            >{{ jobDescription }}</pre
          >
        </div>
      </template>
    </div>
  </div>
</template>

<script>
import { useAuthStore } from '../stores/authStore';
import { useApplicationStore } from '../stores/applicationStore';
import jobsData from '@/assets/jobs.json';
import candidates from '@/assets/candidates.json';
import aiSummaries from '@/assets/aiSummaries.json';
import interviews from '@/assets/interviews.json';
import { TabGroup, TabList, Tab, TabPanels, TabPanel } from '@headlessui/vue';
import {
  IconFileText,
  IconUsers,
  IconBrain,
  IconVideo,
} from '@tabler/icons-vue';
import CandidatesTable from '@/components/CandidatesTable.vue';
import CandidateModal from '@/components/CandidateModal.vue';
import AISummaryModal from '@/components/AISummaryModal.vue';
import InterviewModal from '@/components/InterviewModal.vue';
import JobDescriptionPanel from '@/components/JobDescriptionPanel.vue';
import AIScreeningPanel from '@/components/AIScreeningPanel.vue';
import InterviewsPanel from '@/components/InterviewsPanel.vue';

export default {
  name: 'JobDetailView',
  components: {
    TabGroup,
    TabList,
    Tab,
    TabPanels,
    TabPanel,
    IconFileText,
    IconUsers,
    IconBrain,
    IconVideo,
    CandidatesTable,
    CandidateModal,
    AISummaryModal,
    InterviewModal,
    JobDescriptionPanel,
    AIScreeningPanel,
    InterviewsPanel,
  },
  data() {
    return {
      candidates,
      aiSummaries,
      interviews,
      aiFilter: { score: 85, date: '', time: '' },
      showCandidateModal: false,
      selectedCandidate: null,
      selectedCandidateInfo: null,
      showAISummaryModal: false,
      selectedSummary: null,
      showInterviewModal: false,
      selectedInterview: null,
    };
  },
  computed: {
    authStore() {
      return useAuthStore();
    },
    applicationStore() {
      return useApplicationStore();
    },
    job() {
      const jobId = parseInt(this.$route.params.id, 10);
      return jobsData.find((j) => j.id === jobId) || {};
    },
    application() {
      return this.applicationStore.applications.find(
        (app) => app.job.id === this.job.id
      );
    },
    applicationStatus() {
      return this.application?.status || null;
    },
    jobDescription() {
      const j = this.job;
      const skills = (j.requiredSkills || []).join(' • ') || '—';
      return `Job Title: ${j.title}
Level: ${j.level}
Department: ${j.department}
Location: ${j.location}
Employment Type: ${j.employmentType}

Required Skills: ${skills}

Job Description:
We are looking for a ${j.level} ${j.title} to join our ${j.department} team.
This is a ${j.employmentType} ${
        j.location === 'Remote' ? 'remote' : j.location
      } role.

Responsibilities
• Collaborate with cross-functional teams
• Deliver high-quality work on time
• Continuously improve processes

Qualifications
• Proven experience in ${j.title}
• Proficiency in ${skills}
• Strong communication skills

We offer competitive compensation, flexible work hours, and a supportive environment.`;
    },
  },
  methods: {
    goBack() {
      const from = this.$route.path.includes('/explore') ? '/explore' : '/jobs';
      this.$router.push(from);
    },
    startInterview() {
      if (this.application) {
        this.applicationStore.startInterview(this.application.id);
        this.$router.push(`/interview/${this.job.id}`);
      }
    },
    scheduleAIInterview() {
      alert(
        `AI Interview scheduled for ${this.aiFilter.date} at ${this.aiFilter.time} (Match ≥ ${this.aiFilter.score}%)`
      );
    },

    // MODAL: Candidate Details
    openCandidateModal(candidate) {
      this.selectedCandidate = candidate;
      const interview = this.interviews.find((i) => i.name === candidate.name);
      this.selectedCandidateInfo = interview ? interview.candidateInfo : {};
      this.showCandidateModal = true;
    },

    closeCandidateModal() {
      this.showCandidateModal = false;
      this.selectedCandidate = null;
      this.selectedCandidateInfo = null;
    },

    // MODAL: AI Summary Details
    openAISummaryModal(summary) {
      this.selectedSummary = summary;
      this.showAISummaryModal = true;
    },

    closeAISummaryModal() {
      this.showAISummaryModal = false;
      this.selectedSummary = null;
    },

    // MODAL: Interview Details
    openInterviewModal(interview) {
      this.selectedInterview = interview;
      this.showInterviewModal = true;
    },

    closeInterviewModal() {
      this.showInterviewModal = false;
      this.selectedInterview = null;
    },

    async copyDescription() {
      try {
        await navigator.clipboard.writeText(this.jobDescription);
        alert('Job description copied!');
      } catch (error) {
        console.error('Failed to copy text: ', error);
        const textArea = document.createElement('textarea');
        textArea.value = this.jobDescription;
        textArea.style.position = 'fixed';
        textArea.style.left = '-999999px';
        textArea.style.top = '-999999px';
        document.body.appendChild(textArea);
        textArea.focus();
        textArea.select();
        document.execCommand('copy');
        document.body.removeChild(textArea);
        alert('Job description copied!');
      }
    },

    handleKeydown(event) {
      if (event.key === 'Escape') {
        if (this.showCandidateModal) this.closeCandidateModal();
        if (this.showAISummaryModal) this.closeAISummaryModal();
        if (this.showInterviewModal) this.closeInterviewModal();
      }
    },
  },
  mounted() {
    document.addEventListener('keydown', this.handleKeydown);
  },
  beforeUnmount() {
    document.removeEventListener('keydown', this.handleKeydown);
  },
};
</script>

<style scoped>
.font-display {
  font-family: var(--font-display, ui-sans-serif, system-ui, sans-serif);
}

.modal-enter-active,
.modal-leave-active {
  transition: opacity 0.3s ease;
}

.modal-enter-from,
.modal-leave-to {
  opacity: 0;
}
</style>
