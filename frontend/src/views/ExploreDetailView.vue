<template>
  <div
    class="bg-background-light dark:bg-background-dark min-h-screen"
    :class="{ 'pt-12': !authStore.isLoggedIn }"
  >
    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pt-6 pb-12">
      <!-- Error State -->
      <div v-if="error" class="flex items-center justify-center h-96">
        <div class="text-center">
          <p class="text-red-600 dark:text-red-400">{{ error }}</p>
          <button @click="goBack" class="btn-secondary mt-4">Go Back</button>
        </div>
      </div>

      <!-- Content -->
      <template v-else-if="jobData">
      <!-- Back Button -->
      <button @click="goBack" class="btn-secondary mb-6 flex items-center">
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
        Back
      </button>

      <!-- Job Details -->
      <div>
        <div
          class="flex flex-col lg:flex-row lg:items-start lg:justify-between gap-4 mb-6"
        >
          <div class="flex-1">
            <div
              class="flex flex-wrap gap-2 text-sm text-gray-700 dark:text-gray-300"
            >
              <span
                class="px-3 py-1 rounded-full bg-gray-100 dark:bg-gray-800/70"
              >
                {{ job.location }}
              </span>
              <span
                class="px-3 py-1 rounded-full bg-gray-100 dark:bg-gray-800/70"
              >
                {{ formatSalary(job.salary) }}
              </span>
              <span
                class="px-3 py-1 rounded-full bg-gray-100 dark:bg-gray-800/70 capitalize"
              >
                {{ job.jobType }}
              </span>
              <span
                class="px-3 py-1 rounded-full bg-gray-100 dark:bg-gray-800/70"
              >
              {{ formatDate(job.postDate) }}
              </span>
            </div>
          </div>
        </div>

        <!-- <hr class="border-gray-200 dark:border-gray-700 mb-8" /> -->

        <!-- Job Description Preview (if generated_jd is JSON object) -->
        <section v-if="generatedJDObj" class="mb-8">
          <JobDescriptionPreview :jd="generatedJDObj" />
        </section>

        <!-- Fallback to legacy format -->
        <template v-else>
          <!-- Job Description -->
          <section class="mb-8">
              <h2 class="heading-2 mb-3">Job Description</h2>
              <p
                class="text-gray-700 dark:text-gray-300 leading-relaxed whitespace-pre-line"
              >
                {{ job.description }}
              </p>
            </section>

            <!-- <hr class="border-gray-200 dark:border-gray-700 mb-8" /> -->

            <!-- Responsibilities -->
            <section v-if="job.responsibilities" class="mb-8">
              <h2 class="heading-2 mb-3">Responsibilities</h2>
              <ul
                class="list-disc list-inside space-y-1.5 text-gray-700 dark:text-gray-300"
              >
                <li v-for="resp in job.responsibilities" :key="resp">{{ resp }}</li>
              </ul>
            </section>

            <!-- Requirements -->
            <section v-if="job.requirements">
              <h2 class="heading-2 mb-3">Requirements</h2>
              <ul
                class="list-disc list-inside space-y-1.5 text-gray-700 dark:text-gray-300"
              >
                <li v-for="req in job.requirements" :key="req">{{ req }}</li>
              </ul>
            </section>
        </template>

        <!-- Fixed Action Buttons Bar -->
         <FixedActionBar>
           <button
             v-if="!authStore.isHR"
             @click="applyForJob(job)"
             :disabled="isApplied(job.id) || isInterviewed(job.id) || job.status === 'closed' || isApplying"
             class="btn-primary disabled:opacity-50 disabled:cursor-not-allowed"
           >
             {{
               job.status === 'closed'
                 ? 'Job Closed'
                 : !authStore.isLoggedIn
                 ? 'Login to apply'
                 : !authStore.hasProfile
                 ? 'Complete Profile to apply'
                 : isApplied(job.id)
                 ? 'Already Applied'
                 : isInterviewed(job.id)
                 ? 'Interview Completed'
                 : isApplying
                 ? 'Applying...'
                 : 'Apply'
             }}
           </button>

           <button
             v-if="authStore.isHR"
             @click="editJob(job)"
             class="btn-secondary"
           >
             Edit Job
           </button>

           <button
             v-if="authStore.isHR"
             @click="deleteJob(job.id)"
             class="btn-secondary text-red-600 hover:text-red-700 dark:text-red-400 dark:hover:text-red-300"
           >
             Delete Job
           </button>
         </FixedActionBar>
      </div>
      </template>
    </div>
  </div>
</template>

<script>
import { useAuthStore } from '../stores/authStore';
import { useJobStore } from '../stores/jobStore';
import { useApplicationStore } from '../stores/applicationStore';
import { useConfirmationModalStore } from '../stores/confirmationModalStore';
import { formatSalary, formatDate } from '@/utils/formatters';
import apiClient from '../services/api';
import { useLoadingStore } from '../stores/loadingStore';
import JobDescriptionPreview from '@/components/JobDescriptionPreview.vue';
import FixedActionBar from '@/components/FixedActionBar.vue';
import { indexedDbService } from '../services/indexedDbService';
import { toast } from 'vue-sonner';

