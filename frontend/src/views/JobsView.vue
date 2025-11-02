<template>
  <div class="bg-background-light dark:bg-background-dark min-h-screen">
    <div
      :class="[
        'max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pb-8',
        !authStore.isLoggedIn ? 'pt-16' : 'pt-5',
      ]"
    >
      <h1 v-if="!authStore.isHR" class="heading-1 mb-6">Jobs</h1>
      <h1 v-else class="heading-1 mb-6">Manage Job Postings</h1>

      <!-- HR Create Button -->
      <div v-if="authStore.isHR" class="mb-6">
        <button @click="openCreateModal" class="btn-primary flex items-center">
          <Plus class="w-4 h-4 mr-2" />
          Create New Job
        </button>
      </div>

      <!-- Search Bar -->
      <div class="mb-6">
        <input
          v-model="searchQuery"
          type="text"
          placeholder="Search jobs by title, company, or location..."
          class="input"
        />
      </div>

      <!-- Jobs List for Applicants -->
      <div
        v-if="!authStore.isHR"
        class="grid gap-6 md:grid-cols-2 lg:grid-cols-3 items-stretch"
      >
        <div
          v-for="job in filteredJobs"
          :key="job.id"
          class="card flex flex-col justify-between h-full min-h-[250px] group"
        >
          <button
            @click="viewJobDetails(job)"
            class="w-full h-full text-left focus:outline-none"
          >
            <div>
              <h2
                class="text-lg font-semibold text-gray-700 dark:text-white mb-1"
              >
                {{ job.title }}
              </h2>
              <p
                class="text-sm text-gray-500 dark:text-gray-400 mb-1 font-medium"
              >
                {{ job.company }}
              </p>
              <p class="text-xs text-gray-500 dark:text-gray-500 mb-4">
                {{ job.location }}
              </p>

              <p
                class="text-sm text-gray-700 dark:text-gray-300 leading-relaxed mb-6 line-clamp-3"
              >
                {{ job.description }}
              </p>
            </div>

            <div
              class="flex items-center border-t border-gray-100 dark:border-gray-700 pt-4 mt-auto"
            >
              <span
                class="text-sm text-gray-600 dark:text-gray-400 font-medium"
              >
                {{ formatSalary(job.salary) }}
              </span>
              <ChevronRight
                class="w-4 h-4 text-gray-400 ml-auto opacity-0 group-hover:opacity-100 transition-opacity"
              />
            </div>
          </button>
        </div>
      </div>

      <!-- Jobs Table for HR -->
      <div
        v-else
        class="bg-white dark:bg-gray-800 rounded-lg border border-gray-200 dark:border-gray-700 overflow-hidden"
      >
        <table class="w-full">
          <thead class="bg-gray-50 dark:bg-gray-700">
            <tr>
              <th
                class="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-300 uppercase tracking-wider"
              >
                Title
              </th>
              <th
                class="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-300 uppercase tracking-wider"
              >
                Company
              </th>
              <th
                class="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-300 uppercase tracking-wider"
              >
                Location
              </th>
              <th
                class="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-300 uppercase tracking-wider"
              >
                Salary
              </th>
              <!-- hidden actions for alignment -->
              <th class="px-6 py-3">
                <span class="sr-only">Actions</span>
              </th>
            </tr>
          </thead>
          <tbody
            class="bg-white dark:bg-gray-800 divide-y divide-gray-200 dark:divide-gray-700"
          >
            <tr
              v-for="(job, index) in filteredJobs"
              :key="job.id"
              @click="viewJobDetails(job)"
              class="hover:bg-gray-50 dark:hover:bg-gray-700 cursor-pointer"
            >
              <td
                class="cursor-pointer transition-colors px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900 dark:text-white"
              >
                {{ job.title }}
              </td>
              <td
                class="px-6 py-4 whitespace-nowrap text-sm text-gray-500 dark:text-gray-300"
              >
                {{ job.company }}
              </td>
              <td
                class="px-6 py-4 whitespace-nowrap text-sm text-gray-500 dark:text-gray-300"
              >
                {{ job.location }}
              </td>
              <td
                class="px-6 py-4 whitespace-nowrap text-sm text-gray-500 dark:text-gray-300"
              >
                {{ formatSalary(job.salary) }}
              </td>
              <td
                class="px-6 py-4 whitespace-nowrap text-right text-sm font-medium"
                @click.stop
              >
                <Menu as="div" class="relative inline-block text-left">
                  <MenuButton
                    class="inline-flex justify-center w-full rounded-md p-1 text-gray-400 hover:text-gray-700 hover:bg-gray-100 dark:text-gray-400 dark:hover:text-gray-200 focus:outline-none focus:ring-2 focus:ring-primary focus:ring-offset-1 dark:focus:ring-offset-gray-800"
                  >
                    <!-- vertical kebab -->
                    <svg
                      xmlns="http://www.w3.org/2000/svg"
                      class="h-5 w-5"
                      viewBox="0 0 24 24"
                      fill="currentColor"
                    >
                      <circle cx="12" cy="5" r="1.5" />
                      <circle cx="12" cy="12" r="1.5" />
                      <circle cx="12" cy="19" r="1.5" />
                    </svg>
                  </MenuButton>

                  <Transition
                    enter-active-class="transition ease-out duration-100"
                    enter-from-class="transform opacity-0 scale-95"
                    enter-to-class="transform opacity-100 scale-100"
                    leave-active-class="transition ease-in duration-75"
                    leave-from-class="transform opacity-100 scale-100"
                    leave-to-class="transform opacity-0 scale-95"
                  >
                    <MenuItems
                      :class="[
                        'absolute right-0 z-10 w-32 border border-gray-200 dark:border-gray-700 bg-white dark:bg-gray-800 focus:outline-none shadow-lg rounded-2xl transition-all p-2',
                        index >= filteredJobs.length - 2
                          ? 'bottom-full origin-bottom-right'
                          : ' origin-top-right ',
                      ]"
                    >
                      <div class="">
                        <MenuItem>
                          <button
                            @click="editJob(job)"
                            class="flex w-full items-center gap-2 text-left px-2 py-2 text-sm text-neutral-600 dark:text-grey-400 hover:bg-gray-100 dark:hover:bg-gray-700 rounded-xl"
                          >
                            <Pencil class="w-4 h-4" />
                            Edit
                          </button>
                        </MenuItem>
                        <MenuItem>
                          <button
                            @click="deleteJob(job.id)"
                            class="flex w-full items-center gap-2 text-left px-2 py-2 text-sm text-red-600 dark:text-red-400 hover:bg-red-50 dark:hover:bg-red-700 rounded-xl"
                          >
                            <Trash2 class="w-4 h-4" />

                            Delete
                          </button>
                        </MenuItem>
                      </div>
                    </MenuItems>
                  </Transition>
                </Menu>
              </td>

              <!-- <td class="px-6 py-4 whitespace-nowrap text-sm font-medium">
                <button
                  @click="viewJobDetails(job)"
                  class="text-primary hover:text-primary-dark mr-4"
                >
                  View
                </button>
                <button
                  @click="editJob"
                  class="text-blue-600 hover:text-blue-900 dark:text-blue-400 dark:hover:text-blue-300"
                >
                  Edit
                </button>
              </td> -->
            </tr>
          </tbody>
        </table>
      </div>

      <!-- Job Detail Modal -->
      <div
        v-if="selectedJob"
        @click.self="selectedJob = null"
        class="fixed inset-0 bg-black bg-opacity-50 backdrop-blur-sm flex items-center justify-center z-50"
        role="dialog"
        aria-modal="true"
        aria-labelledby="modal-title"
      >
        <div
          @click.stop
          class="bg-gray-50 dark:bg-gray-900 rounded-2xl max-w-2xl w-full mx-4 flex flex-col max-h-[90vh] border border-gray-200 dark:border-gray-700"
        >
          <div class="p-8 overflow-y-auto flex-1">
            <h2
              id="modal-title"
              class="text-xl font-bold text-gray-900 dark:text-white mb-8 font-display leading-extra-tight tracking-extra-tight"
            >
              {{ selectedJob.title }}
            </h2>
            <hr class="mb-8 border-gray-200 dark:border-gray-700" />
            <div class="flex flex-col gap-4 mb-8">
              <div class="text-gray-600 dark:text-gray-400 font-sans text-sm">
                {{ selectedJob.company }} • {{ selectedJob.location }}
              </div>
              <div
                class="text-base font-semibold text-gray-700 dark:text-gray-300 font-sans"
              >
                {{ formatSalary(selectedJob.salary) }}
              </div>
            </div>
            <hr class="mb-8 border-gray-200 dark:border-gray-700" />
            <h3
              class="text-base font-semibold text-gray-900 dark:text-white mb-6 font-display leading-extra-tight tracking-extra-tight"
            >
              Job Description
            </h3>
            <p
              class="text-gray-700 dark:text-gray-300 mb-8 font-sans leading-relaxed text-sm"
            >
              {{ selectedJob.description }}
            </p>
            <hr class="mb-8 border-gray-200 dark:border-gray-700" />
            <h3
              class="text-base font-semibold text-gray-900 dark:text-white mb-6 font-display leading-extra-tight tracking-extra-tight"
            >
              Requirements
            </h3>
            <div class="flex flex-wrap gap-2 mb-8">
              <span
                v-for="req in selectedJob.requirements"
                :key="req"
                class="bg-gray-100 dark:bg-gray-700 text-gray-700 dark:text-gray-300 px-3 py-1 rounded-full text-sm font-sans"
              >
                {{ req }}
              </span>
            </div>
          </div>
          <div
            class="p-6 border-t border-gray-200 dark:border-gray-700 flex justify-end gap-4"
          >
            <button @click="selectedJob = null" class="btn-secondary">
              Close
            </button>
            <button
              v-if="!authStore.isHR"
              @click="applyToJob(selectedJob)"
              :disabled="isApplied(selectedJob.id)"
              class="btn-primary disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {{ isApplied(selectedJob.id) ? 'Already Applied' : 'Apply Now' }}
            </button>
          </div>
        </div>
      </div>

      <!-- Create Job Modal -->
      <div
        v-if="showCreateModal"
        @click.self="closeCreateModal"
        class="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50"
        role="dialog"
        aria-modal="true"
      >
        <div
          @click.stop
          class="bg-gray-50 dark:bg-gray-900 rounded-lg border border-gray-200 dark:border-gray-700 max-w-2xl w-full mx-4 max-h-[90vh] overflow-y-auto"
        >
          <div class="p-6">
            <h2 class="text-2xl font-bold text-gray-900 dark:text-white mb-4">
              Create New Job Posting
            </h2>

            <!-- Step 1: Job Details -->
            <div v-if="createStep === 1">
              <form @submit.prevent="generateDescription" class="space-y-4">
                <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div>
                    <label
                      for="jobTitle"
                      class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1"
                      >Job Title</label
                    >
                    <input
                      id="jobTitle"
                      v-model="newJob.title"
                      type="text"
                      required
                      placeholder="e.g. Software Engineer"
                      :class="['input', errors.title ? 'border-red-500' : '']"
                    />
                    <p v-if="errors.title" class="text-red-500 text-sm mt-1">
                      {{ errors.title }}
                    </p>
                  </div>
                  <div>
                    <label
                      for="level"
                      class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1"
                      >Level</label
                    >
                    <input
                      id="level"
                      v-model="newJob.level"
                      type="text"
                      required
                      placeholder="e.g. Senior, Junior"
                      :class="['input', errors.level ? 'border-red-500' : '']"
                    />
                    <p v-if="errors.level" class="text-red-500 text-sm mt-1">
                      {{ errors.level }}
                    </p>
                  </div>
                  <div>
                    <label
                      for="department"
                      class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1"
                      >Department</label
                    >
                    <input
                      id="department"
                      v-model="newJob.department"
                      type="text"
                      required
                      placeholder="e.g. Engineering"
                      :class="[
                        'input',
                        errors.department ? 'border-red-500' : '',
                      ]"
                    />
                    <p
                      v-if="errors.department"
                      class="text-red-500 text-sm mt-1"
                    >
                      {{ errors.department }}
                    </p>
                  </div>
                  <div>
                    <label
                      for="location"
                      class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1"
                      >Location</label
                    >
                    <input
                      id="location"
                      v-model="newJob.location"
                      type="text"
                      required
                      placeholder="e.g. New York, NY"
                      :class="[
                        'input',
                        errors.location ? 'border-red-500' : '',
                      ]"
                    />
                    <p v-if="errors.location" class="text-red-500 text-sm mt-1">
                      {{ errors.location }}
                    </p>
                  </div>
                </div>
                <div class="flex justify-end gap-4 mt-6">
                  <button
                    type="button"
                    @click="closeCreateModal"
                    class="btn-secondary"
                  >
                    Cancel
                  </button>
                  <button type="submit" class="btn-primary">
                    Generate Description
                  </button>
                </div>
              </form>
            </div>

            <!-- Step 2: Generation -->
            <div v-if="createStep === 2" class="text-center py-8">
              <svg
                class="w-8 h-8 mx-auto mb-4 animate-spin opacity-30"
                viewBox="0 0 1000 1000"
                xmlns="http://www.w3.org/2000/svg"
                fill="none"
              >
                <path
                  fill="black"
                  fill-rule="evenodd"
                  d="M68.692 334.16c-91.59 91.589-91.59 240.085 0 331.674L334.16 931.302c91.589 91.588 240.085 91.588 331.674-.001l265.468-265.467c91.588-91.59 91.588-240.085-.001-331.674L665.834 68.692c-91.59-91.59-240.085-91.59-331.674 0L68.692 334.16Zm431.302 330.06c90.694 0 164.216-73.522 164.216-164.216s-73.522-164.216-164.216-164.216-164.216 73.522-164.216 164.216S409.3 664.22 499.994 664.22Z"
                  clip-rule="evenodd"
                />
              </svg>
              <p class="text-gray-600 dark:text-gray-400">
                Generating your job description...
              </p>
            </div>

            <!-- Step 3: Review and Publish -->
            <div v-if="createStep === 3">
              <div class="mb-4">
                <label
                  class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2"
                  >Generated Job Description</label
                >
                <textarea
                  v-model="generatedDescription"
                  class="w-full h-64 px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-md focus:outline-none focus:ring-2 focus:ring-primary focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-white resize-none"
                ></textarea>
              </div>
              <div class="flex justify-between items-center">
                <button @click="createStep = 1" class="btn-secondary">
                  Back
                </button>
                <div class="flex gap-4">
                  <button @click="saveDraft" class="btn-secondary">
                    Save Draft
                  </button>
                  <button @click="publishJob" class="btn-primary">
                    Publish Job
                  </button>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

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
import { Menu, MenuButton, MenuItems, MenuItem } from '@headlessui/vue';
import { Pencil, Trash2, Plus, ChevronRight } from 'lucide-vue-next';

