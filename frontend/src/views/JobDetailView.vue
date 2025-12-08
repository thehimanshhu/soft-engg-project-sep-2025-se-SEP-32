<template>
  <div class="bg-background-light dark:bg-background-dark min-h-screen">
    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pt-6 pb-12">
      <!-- Loading -->
      <div v-if="jobs.length === 0" class="flex items-center justify-center py-12">
        <div class="animate-spin rounded-full h-8 w-8 border-b-2 border-primary"></div>
      </div>

      <!-- Job not found -->
      <div v-else-if="!job.id" class="text-center py-12">
        <p class="text-gray-600">Job not found</p>
        <button @click="goBack" class="btn-secondary mt-4">Back</button>
      </div>

      <!-- HR View -->
      <template v-else-if="authStore.isHR">
        <!-- Back Button -->
        <div class="mb-6 flex items-center gap-2">
          <button
            @click="goBack"
            class="btn-secondary flex items-center text-sm"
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
        </div>

        <!-- Job Header -->
        <div class="mb-8">
          <div class="mb-4">
             <h1 class="text-3xl font-bold text-gray-900 dark:text-white heading-1">
               {{ job.title }}
             </h1>
           </div>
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
             class="sticky top-0 z-10 relative flex mb-6 sm:mb-8 dark:border-border-dark/50 space-x-3 sm:space-x-6 lg:space-x-8 border-b-[1px] w-full bg-background-light dark:bg-background-dark overflow-x-auto pt-4 min-w-max sm:min-w-0"
           >
            <!-- JD TAB -->
            <Tab v-slot="{ selected }" as="template">
              <button
                class="relative inline-flex items-center justify-center pb-3 sm:pb-4 text-xs sm:text-md font-medium focus:outline-none whitespace-nowrap"
                :class="
                  selected
                    ? 'text-gray-800 dark:text-blue-400 border-b-2 border-blue-600 dark:border-blue-400'
                    : 'text-gray-500 dark:text-gray-400 border-b-2 border-transparent'
                "
              >
                <IconFileText class="w-4 sm:w-5 h-4 sm:h-5 mr-1 sm:mr-2" :stroke-width="1.5" />
                <span class="hidden sm:inline">JD</span>
                <span class="sm:hidden">JD</span>
              </button>
            </Tab>

            <!-- Candidates -->
            <Tab v-slot="{ selected }" as="template">
              <button
                class="relative inline-flex items-center justify-center pb-3 sm:pb-4 text-xs sm:text-md font-medium focus:outline-none whitespace-nowrap"
                :class="
                  selected
                    ? 'text-gray-800 dark:text-blue-400 border-b-2 border-blue-600 dark:border-blue-400'
                    : 'text-gray-500 dark:text-gray-400 border-b-2 border-transparent'
                "
              >
                <IconUsers class="w-4 sm:w-5 h-4 sm:h-5 mr-1 sm:mr-2" :stroke-width="1.5" />
                Candidates
                <span
                  v-if="candidates.length > 0"
                  class="ml-0.5 sm:ml-1 px-1 sm:px-1.5 py-0.5 text-xs bg-gray-200 dark:bg-gray-700 text-gray-800 dark:text-gray-200 rounded-full font-mono"
                  >{{ candidates.length }}</span
                >
              </button>
            </Tab>

            <!-- AI Screening -->
            <Tab v-slot="{ selected }" as="template">
              <button
                class="relative inline-flex items-center justify-center pb-3 sm:pb-4 text-xs sm:text-md font-medium focus:outline-none whitespace-nowrap"
                :class="
                  selected
                    ? 'text-gray-800 dark:text-blue-400 border-b-2 border-blue-600 dark:border-blue-400'
                    : 'text-gray-500 dark:text-gray-400 border-b-2 border-transparent'
                "
              >
                <IconBrain class="w-4 sm:w-5 h-4 sm:h-5 mr-1 sm:mr-2" :stroke-width="1.5" />
                <span class="hidden sm:inline">AI Screening</span>
                <span class="sm:hidden">AI</span>
              </button>
            </Tab>

            <!-- Interviews -->
            <Tab v-slot="{ selected }" as="template">
              <button
                class="relative inline-flex items-center justify-center pb-3 sm:pb-4 text-xs sm:text-md font-medium focus:outline-none whitespace-nowrap"
                :class="
                  selected
                    ? 'text-gray-800 dark:text-blue-400 border-b-2 border-blue-600 dark:border-blue-400'
                    : 'text-gray-500 dark:text-gray-400 border-b-2 border-transparent'
                "
              >
                <IconVideo class="w-4 sm:w-5 h-4 sm:h-5 mr-1 sm:mr-2" :stroke-width="1.5" />
                Interviews
                <span
                  v-if="interviews.length > 0"
                  class="ml-0.5 sm:ml-1 px-1 sm:px-1.5 py-0.5 text-xs bg-gray-200 dark:bg-gray-700 text-gray-800 dark:text-gray-200 rounded-full font-mono"
                  >{{ interviews.length }}</span
                >
              </button>
            </Tab>
          </TabList>

          <TabPanels>
            <!-- JD PANEL -->
            <TabPanel>
              <div v-if="isEditing" class="space-y-4">
                <textarea
                  v-model="editingDescription"
                  rows="20"
                  class="input w-full resize-none py-3 px-4 h-auto rounded-xl font-mono text-sm"
                  placeholder="Edit job description..."
                ></textarea>
                <p class="text-xs text-gray-500 dark:text-gray-400">
                  Edit above. Click Cancel to preview or Save to publish changes.
                </p>
              </div>
              <JobDescriptionPreview
                v-else-if="isGeneratedJDObject"
                :jd="job.generatedJD"
              />
              <JobDescriptionPanel
                v-else
                :job-description="jobDescription"
                @copy-description="copyDescription"
                @edit-description="isEditing = true"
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
                @open-schedule-modal="showScheduleModal = true"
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
        <CandidateAIModal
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

        <ScheduleAIScreeningModal
          :is-open="showScheduleModal"
          :ai-filter="aiFilter"
          @close="showScheduleModal = false"
          @schedule="handleScheduleFromModal"
        />
      </template>
    </div>

    <!-- Fixed Bottom Edit Buttons -->
    <FixedActionBar v-if="isEditing">
      <button
        @click="cancelEdit"
        class="btn-secondary"
      >
        Cancel
      </button>
      <button
        @click="saveChanges"
        :disabled="isSaving"
        class="btn-primary flex items-center gap-2 disabled:opacity-50 disabled:cursor-not-allowed shadow-xl hover:shadow-2xl transition-shadow"
      >
        <svg
          v-if="isSaving"
          class="animate-spin h-5 w-5 text-white"
          xmlns="http://www.w3.org/2000/svg"
          fill="none"
          viewBox="0 0 24 24"
        >
          <circle
            class="opacity-25"
            cx="12"
            cy="12"
            r="10"
            stroke="currentColor"
            stroke-width="4"
          ></circle>
          <path
            class="opacity-75"
            fill="currentColor"
            d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
          ></path>
        </svg>
        <span>{{ isSaving ? 'Saving...' : 'Save' }}</span>
      </button>
    </FixedActionBar>
  </div>
