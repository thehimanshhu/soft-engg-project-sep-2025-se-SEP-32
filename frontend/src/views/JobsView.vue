<template>
  <div class="bg-background-light dark:bg-background-dark min-h-screen">
    <AppHeader />
    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      <h1 class="text-3xl font-bold text-gray-900 dark:text-white mb-6 font-display leading-extra-tight tracking-extra-tight">Find Your Dream Job</h1>

      <!-- Search Bar -->
      <div class="mb-6">
        <input
          v-model="searchQuery"
          type="text"
          placeholder="Search jobs by title, company, or location..."
          class="w-full px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary focus:border-transparent bg-white dark:bg-gray-800 text-gray-900 dark:text-white"
        />
      </div>

      <!-- Jobs List -->
      <div class="grid gap-6 md:grid-cols-2 lg:grid-cols-3">
        <div
          v-for="job in filteredJobs"
          :key="job.id"
          class="bg-white dark:bg-gray-800 rounded-lg border border-gray-200 dark:border-gray-700 p-6 transition-colors"
        >
          <h2 class="text-xl font-semibold text-gray-900 dark:text-white mb-2">{{ job.title }}</h2>
          <p class="text-gray-600 dark:text-gray-400 mb-1">{{ job.company }}</p>
          <p class="text-gray-500 dark:text-gray-500 mb-3">{{ job.location }}</p>
          <p class="text-sm text-gray-700 dark:text-gray-300 mb-4 font-sans leading-relaxed">{{ job.description.slice(0, 100) }}...</p>
          <div class="flex justify-between items-center">
            <span class="text-lg font-bold text-primary">{{ formatSalary(job.salary) }}</span>
            <button
              @click="viewJobDetails(job)"
              class="btn-secondary"
            >
              View Details
            </button>
          </div>
        </div>
      </div>

      <!-- Job Detail Modal -->
      <div v-if="selectedJob" @click.self="selectedJob = null" class="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50" role="dialog" aria-modal="true" aria-labelledby="modal-title">
        <div @click.stop class="bg-white dark:bg-gray-800 rounded-lg border border-gray-200 dark:border-gray-700 max-w-2xl w-full mx-4 flex flex-col max-h-[90vh]">
          <div class="p-6 overflow-y-auto flex-1">
            <h2 id="modal-title" class="text-2xl font-bold text-gray-900 dark:text-white mb-4 font-display leading-extra-tight tracking-extra-tight">{{ selectedJob.title }}</h2>
            <p class="text-gray-600 dark:text-gray-400 mb-2 font-sans">{{ selectedJob.company }} - {{ selectedJob.location }}</p>
            <p class="text-lg font-semibold text-primary mb-4 font-sans">{{ formatSalary(selectedJob.salary) }}</p>
            <h3 class="text-lg font-semibold text-gray-900 dark:text-white mb-2 font-display leading-extra-tight tracking-extra-tight">Job Description</h3>
            <p class="text-gray-700 dark:text-gray-300 mb-4 font-sans leading-relaxed">{{ selectedJob.description }}</p>
            <h3 class="text-lg font-semibold text-gray-900 dark:text-white mb-2 font-display leading-extra-tight tracking-extra-tight">Requirements</h3>
            <ul class="list-disc list-inside text-gray-700 dark:text-gray-300 mb-6 font-sans">
              <li v-for="req in selectedJob.requirements" :key="req">{{ req }}</li>
            </ul>
          </div>
          <div class="p-6 border-t border-gray-200 dark:border-gray-700 flex justify-end gap-4">
            <button
              @click="selectedJob = null"
              class="btn-secondary"
            >
              Close
            </button>
            <button
              @click="applyToJob(selectedJob)"
              :disabled="isApplied(selectedJob.id)"
              class="btn-primary disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {{ isApplied(selectedJob.id) ? 'Already Applied' : 'Apply Now' }}
            </button>
          </div>
        </div>
      </div>

      <!-- Toast Notification -->
      <div v-if="toast.show" class="fixed bottom-4 right-4 bg-green-500 text-white px-4 py-2 rounded-lg shadow-lg z-50">
        {{ toast.message }}
      </div>
    </div>
  </div>
