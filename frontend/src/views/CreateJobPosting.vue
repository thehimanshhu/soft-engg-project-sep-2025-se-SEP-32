<template>
  <div class="bg-background-light dark:bg-background-dark min-h-screen">
    <div class="max-w-3xl mx-auto px-4 sm:px-6 lg:px-8 pt-10 pb-20">

      <!-- Header with Back Button -->
      <div class="flex items-center justify-between mb-2">
        <h1 class="text-3xl font-bold text-gray-900 dark:text-white">
          Create a new job posting
        </h1>
        <!-- BACK BUTTON – NOW WORKING -->
        <button @click="goBack" class="btn-secondary flex items-center text-sm font-medium">
          <svg class="w-4 h-4 mr-1.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 19l-7-7 7-7"></path>
          </svg>
          Back
        </button>
      </div>
      <p class="text-gray-600 dark:text-gray-400 mb-8">
        Fill in the details below to get started.
      </p>

      <form @submit.prevent="onGenerate" class="space-y-8">

        <!-- Job Title -->
        <div>
          <label class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">Job Title</label>
          <input v-model="form.title" type="text" required
            class="input w-full"
            placeholder="e.g. Senior Data Analyst" />
        </div>

        <!-- Level + Department -->
        <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div>
            <label class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">Level</label>
            <select v-model="form.level" required class="input w-full">
              <option value="" disabled>Select level</option>
              <option>Junior</option>
              <option>Mid</option>
              <option>Senior</option>
              <option>Lead</option>
            </select>
          </div>
          <div>
            <label class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">Department</label>
            <select v-model="form.department" required class="input w-full">
              <option value="" disabled>Select department</option>
              <option>Engineering</option>
              <option>Product</option>
              <option>Marketing</option>
              <option>HR</option>
            </select>
          </div>
        </div>

        <!-- Location + Employment Type -->
        <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div>
            <label class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">Location</label>
            <select v-model="form.location" required class="input w-full">
              <option value="" disabled>Select location</option>
              <option>Remote</option>
              <option>New York</option>
              <option>San Francisco</option>
              <option>London</option>
            </select>
          </div>
          <div>
            <label class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">Employment Type</label>
            <select v-model="form.employmentType" required class="input w-full">
              <option value="" disabled>Select type</option>
              <option>Full-time</option>
              <option>Part-time</option>
              <option>Contract</option>
            </select>
          </div>
        </div>

        <!-- Required Skills -->
        <div>
          <label class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">Required Skills</label>
          <textarea v-model="form.skills" rows="3"
            class="input w-full resize-none py-3"
            placeholder="Python, SQL, Data Visualization, AWS"></textarea>
          <p class="mt-2 text-sm text-gray-500 dark:text-gray-400">Separate skills with commas.</p>
        </div>

        <!-- Generate Button -->
        <div class="flex justify-center pt-6">
          <button type="submit" :disabled="generating"
            class="btn-primary px-8 py-3 text-base font-medium flex items-center space-x-2 disabled:opacity-70 disabled:cursor-not-allowed">
            <svg v-if="generating" class="animate-spin h-5 w-5 text-white" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
              <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
              <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
            </svg>
            <span>{{ generating ? 'Generating…' : 'Generate Job Description' }}</span>
          </button>
        </div>
      </form>
    </div>
  </div>
</template>

<script>
export default {
  name: 'CreateJobPosting',
  data() {
    return {
      form: {
        title: '',
        level: '',
        department: '',
        location: '',
        employmentType: '',
        skills: '',
      },
      generating: false,
    };
  },
  methods: {
    // FIXED: Back button now works!
    goBack() {
      this.$router.push('/jobs');
    },

    async onGenerate() {
      if (!this.form.title || !this.form.level || !this.form.department || !this.form.location || !this.form.employmentType) {
        alert('Please fill in all required fields.');
        return;
      }

      this.generating = true;
      await new Promise(r => setTimeout(r, 3000)); // Simulate AI generation
      const description = this.mockGenerate();
      this.generating = false;

      this.$router.push({
        path: '/jobs/description',
        query: { desc: btoa(unescape(encodeURIComponent(description))) }
      });
    },

    mockGenerate() {
      const skills = this.form.skills
        .split(',')
        .map(s => s.trim())
        .filter(Boolean)
        .join(' • ') || '—';

      return `Job Title: ${this.form.title}
Level: ${this.form.level}
Department: ${this.form.department}
Location: ${this.form.location}
Employment Type: ${this.form.employmentType}

Required Skills: ${skills}

Job Description:
We are looking for a ${this.form.level} ${this.form.title} to join our ${this.form.department} team. 
This is a ${this.form.employmentType} ${this.form.location === 'Remote' ? 'remote' : this.form.location} role.

Responsibilities
• Collaborate with cross-functional teams
• Deliver high-quality work on time
• Continuously improve processes

Qualifications
• Proven experience in ${this.form.title}
• Proficiency in ${skills}
• Strong communication skills

We offer competitive compensation, flexible work hours, and a supportive environment.`;
    },
  },
};
</script>