export default {
  name: 'JobsView',
  components: {
    Menu,
    MenuButton,
    MenuItems,
    MenuItem,
    Pencil,
    Trash2,
    Plus,
    ChevronRight,
  },
  computed: {
    authStore() {
      return useAuthStore();
    },
    filteredJobs() {
      if (!this.searchQuery) {
        return this.jobs;
      }
      const query = this.searchQuery.toLowerCase();
      return this.jobs.filter(
        (job) =>
          job.title.toLowerCase().includes(query) ||
          job.company.toLowerCase().includes(query) ||
          job.location.toLowerCase().includes(query) ||
          job.description.toLowerCase().includes(query)
      );
    },
    isApplied() {
      return (jobId) => {
        const applicationStore = useApplicationStore();
        return applicationStore.isApplied(jobId);
      };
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
      selectedJob: null,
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
      jobs: [
        {
          id: 1,
          title: 'Frontend Developer',
          company: 'Infosys',
          location: 'Bangalore, Karnataka',
          salary: '₹6,00,000 - ₹8,00,000',
          description:
            'We are looking for a skilled Frontend Developer to join our team. You will be responsible for building responsive web applications using modern technologies.',
          requirements: [
            '2+ years of experience with Vue.js',
            'Proficiency in HTML, CSS, JavaScript',
            'Experience with REST APIs',
            'Knowledge of Git',
          ],
        },
        {
          id: 2,
          title: 'Backend Engineer',
          company: 'TCS',
          location: 'Mumbai, Maharashtra',
          salary: '₹7,00,000 - ₹10,00,000',
          description:
            'Join our backend team to develop scalable server-side applications. Work with Node.js, databases, and cloud services.',
          requirements: [
            '3+ years of backend development',
            'Experience with Node.js and Express',
            'Knowledge of SQL and NoSQL databases',
            'Familiarity with AWS or similar cloud platforms',
          ],
        },
        {
          id: 3,
          title: 'Full Stack Developer',
          company: 'Wipro',
          location: 'Pune, Maharashtra',
          salary: '₹5,50,000 - ₹7,50,000',
          description:
            'Seeking a versatile Full Stack Developer to work on both frontend and backend technologies. Help us build innovative web solutions.',
          requirements: [
            'Experience with MERN stack',
            'Understanding of database design',
            'Ability to work in agile environments',
            'Strong problem-solving skills',
          ],
        },
        {
          id: 4,
          title: 'UI/UX Designer',
          company: 'HCL Technologies',
          location: 'Noida, Uttar Pradesh',
          salary: '₹4,50,000 - ₹6,50,000',
          description:
            'Create beautiful and user-friendly interfaces for our web and mobile applications. Collaborate with developers to bring designs to life.',
          requirements: [
            'Proficiency in Figma or Sketch',
            'Understanding of user-centered design',
            'Portfolio showcasing web and mobile designs',
            'Knowledge of design systems',
          ],
        },
        {
          id: 5,
          title: 'DevOps Engineer',
          company: 'Tech Mahindra',
          location: 'Hyderabad, Telangana',
          salary: '₹8,00,000 - ₹12,00,000',
          description:
            'Manage our infrastructure and deployment pipelines. Ensure reliable and scalable systems for our applications.',
          requirements: [
            'Experience with Docker and Kubernetes',
            'Knowledge of CI/CD pipelines',
            'Familiarity with AWS/Azure/GCP',
            'Scripting skills in Python or Bash',
          ],
        },
        {
          id: 6,
          title: 'Data Analyst',
          company: 'Accenture',
          location: 'Chennai, Tamil Nadu',
          salary: '₹4,00,000 - ₹6,00,000',
          description:
            'Analyze data to provide insights for business decisions. Work with large datasets and create visualizations.',
          requirements: [
            'Proficiency in SQL and Python',
            'Experience with Tableau or Power BI',
            'Statistical analysis skills',
            'Strong communication abilities',
          ],
        },
      ],
    };
  },
  methods: {
    handleKeydown(e) {
      if (this.selectedJob && e.key === 'Escape') {
        this.selectedJob = null;
      }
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
      this.selectedJob = job;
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
        this.selectedJob = null;
        setTimeout(() => {
          this.toast.show = false;
        }, 3000);
        return;
      }
      const applicationStore = useApplicationStore();
      applicationStore.addApplication(job);
      this.toast.message = `Application submitted for ${job.title} at ${job.company}!`;
      this.toast.show = true;
      this.selectedJob = null;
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
    formatSalary(salary) {
      return salary
        .split('-')
        .map((s) => {
          const n = parseInt(s.replace(/[^\d]/g, ''), 10);
          if (isNaN(n)) return s.trim();
          if (n >= 100000)
            return '₹' + (n / 100000).toFixed(n % 100000 === 0 ? 0 : 1) + 'L';
          return '₹' + n;
        })
        .join(' - ');
    },
  },
};
</script>
