<template>
  <div class="bg-background-light dark:bg-background-dark min-h-screen">
    <div
      :class="[
        'max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pb-8',
        !authStore.isLoggedIn ? 'pt-16' : 'pt-5',
      ]"
    >
      <div v-if="!authStore.isHR" class="mb-6">
        <h1 class="heading-1">Jobs</h1>
      </div>
      <div
        v-else
        class="mb-6 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4"
      >
        <h1 class="heading-1">Job Postings</h1>
        <button
          @click="openCreateModal"
          class="btn-primary flex items-center whitespace-nowrap"
        >
          <Plus class="w-4 h-4 mr-1" />
          Create
        </button>
      </div>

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

      <CreateJobModal
        :show="showCreateModal"
        :step="createStep"
        :newJob="newJob"
        :generatedDescription="generatedDescription"
        :errors="errors"
        @close="closeCreateModal"
        @generate-description="generateDescription"
        @back-to-step1="createStep = 1"
        @save-draft="saveDraft"
        @publish-job="publishJob"
        @update:newJob="newJob = $event"
        @update:generatedDescription="generatedDescription = $event"
      />

      <!-- Toast Notification -->
      <div
        v-if="toast.show"
        class="fixed bottom-4 right-4 bg-green-500 text-white px-4 py-2 rounded-lg z-50"
      >
        {{ toast.message }}
      </div>
     </div>
   </div>
</template>

<script>
import { useApplicationStore } from '../stores/applicationStore';
import { useAuthStore } from '../stores/authStore';
import { Plus } from 'lucide-vue-next';
import jobsData from '@/assets/jobs.json';
import JobCard from '@/components/JobCard.vue';
import JobTable from '@/components/JobTable.vue';
import CreateJobModal from '@/components/CreateJobModal.vue';
import JobSearchFilter from '@/components/JobSearchFilter.vue';

export default {
  name: 'ExploreView',
  components: {
    JobCard,
    JobTable,
    CreateJobModal,
    JobSearchFilter,
    Plus,
  },
  computed: {
    authStore() {
      return useAuthStore();
    },
    filteredJobs() {
      let filtered = this.jobs;

      // Filter by status
      if (this.statusFilter !== 'all') {
        filtered = filtered.filter((job) => job.status === this.statusFilter);
      }

      // Filter by search query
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
  mounted() {
    window.addEventListener('keydown', this.handleKeydown);
  },
  beforeUnmount() {
    window.removeEventListener('keydown', this.handleKeydown);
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
      },
      showCreateModal: false,
      createStep: 1,
      newJob: {
        title: '',
        level: '',
        department: '',
        location: '',
      },
      generatedDescription: '',
      isGenerating: false,
      errors: {},
      jobs: jobsData,
    };
  },
  methods: {
    handleKeydown(e) {
      if (this.showCreateModal && e.key === 'Escape') {
        this.closeCreateModal();
      }
    },
    openCreateModal() {
      this.showCreateModal = true;
      this.createStep = 1;
      this.newJob = { title: '', level: '', department: '', location: '' };
      this.generatedDescription = '';
    },
    closeCreateModal() {
      this.showCreateModal = false;
      this.createStep = 1;
    },
    viewJobDetails(job) {
      const authStore = useAuthStore();
      const route = authStore.isHR ? `/jobs/${job.id}` : `/explore/${job.id}`;
      this.$router.push(route);
    },
    applyToJob(job) {
      const authStore = useAuthStore();
      if (!authStore.isLoggedIn) {
        this.$router.push('/login');
        return;
      }
      if (!authStore.hasProfile) {
        this.$router.push('/profile-setup');
        this.toast.message =
          'Please complete your profile before applying for jobs.';
        this.toast.show = true;
        setTimeout(() => {
          this.toast.show = false;
        }, 3000);
        return;
      }
      const applicationStore = useApplicationStore();
      applicationStore.addApplication(job);
      this.toast.message = `Application submitted for ${job.title} at ${job.company}!`;
      this.toast.show = true;
      setTimeout(() => {
        this.toast.show = false;
      }, 3000);
    },
    generateDescription() {
      this.errors = {};
      const trimmedTitle = this.newJob.title.trim();
      const trimmedLevel = this.newJob.level.trim();
      const trimmedDepartment = this.newJob.department.trim();
      const trimmedLocation = this.newJob.location.trim();

      if (!trimmedTitle) {
        this.errors.title = 'Job title is required.';
      } else if (trimmedTitle.length > 100) {
        this.errors.title = 'Job title must be less than 100 characters.';
      }

      if (!trimmedLevel) {
        this.errors.level = 'Level is required.';
      } else if (trimmedLevel.length > 50) {
        this.errors.level = 'Level must be less than 50 characters.';
      }

      if (!trimmedDepartment) {
        this.errors.department = 'Department is required.';
      } else if (trimmedDepartment.length > 100) {
        this.errors.department = 'Department must be less than 100 characters.';
      }

      if (!trimmedLocation) {
        this.errors.location = 'Location is required.';
      } else if (trimmedLocation.length > 100) {
        this.errors.location = 'Location must be less than 100 characters.';
      }

      if (Object.keys(this.errors).length > 0) {
        return;
      }

      // Update newJob with trimmed values
      this.newJob.title = trimmedTitle;
      this.newJob.level = trimmedLevel;
      this.newJob.department = trimmedDepartment;
      this.newJob.location = trimmedLocation;

      this.createStep = 2;
      this.isGenerating = true;
      setTimeout(() => {
        this.generatedDescription = this.mockGenerateDescription();
        this.isGenerating = false;
        this.createStep = 3;
      }, 3000);
    },
    mockGenerateDescription() {
      return `Job Title: ${this.newJob.title}
Level: ${this.newJob.level}
Department: ${this.newJob.department}
Location: ${this.newJob.location}

Job Description:
We are seeking a talented ${this.newJob.level} ${this.newJob.title} to join our ${this.newJob.department} team in ${this.newJob.location}. This is a great opportunity to work on exciting projects and contribute to our company's success.

Responsibilities:
- Develop and maintain software applications
- Collaborate with cross-functional teams
- Ensure code quality and best practices
- Participate in agile development processes

Requirements:
- Bachelor's degree in Computer Science or related field
- ${this.newJob.level} level experience in software development
- Strong knowledge of programming languages
- Excellent problem-solving skills

Benefits:
- Competitive salary
- Health insurance
- Flexible work arrangements
- Professional development opportunities

If you are passionate about technology and want to make an impact, we encourage you to apply!`;
    },
    saveDraft() {
      // Simulate saving draft
      this.closeCreateModal();
      this.toast.message = 'Job saved as draft!';
      this.toast.show = true;
      setTimeout(() => {
        this.toast.show = false;
      }, 3000);
    },
    publishJob() {
      // Simulate publishing
      const newId = this.jobs.length + 1;
      const newJobObj = {
        id: newId,
        title: this.newJob.title,
        company: 'Your Company', // Placeholder
        location: this.newJob.location,
        salary: '₹6,00,000 - ₹10,00,000', // Placeholder
        description: this.generatedDescription,
        requirements: [
          'Relevant experience required',
          'Strong technical skills',
        ], // Placeholder
      };
      this.jobs.push(newJobObj);
      this.closeCreateModal();
      this.toast.message = 'Job posted successfully!';
      this.toast.show = true;
      setTimeout(() => {
        this.toast.show = false;
      }, 3000);
    },
    editJob() {
      // Stub for editing
      alert('Edit functionality coming soon!');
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
