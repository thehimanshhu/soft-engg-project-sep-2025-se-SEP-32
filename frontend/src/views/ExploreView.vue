<template>
  <div class="bg-background-light dark:bg-background-dark min-h-screen">
    <div
      :class="[
        'max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pb-8',
        !authStore.isLoggedIn ? 'pt-16' : 'pt-5',
      ]"
    >
      <!-- Back Button (Applicants only) -->
      <button v-if="!authStore.isHR" @click="goBack" class="btn-secondary mb-6 flex items-center">
        <IconChevronLeft class="w-4 h-4 mr-2" :stroke-width="2" />
        Back
      </button>

      <!-- Header: Applicants -->
      <div v-if="!authStore.isHR" class="mb-6">
        <h1 class="heading-1">Jobs</h1>
      </div>

      <!-- Header: HR + Create Button → /jobs/create -->
       <div
         v-else
         class="mb-6 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4"
       >
         <h1 class="heading-1">Job Postings</h1>
         <button
           @click="$router.push('/jobs/create')"
           class="btn-primary flex items-center whitespace-nowrap w-fit"
         >
           <IconPlus class="w-4 h-4 mr-1" />
           Create
         </button>
       </div>

       <JobSearchFilter :isHR="authStore.isHR" />

        <!-- HR Tabs: Published & Drafts -->
       <div v-if="authStore.isHR" class="mb-6">
         <TabGroup as="div">
           <TabList
             class="sticky top-0 z-10 flex mb-6 sm:mb-8 space-x-3 sm:space-x-6 lg:space-x-8 border-b-[1px] dark:border-border-dark/50 w-full bg-background-light dark:bg-background-dark pt-4 overflow-x-auto min-w-max sm:min-w-0"
           >
             <Tab v-slot="{ selected }" as="template">
               <button
                 @click="statusFilter = 'Published'"
                 class="relative inline-flex items-center justify-center pb-3 sm:pb-4 text-xs sm:text-md font-medium focus:outline-none whitespace-nowrap"
                 :class="
                   selected
                     ? 'text-gray-800 dark:text-blue-400 border-b-2 border-blue-600 dark:border-blue-400'
                     : 'text-gray-500 dark:text-gray-400 border-b-2 border-transparent'
                 "
               >
                 <IconBook class="w-4 sm:w-5 h-4 sm:h-5 mr-1 sm:mr-2" :stroke-width="1.5" />
                 Published
                 <span v-if="publishedCount > 0" class="ml-0.5 sm:ml-2 font-mono text-xs sm:text-sm px-1 sm:px-2 py-0.5 rounded-full bg-gray-100 dark:bg-gray-800/50">{{ publishedCount }}</span>
               </button>
             </Tab>
             <Tab v-slot="{ selected }" as="template">
               <button
                 @click="statusFilter = 'Draft'"
                 class="relative inline-flex items-center justify-center pb-3 sm:pb-4 text-xs sm:text-md font-medium focus:outline-none whitespace-nowrap"
                 :class="
                   selected
                     ? 'text-gray-800 dark:text-blue-400 border-b-2 border-blue-600 dark:border-blue-400'
                     : 'text-gray-500 dark:text-gray-400 border-b-2 border-transparent'
                 "
               >
                 <IconFileText class="w-4 sm:w-5 h-4 sm:h-5 mr-1 sm:mr-2" :stroke-width="1.5" />
                 Drafts
                 <span v-if="draftCount > 0" class="ml-0.5 sm:ml-2 font-mono text-xs sm:text-sm px-1 sm:px-2 py-0.5 rounded-full bg-gray-100 dark:bg-gray-800/50">{{ draftCount }}</span>
               </button>
             </Tab>
             <Tab v-slot="{ selected }" as="template">
               <button
                 @click="statusFilter = 'closed'"
                 class="relative inline-flex items-center justify-center pb-3 sm:pb-4 text-xs sm:text-md font-medium focus:outline-none whitespace-nowrap"
                 :class="
                   selected
                     ? 'text-gray-800 dark:text-blue-400 border-b-2 border-blue-600 dark:border-blue-400'
                     : 'text-gray-500 dark:text-gray-400 border-b-2 border-transparent'
                 "
               >
                 <IconArchive class="w-4 sm:w-5 h-4 sm:h-5 mr-1 sm:mr-2" :stroke-width="1.5" />
                 Closed
                 <span v-if="closedCount > 0" class="ml-0.5 sm:ml-2 font-mono text-xs sm:text-sm px-1 sm:px-2 py-0.5 rounded-full bg-gray-100 dark:bg-gray-800/50">{{ closedCount }}</span>
               </button>
             </Tab>
             </TabList>
         </TabGroup>
       </div>

       <!-- Jobs List for Applicants -->
       <template v-if="!authStore.isHR">
        <transition-group
          v-if="filteredJobs.length > 0"
          name="list"
          tag="div"
          class="grid gap-6 md:grid-cols-2 lg:grid-cols-3 items-stretch"
        >
          <JobCard
            v-for="job in filteredJobs"
            :key="job.id"
            :job="job"
            :isApplied="isJobApplied(job.id)"
            @view-details="viewJobDetails"
          />
        </transition-group>

        <!-- Empty State for Applicants -->
        <div v-else class="text-center py-16">
          <div class="mb-4">
            <IconFolderOff class="mx-auto w-16 h-16 text-gray-300 dark:text-gray-600" :stroke-width="1.5" />
          </div>
          <h3 class="text-lg font-semibold text-gray-900 dark:text-white mb-2">No jobs available</h3>
          <p class="text-gray-600 dark:text-gray-400">Check back soon for new opportunities.</p>
        </div>
       </template>

       <!-- Jobs Table for HR -->
       <template v-if="authStore.isHR">
        <JobTable
          v-if="filteredJobs.length > 0"
          :filteredJobs="filteredJobs"
          :currentPage="currentPage"
          :itemsPerPage="itemsPerPage"
          @view-details="viewJobDetails"
          @edit-job="editJob"
          @delete-job="deleteJob"
          @prev-page="prevPage"
          @next-page="nextPage"
        />

        <!-- Empty State for HR -->
        <div v-else class="text-center py-16 bg-white dark:bg-gray-800 rounded-xl border border-gray-100 dark:border-gray-600">
          <div class="mb-4">
            <IconBriefcase class="mx-auto w-16 h-16 text-gray-300 dark:text-gray-600" :stroke-width="1.5" />
          </div>
          <h3 class="text-lg font-semibold text-gray-900 dark:text-white mb-2">
            {{ statusFilter === 'Draft' ? 'No drafts yet' : statusFilter === 'closed' ? 'No closed jobs yet' : 'No published jobs yet' }}
          </h3>
          <p class="text-gray-600 dark:text-gray-400">
            {{ statusFilter === 'Draft' ? 'Create and save a job posting as draft to get started.' : statusFilter === 'closed' ? 'Closed job postings will appear here.' : 'Publish a job posting to start receiving applications.' }}
          </p>
        </div>
       </template>
    </div>
  </div>
