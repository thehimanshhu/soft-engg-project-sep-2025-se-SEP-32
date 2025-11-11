<template>
  <div class="bg-background-light dark:bg-background-dark min-h-screen">
    <div
      :class="[
        'max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pb-8',
        !authStore.isLoggedIn ? 'pt-16' : 'pt-5',
      ]"
    >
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
          class="btn-primary flex items-center whitespace-nowrap"
        >
          <IconPlus class="w-4 h-4 mr-1" />
          Create
        </button>
      </div>

      <!-- Search & Filter -->
      <JobSearchFilter :isHR="authStore.isHR" />

      <!-- Jobs List for Applicants -->
      <transition-group
        v-if="!authStore.isHR"
        name="list"
        tag="div"
        class="grid gap-6 md:grid-cols-2 lg:grid-cols-3 items-stretch"
      >
        <JobCard
          v-for="job in filteredJobs"
          :key="job.id"
          :job="job"
          @view-details="viewJobDetails"
        />
      </transition-group>

      <!-- Jobs Table for HR -->
      <JobTable
        v-if="authStore.isHR"
        :filteredJobs="filteredJobs"
        :currentPage="currentPage"
        :itemsPerPage="itemsPerPage"
        @view-details="viewJobDetails"
        @edit-job="editJob"
        @delete-job="deleteJob"
        @prev-page="prevPage"
        @next-page="nextPage"
      />

      <!-- Toast Notification -->
      <div
        v-if="toast.show"
        class="fixed bottom-4 right-4 bg-green-500 text-white px-4 py-2 rounded-lg shadow-lg z-50 transition-opacity duration-300"
      >
        {{ toast.message }}
      </div>
    </div>
  </div>
</template>

<script>
import { useApplicationStore } from '../stores/applicationStore';
import { useAuthStore } from '../stores/authStore';
import { useConfirmationModalStore } from '../stores/confirmationModalStore';
import { IconPlus } from '@tabler/icons-vue';
import jobsData from '@/assets/jobs.json';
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
  },
  data() {
    return {
      searchQuery: '',
      statusFilter: 'all',
      currentPage: 1,
      itemsPerPage: 7,
      toast: {
        show: false,
        message: '',
        Show(message) {
          this.message = message;
          this.show = true;
          setTimeout(() => {
            this.show = false;
          }, 3000);
        },
      },
      jobs: jobsData,
    };
  },
  computed: {
    authStore() {
      return useAuthStore();
    },
    confirmationModalStore() {
      return useConfirmationModalStore();
    },
    filteredJobs() {
      let filtered = this.jobs;

      // Applicants only see open jobs
      if (!this.authStore.isHR) {
        filtered = filtered.filter((job) => job.status === 'open');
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
    viewJobDetails(job) {
      const authStore = useAuthStore();
      const route = authStore.isHR ? `/jobs/${job.id}` : `/explore/${job.id}`;
      this.$router.push(route);
    },

    // FIXED: 'job' is now USED in toast
    applyToJob(job) {
      const authStore = useAuthStore();
      if (!authStore.isLoggedIn) {
        this.$router.push('/login');
        return;
      }
      if (!authStore.hasProfile) {
        this.$router.push('/profile-setup');
        this.toast.Show(
          'Please complete your profile before applying for jobs.'
        );
        return;
      }
      const applicationStore = useApplicationStore();
      applicationStore.addApplication(job);
      this.toast.Show(
        `Application submitted for ${job.title} at ${job.company}!`
      );
    },

    // 'job' is used in alert and confirm
    editJob(job) {
      alert(`Edit job: ${job.title}`);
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

    executeDeleteJob(jobId) {
      this.jobs = this.jobs.filter((j) => j.id !== jobId);
      this.toast.Show('Job deleted.');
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