</template>

<script>
import AppHeader from '../components/AppHeader.vue';
import { useApplicationStore } from '../stores/applicationStore';
import { useAuthStore } from '../stores/authStore';

export default {
  name: 'JobsView',
  components: {
    AppHeader,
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
      return this.jobs.filter(job =>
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
    }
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
      jobs: [
        {
          id: 1,
          title: 'Frontend Developer',
          company: 'Infosys',
          location: 'Bangalore, Karnataka',
          salary: '₹6,00,000 - ₹8,00,000',
          description: 'We are looking for a skilled Frontend Developer to join our team. You will be responsible for building responsive web applications using modern technologies.',
          requirements: ['2+ years of experience with Vue.js', 'Proficiency in HTML, CSS, JavaScript', 'Experience with REST APIs', 'Knowledge of Git']
        },
        {
          id: 2,
          title: 'Backend Engineer',
          company: 'TCS',
          location: 'Mumbai, Maharashtra',
          salary: '₹7,00,000 - ₹10,00,000',
          description: 'Join our backend team to develop scalable server-side applications. Work with Node.js, databases, and cloud services.',
          requirements: ['3+ years of backend development', 'Experience with Node.js and Express', 'Knowledge of SQL and NoSQL databases', 'Familiarity with AWS or similar cloud platforms']
        },
        {
          id: 3,
          title: 'Full Stack Developer',
          company: 'Wipro',
          location: 'Pune, Maharashtra',
          salary: '₹5,50,000 - ₹7,50,000',
          description: 'Seeking a versatile Full Stack Developer to work on both frontend and backend technologies. Help us build innovative web solutions.',
          requirements: ['Experience with MERN stack', 'Understanding of database design', 'Ability to work in agile environments', 'Strong problem-solving skills']
        },
        {
          id: 4,
          title: 'UI/UX Designer',
          company: 'HCL Technologies',
          location: 'Noida, Uttar Pradesh',
          salary: '₹4,50,000 - ₹6,50,000',
          description: 'Create beautiful and user-friendly interfaces for our web and mobile applications. Collaborate with developers to bring designs to life.',
          requirements: ['Proficiency in Figma or Sketch', 'Understanding of user-centered design', 'Portfolio showcasing web and mobile designs', 'Knowledge of design systems']
        },
        {
          id: 5,
          title: 'DevOps Engineer',
          company: 'Tech Mahindra',
          location: 'Hyderabad, Telangana',
          salary: '₹8,00,000 - ₹12,00,000',
          description: 'Manage our infrastructure and deployment pipelines. Ensure reliable and scalable systems for our applications.',
          requirements: ['Experience with Docker and Kubernetes', 'Knowledge of CI/CD pipelines', 'Familiarity with AWS/Azure/GCP', 'Scripting skills in Python or Bash']
        },
        {
          id: 6,
          title: 'Data Analyst',
          company: 'Accenture',
          location: 'Chennai, Tamil Nadu',
          salary: '₹4,00,000 - ₹6,00,000',
          description: 'Analyze data to provide insights for business decisions. Work with large datasets and create visualizations.',
          requirements: ['Proficiency in SQL and Python', 'Experience with Tableau or Power BI', 'Statistical analysis skills', 'Strong communication abilities']
        }
      ]
    };
  },
  methods: {
    handleKeydown(e) {
      if (this.selectedJob && e.key === 'Escape') {
        this.selectedJob = null;
      }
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
        this.toast.message = 'Please complete your profile before applying for jobs.';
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
    formatSalary(salary) {
      return salary.replace(/,00,000/g, 'L');
    }
  }
};
</script>