</template>

<script>
import { toast } from 'vue-sonner';
import { useApplicationStore } from '../stores/applicationStore';
import { useAuthStore } from '../stores/authStore';
import { useConfirmationModalStore } from '../stores/confirmationModalStore';
import { useLoadingStore } from '../stores/loadingStore';
import { useJobStore } from '../stores/jobStore';
import { IconPlus, IconBook, IconFileText, IconArchive, IconChevronLeft, IconBriefcase, IconFolderOff } from '@tabler/icons-vue';
import { TabGroup, TabList, Tab } from '@headlessui/vue';
import apiClient from '../services/api';
import JobCard from '@/components/JobCard.vue';
import JobTable from '@/components/JobTable.vue';
import JobSearchFilter from '@/components/JobSearchFilter.vue';

export default {
  name: 'ExploreView',
  components: {
    JobCard,
    JobTable,
    JobSearchFilter,
    IconPlus,
    IconBook,
    IconFileText,
    IconArchive,
    IconChevronLeft,
    IconBriefcase,
    IconFolderOff,
    TabGroup,
    TabList,
    Tab,
  },
  data() {
    return {
      searchQuery: '',
      statusFilter: 'Published',
      currentPage: 1,
      itemsPerPage: 7,
      jobs: [],
      error: null,
      applicantApplications: [],
    };
  },
  mounted() {
    this.fetchJobs();
    this.fetchApplications();
  },
  computed: {
    authStore() {
      return useAuthStore();
    },
    confirmationModalStore() {
       return useConfirmationModalStore();
     },
     publishedCount() {
       return this.jobs.filter(job => job.status === 'Published').length;
     },
     draftCount() {
       return this.jobs.filter(job => job.status === 'Draft').length;
     },
     closedCount() {
       return this.jobs.filter(job => job.status === 'closed').length;
     },
     filteredJobs() {
      let filtered = this.jobs;

      // Applicants only see published jobs
      if (!this.authStore.isHR) {
        filtered = filtered.filter((job) => job.status === 'Published');
      } else {
        if (this.statusFilter !== 'all') {
          filtered = filtered.filter((job) => job.status === this.statusFilter);
        }
      }

      if (this.searchQuery) {
        const query = this.searchQuery.toLowerCase();
        filtered = filtered.filter(
          (job) =>
            job.title.toLowerCase().includes(query) ||
            job.location.toLowerCase().includes(query) ||
            job.description.toLowerCase().includes(query) ||
            job.jobType.toLowerCase().includes(query)
        );
      }

      return filtered;
    },
  },
  watch: {
    filteredJobs() {
      const totalPages = Math.ceil(
        this.filteredJobs.length / this.itemsPerPage
      );
      if (this.currentPage > totalPages) {
        this.currentPage = totalPages > 0 ? totalPages : 1;
      }
      if (this.filteredJobs.length === 0) {
        this.currentPage = 1;
      }
    },
  },
  methods: {
    async fetchApplications() {
      const authStore = useAuthStore();
      if (!authStore.isLoggedIn || authStore.isHR) {
        return;
      }
      try {
        const response = await apiClient.get('/applicant/applications');
        this.applicantApplications = response.data.applications;
      } catch (error) {
        console.error('Error fetching applications:', error);
      }
    },
    isJobApplied(jobId) {
      return this.applicantApplications.some(app => app.job_id === jobId);
    },
    async fetchJobs() {
       const loadingStore = useLoadingStore();
       const jobStore = useJobStore();
       try {
         loadingStore.startLoading();
         // Use job store with caching
         await jobStore.fetchJobs();
         this.jobs = jobStore.jobs.map(job => {
           // Parse generatedJD - it might be a string or object
           let generatedJD = null;
           if (job.generated_jd) {
             if (typeof job.generated_jd === 'string') {
               try {
                 generatedJD = JSON.parse(job.generated_jd);
               } catch (e) {
                 console.error('Failed to parse generated_jd:', job.generated_jd);
               }
             } else if (typeof job.generated_jd === 'object') {
               generatedJD = job.generated_jd;
             }
           }

           // Create unified job object - prefer generated JD, fallback to API fields
           const mappedJob = {
             id: job.id,
             title: generatedJD?.title || job.title || 'Job Opening',
             description: generatedJD?.overview || job.description || 'Job opening available',
             location: generatedJD?.location || job.location || 'Not specified',
             jobType: generatedJD?.employment_type || job.jobType || 'Full-time',
             status: job.status,
             salary: generatedJD?.salary_range || job.salary || '₹0L - ₹0L',
             postDate: job.created_at,
             // Store full generatedJD (or null if not available)
             generatedJD: generatedJD,
           };
           return mappedJob;
         });
       } catch (error) {
         console.error('Error fetching jobs:', error);
         this.error = 'Failed to load jobs';
         toast.error('Failed to load jobs');
       } finally {
         loadingStore.stopLoading();
       }
     },
    viewJobDetails(job) {
       const authStore = useAuthStore();
       if (authStore.isHR && job.status === 'Draft') {
         this.$router.push(`/jobs/${job.id}/edit`);
       } else {
         const route = authStore.isHR ? `/jobs/${job.id}` : `/explore/${job.id}`;
         this.$router.push(route);
       }
     },

    applyToJob(job) {
      const authStore = useAuthStore();
      if (!authStore.isLoggedIn) {
        this.$router.push('/login');
        return;
      }
      if (!authStore.hasProfile) {
        this.$router.push('/profile-setup');
        toast.info('Please complete your profile before applying for jobs.');
        return;
      }
      const applicationStore = useApplicationStore();
      applicationStore.addApplication(job);
      toast.success(
        `Application submitted for ${job.title} at ${job.company}!`
      );
    },

    editJob(job) {
      toast.info(`Edit job: ${job.title}`);
    },

    deleteJob(jobId) {
      const job = this.jobs.find((j) => j.id === jobId);
      this.confirmationModalStore.open({
        title: 'Delete job posting?',
        description: `"${job.title}" will be permanently deleted. This cannot be undone.`,
        confirmLabel: 'Delete',
        cancelLabel: 'Cancel',
        isDestructive: true,
        onConfirm: () => this.executeDeleteJob(jobId),
      });
    },

    async executeDeleteJob(jobId) {
      const loadingStore = useLoadingStore();
      const jobIndex = this.jobs.findIndex((j) => j.id === jobId);
      const deletedJob = this.jobs[jobIndex];

      // Remove optimistically
      this.jobs.splice(jobIndex, 1);

      try {
        loadingStore.startLoading();
        await apiClient.delete(`/api/job-descriptions/${jobId}`);
        toast.success('Job deleted.');
      } catch (error) {
        // Restore on error
        this.jobs.splice(jobIndex, 0, deletedJob);
        console.error('Error deleting job:', error);
        if (error.response?.status === 403) {
          toast.error('You do not have permission to delete this job.');
        } else if (error.response?.status === 404) {
          toast.error('Job not found.');
        } else {
          toast.error('Failed to delete job.');
        }
      } finally {
        loadingStore.stopLoading();
      }
    },

    prevPage() {
      if (this.currentPage > 1) {
        this.currentPage--;
      }
    },

    nextPage() {
      const totalPages = Math.ceil(
        this.filteredJobs.length / this.itemsPerPage
      );
      if (this.currentPage < totalPages) {
        this.currentPage++;
      }
    },

    goBack() {
      this.$router.push('/');
    },
    },
    };
</script>

<style scoped>
.list-enter-active,
.list-leave-active {
  transition: opacity 0.25s ease, transform 0.25s ease;
  will-change: opacity, transform;
}

.list-enter-from,
.list-leave-to {
  opacity: 0;
  transform: translateY(6px);
}

.list-move {
  transition: transform 0.25s ease;
}
</style>