export default {
  name: 'JobDetailView',
  components: {
    JobDescriptionPreview,
    FixedActionBar,
  },
  data() {
    return {
      jobData: null,
      error: null,
      generatedJDObj: null,
      isApplying: false,
    };
  },
  mounted() {
    this.fetchJobDetails();
    this.fetchApplications();
  },
  computed: {
    authStore() {
      return useAuthStore();
    },
    applicationStore() {
      return useApplicationStore();
    },
    confirmationModalStore() {
      return useConfirmationModalStore();
    },
    job() {
      return this.jobData;
    },
    isApplied() {
      return (jobId) => {
        return this.applicationStore.applications.some(app => app.job.id === jobId);
      };
    },
    isInterviewed() {
      return (jobId) => {
        return this.applicationStore.applications.some(
          (app) =>
            app.job.id === jobId &&
            (app.status === 'Accepted' || app.status === 'Rejected')
        );
      };
    },
  },
  methods: {
    async fetchApplications() {
      const authStore = useAuthStore();
      const applicationStore = useApplicationStore();
      if (!authStore.isLoggedIn) {
        return;
      }
      await applicationStore.fetchApplications();
    },
    async fetchJobDetails() {
      const loadingStore = useLoadingStore();
      const jobStore = useJobStore();
      try {
        loadingStore.startLoading();
        const jobId = this.$route.params.id;
        console.log('Fetching job details for ID:', jobId);
        const job = await jobStore.fetchJobById(jobId);
        console.log('Job details response:', job);

         // Store generatedJDObj if it's a JSON object
         if (job.generated_jd && typeof job.generated_jd === 'object') {
           this.generatedJDObj = job.generated_jd;
         }

         // Parse responsibilities and requirements from generated_jd (now JSON)
         let responsibilities = [];
         let requirements = [];

         if (job.generated_jd) {
           if (typeof job.generated_jd === 'object') {
             // New JSON format
             responsibilities = job.generated_jd.responsibilities || [];
             requirements = job.generated_jd.core_qualifications || job.generated_jd.skills || [];
           } else if (typeof job.generated_jd === 'string') {
            // Legacy string format parsing
            const respMatch = job.generated_jd.match(/Responsibilities\n([\s\S]*?)(?:Required Qualifications|Required Skills|$)/i);
            if (respMatch) {
              responsibilities = respMatch[1]
                .split('\n')
                .map(line => line.replace(/^-\s*/, '').trim())
                .filter(line => line.length > 0);
            }

            const reqMatch = job.generated_jd.match(/(?:Required Qualifications|Required Skills)\n([\s\S]*?)(?:\n\n|$)/i);
            if (reqMatch) {
              requirements = reqMatch[1]
                .split('\n')
                .map(line => line.replace(/^-\s*/, '').trim())
                .filter(line => line.length > 0);
            }
          }
        }

        // Fallback to direct API fields if generated_jd doesn't have them
        if (!responsibilities.length && job.responsibilities) {
          responsibilities = typeof job.responsibilities === 'string'
            ? job.responsibilities.split('\n').filter(s => s.trim())
            : Array.isArray(job.responsibilities)
            ? job.responsibilities
            : [];
        }

        if (!requirements.length && job.required_skills) {
          requirements = typeof job.required_skills === 'string'
            ? job.required_skills.split('\n').filter(s => s.trim())
            : Array.isArray(job.required_skills)
            ? job.required_skills
            : [];
        }

        // Get description from generated_jd or fallback to job.description
        let finalDescription = job.description;
        if (typeof job.generated_jd === 'object') {
          finalDescription = job.generated_jd.overview || job.description;
        }

        this.jobData = {
           id: job.id,
           title: job.title,
           description: finalDescription,
           location: job.location,
           jobType: job.jobType,
           status: job.status.toLowerCase(),
           salary: job.salary,
           postDate: job.created_at,
           responsibilities: responsibilities.length ? responsibilities : null,
           requirements: requirements.length ? requirements : null,
         };
      } catch (error) {
        console.error('Error fetching job details:', error);
        console.error('Error response:', error.response?.data);
        this.error = error.response?.data?.error || 'Failed to load job details';
      } finally {
        loadingStore.stopLoading();
      }
    },
    async applyForJob(job) {
       const authStore = useAuthStore();
       const applicationStore = useApplicationStore();
       
       if (job.status === 'closed') return;
       if (!authStore.isLoggedIn) return this.$router.push('/login');
       if (!authStore.hasProfile)
         return this.$router.push({
           path: '/profile-setup',
           query: { redirect: this.$route.fullPath },
         });

       if (this.isApplied(job.id)) {
           this.$router.push('/home');
           return;
       }

       this.isApplying = true;

       try {
         // Step 1: Create application (fast, no analysis)
         await apiClient.post('/api/applications', {
             applicant_id: authStore.user.id,
             job_id: job.id
         });

         // Step 2: Fetch applications immediately (shows in UI right away) - force refresh to bypass cache
         await applicationStore.fetchApplications(true);

         // Step 3: Start analysis in background (no await - let backend process)
         apiClient.post('/api/resumes/analyze', {
             user_id: authStore.user.id,
             job_id: job.id
         }).catch(error => {
           console.error('Background analysis failed:', error);
         });

         // Step 4: Redirect to home
         this.$router.push('/home');
         
       } catch (error) {
         console.error('Application failed:', error);
         this.$toast?.error(error.response?.data?.error || 'Failed to apply for job');
         this.isApplying = false;
       }
     },
     goBack() {
      const backRoute = this.$route.path.startsWith('/explore')
        ? '/explore'
        : '/jobs';
      this.$router.push(backRoute);
    },
    editJob() {
      toast.info('Edit functionality coming soon!');
    },
    deleteJob(jobId) {
      this.confirmationModalStore.open({
        title: 'Delete job posting?',
        description: `"${this.job.title}" will be permanently deleted. This cannot be undone.`,
        confirmLabel: 'Delete',
        cancelLabel: 'Cancel',
        isDestructive: true,
        onConfirm: () => this.executeDelete(jobId),
      });
    },
    executeDelete() {
      toast.success('Job deleted successfully');
      this.goBack();
    },
    formatSalary,
    formatDate,
  },
};
</script>