</template>

<script>
import { useAuthStore } from '../stores/authStore';
import { useLoadingStore } from '../stores/loadingStore';
import apiClient from '../services/api';

import { toast } from 'vue-sonner';
import { TabGroup, TabList, Tab, TabPanels, TabPanel } from '@headlessui/vue';
import {
  IconFileText,
  IconUsers,
  IconBrain,
  IconVideo,
} from '@tabler/icons-vue';
import CandidatesTable from '@/components/CandidatesTable.vue';
import CandidateAIModal from '@/components/CandidateAIModal.vue';
import AISummaryModal from '@/components/AISummaryModal.vue';
import InterviewModal from '@/components/InterviewModal.vue';
import JobDescriptionPanel from '@/components/JobDescriptionPanel.vue';
import JobDescriptionPreview from '@/components/JobDescriptionPreview.vue';
import AIScreeningPanel from '@/components/AIScreeningPanel.vue';
import InterviewsPanel from '@/components/InterviewsPanel.vue';
import FixedActionBar from '@/components/FixedActionBar.vue';
import ScheduleAIScreeningModal from '@/components/ScheduleAIScreeningModal.vue';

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
    CandidateAIModal,
    AISummaryModal,
    InterviewModal,
    JobDescriptionPanel,
    JobDescriptionPreview,
    AIScreeningPanel,
    InterviewsPanel,
    FixedActionBar,
    ScheduleAIScreeningModal,
  },
  data() {
    return {
      candidates: [],
      aiSummaries: [],
      interviews: [],
      aiFilter: { score: 40, date: '', time: '' },
      showScheduleModal: false,
      showCandidateModal: false,
      selectedCandidate: null,
      selectedCandidateInfo: null,
      showAISummaryModal: false,
      selectedSummary: null,
      showInterviewModal: false,
      selectedInterview: null,
      jobs: [],
      isEditing: false,
      editingDescription: '',
      isSaving: false,
    };
  },
  computed: {
    authStore() {
      return useAuthStore();
    },
    job() {
      const jobId = this.$route.params.id;
      return this.jobs.find((j) => j.id === jobId) || {};
    },
    jobDescription() {
      const j = this.job;
      return j.generatedJD || j.description || '';
    },
    isGeneratedJDObject() {
      return typeof this.job.generatedJD === 'object' && this.job.generatedJD !== null;
    },
  },
  methods: {
    isValidUUID(uuid) {
      const uuidRegex = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;
      return uuidRegex.test(uuid);
    },
    async fetchJobs() {
      const loadingStore = useLoadingStore();
      const jobId = this.$route.params.id;

      // Validate UUID format before API call
      if (!this.isValidUUID(jobId)) {
        this.$router.replace({ name: 'NotFound' });
        return;
      }

      try {
        loadingStore.startLoading();
        const response = await apiClient.get(`/api/job-descriptions/${jobId}`);
        const job = response.data.job_description;

        let requiredSkills = job.required_skills || [];
        if (typeof requiredSkills === 'string') {
          requiredSkills = requiredSkills.split(',').map(s => s.trim());
        }

        this.jobs = [{
          id: job.id,
          title: job.title,
          description: job.description,
          generatedJD: job.generated_jd,
          location: job.location,
          jobType: job.employment_type,
          status: job.status,
          salary: job.salary_range,
          level: job.education_level,
          department: job.department,
          employmentType: job.employment_type,
          requiredSkills: requiredSkills,
        }];
      } catch (error) {
        console.error('Error fetching job details:', error);
        this.$router.replace({ name: 'NotFound' });
      } finally {
        loadingStore.stopLoading();
      }
    },
    async fetchCandidates() {
      const loadingStore = useLoadingStore();
      const jobId = this.$route.params.id;

      // Validate UUID format before API call
      if (!this.isValidUUID(jobId)) {
        this.$router.replace({ name: 'NotFound' });
        return;
      }

      try {
        loadingStore.startLoading();
        const response = await apiClient.get(`/api/job-posts/${jobId}/candidates`);
        const candidates = response.data;
        this.candidates = candidates;

      } catch (error) {
        console.error('Error fetching job details:', error);
        this.$router.replace({ name: 'NotFound' });
      } finally {
        loadingStore.stopLoading();
      }
    },
    async fetchAISummary() {
      const loadingStore = useLoadingStore();
      const jobId = this.$route.params.id;

      // Validate UUID format before API call
      if (!this.isValidUUID(jobId)) {
        this.$router.replace({ name: 'NotFound' });
        return;
      }

      try {
        loadingStore.startLoading();
        const response = await apiClient.get(`/interview-summary/${jobId}`);
        this.aiSummaries = response.data || [];
      } catch (error) {
        console.error('Error fetching ai summaries:', error);
        this.aiSummaries = [];
      } finally {
        loadingStore.stopLoading();
      }
    },
    async fetchInterviews() {
       const loadingStore = useLoadingStore();
       const jobId = this.$route.params.id;

       // Validate UUID format before API call
       if (!this.isValidUUID(jobId)) {
         this.$router.replace({ name: 'NotFound' });
         return;
       }

       try {
         loadingStore.startLoading();
         const response = await apiClient.get(`/interviews/${jobId}`);
         // Transform backend response to match InterviewsPanel format
         this.interviews = (response.data || []).map(interview => ({
           id: interview.interview_id,
           name: interview.applicant_name,
           date: interview.start_time,
           time: interview.start_time ? new Date(interview.start_time).toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit', hour12: false }) : '',
           status: interview.status,
           ...interview // Include all original fields for reference
         }));
       } catch (error) {
         console.error('Error fetching interviews:', error);
         this.interviews = [];
       } finally {
         loadingStore.stopLoading();
       }
     },
    goBack() {
      const from = this.$route.path.includes('/explore') ? '/explore' : '/jobs';
      this.$router.push(from);
    },
    async handleScheduleFromModal(filter) {
      const jobId = this.$route.params.id;
      const payload = {
        min_score: filter.score,
        date: filter.date,
        time: filter.time 
      };
      try {
        const response = await apiClient.post(
          `/job/${jobId}/create-ai-screening-tests`,
          payload
        );
        // Transform backend response to match InterviewsPanel format
        const assignedCandidates = response.data.assigned_candidates || [];
        this.interviews = assignedCandidates.map((candidate) => ({
          id: candidate.test_result_id,
          name: candidate.candidate_name,
          date: candidate.scheduled_at,
          time: candidate.scheduled_at ? new Date(candidate.scheduled_at).toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit', hour12: false }) : '',
          status: 'Scheduled',
          candidateInfo: {
            email: candidate.email,
            score: candidate.resume_score,
          },
        }));
        this.aiFilter = { ...filter };
        this.showScheduleModal = false;
        toast.success(`AI screening scheduled for ${response.data.count} candidate(s)!`);
      } catch (error) {
        console.error('Error scheduling AI screening:', error);
        toast.error('Failed to schedule AI screening. Please try again.');
      }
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
        toast.success('Job description copied!');
      } catch (error) {
        const textArea = document.createElement('textarea');
        textArea.value = this.jobDescription;
        textArea.style.position = 'fixed';
        textArea.style.left = '-999999px';
        textArea.style.top = '-999999px';
        document.body.appendChild(textArea);
        textArea.focus();
        textArea.select();
        try {
          document.execCommand('copy');
          toast.success('Job description copied!');
        } catch (fallbackError) {
          toast.error('Failed to copy to clipboard');
        }
        document.body.removeChild(textArea);
      }
    },

    handleKeydown(event) {
      if (event.key === 'Escape') {
        if (this.showCandidateModal) this.closeCandidateModal();
        if (this.showAISummaryModal) this.closeAISummaryModal();
        if (this.showInterviewModal) this.closeInterviewModal();
      }
    },

    async saveChanges() {
      this.isSaving = true;
      try {
        const jobId = this.job.id;
        const payload = {
          description: this.editingDescription,
        };

        await apiClient.put(`/api/job-descriptions/${jobId}`, payload);

        // Update the job object
        const jobIndex = this.jobs.findIndex(j => j.id === jobId);
        if (jobIndex !== -1) {
          this.jobs[jobIndex].description = this.editingDescription;
        }

        toast.success('Job description updated successfully!');
        this.isEditing = false;
      } catch (error) {
        console.error('Error saving job description:', error);
        toast.error(error.response?.data?.error || 'Failed to save job description. Please try again.');
      } finally {
        this.isSaving = false;
      }
    },

    cancelEdit() {
      this.isEditing = false;
      this.editingDescription = '';
    },
  },
  watch: {
    isEditing(newVal) {
      if (newVal) {
        this.editingDescription = this.jobDescription;
      }
    },
  },
  mounted() {
    this.fetchJobs();
    this.fetchCandidates();
    this.fetchAISummary();
    this.fetchInterviews();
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
