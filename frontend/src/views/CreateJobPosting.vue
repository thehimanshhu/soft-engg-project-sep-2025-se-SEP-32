<!-- src/views/CreateJobPosting.vue -->
<template>
  <div class="bg-background-light dark:bg-background-dark min-h-screen">
    <div class="max-w-3xl mx-auto px-4 sm:px-6 lg:px-8 pt-10 pb-20">

      <!-- Header -->
      <div class="flex items-center justify-between mb-2">
        <h1 class="text-3xl font-bold text-gray-900 dark:text-white">
          Create a new job posting
        </h1>
        <!-- BACK BUTTON -->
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
      </div>
      <p class="text-gray-600 dark:text-gray-400 mb-8">
        Fill in the details below to get started.
      </p>

      <form @submit.prevent="onGenerate" class="space-y-8">

        <!-- Job Title -->
        <div>
          <label class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">Job Title</label>
          <input v-model="form.title" type="text" required
            class="w-full px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-800 text-gray-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-primary"
            placeholder="Data Analyst" />
        </div>

        <!-- Level + Department -->
        <div class="grid md:grid-cols-2 gap-6">
          <div>
            <label class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">Level</label>
            <select v-model="form.level" required
              class="w-full px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-800 text-gray-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-primary">
              <option value="" disabled>Select level</option>
              <option>Junior</option><option>Mid</option><option>Senior</option><option>Lead</option>
            </select>
          </div>
          <div>
            <label class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">Department</label>
            <select v-model="form.department" required
              class="w-full px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-800 text-gray-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-primary">
              <option value="" disabled>Select department</option>
              <option>Engineering</option><option>Product</option><option>Marketing</option><option>HR</option>
            </select>
          </div>
        </div>

        <!-- Location + Employment Type -->
        <div class="grid md:grid-cols-2 gap-6">
          <div>
            <label class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">Location</label>
            <select v-model="form.location" required
              class="w-full px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-800 text-gray-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-primary">
              <option value="" disabled>Select location</option>
              <option>Remote</option><option>New York</option><option>San Francisco</option><option>London</option>
            </select>
          </div>
          <div>
            <label class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">Employment Type</label>
            <select v-model="form.employmentType" required
              class="w-full px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-800 text-gray-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-primary">
              <option value="" disabled>Select type</option>
              <option>Full-time</option><option>Part-time</option><option>Contract</option>
            </select>
          </div>
        </div>

        <!-- Required Skills -->
        <div>
          <label class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">Required Skills</label>
          <textarea v-model="form.skills" rows="3"
            class="w-full px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-800 text-gray-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-primary"
            placeholder="DataScience , Python"></textarea>
          <p class="mt-1 text-xs text-gray-500 dark:text-gray-400">Separate skills with a comma.</p>
        </div>

        <!-- Generate Button -->
        <div class="flex justify-center">
          <button type="submit" :disabled="generating"
            class="px-6 py-2 border border-gray-300 dark:border-gray-600 rounded-lg font-medium text-gray-900 dark:text-white bg-white dark:bg-gray-800 hover:bg-gray-50 dark:hover:bg-gray-700 transition-colors disabled:opacity-50">
            <span v-if="!generating">Generate Job Description</span>
            <span v-else class="flex items-center">
              <svg class="animate-spin -ml-1 mr-2 h-4 w-4 text-primary" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
                <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
              </svg>
              Generating…
            </span>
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
    async onGenerate() {
      this.generating = true;
      await new Promise(r => setTimeout(r, 3000));
      const description = this.mockGenerate();
      this.generating = false;

      this.$router.push({
        path: '/jobs/description',
        query: { desc: btoa(unescape(encodeURIComponent(description))) }
      });
    },
    mockGenerate() {
      const skills = this.form.skills.split(',').map(s => s.trim()).filter(Boolean).join(' • ');
      return `Job Title: ${this.form.title}
Level: ${this.form.level}
Department: ${this.form.department}
Location: ${this.form.location}
Employment Type: ${this.form.employmentType}

Required Skills: ${skills || '—'}

Job Description:
We are looking for a ${this.form.level} ${this.form.title} to join our ${this.form.department} team. 
This is a ${this.form.employmentType} ${this.form.location === 'Remote' ? 'remote' : this.form.location} role.

Responsibilities
• Collaborate with cross-functional teams
• Deliver high-quality work on time
• Continuously improve processes

Qualifications
• Proven experience in ${this.form.title}
• Proficiency in ${skills || 'relevant tools'}
• Strong communication skills

We offer competitive compensation, flexible work hours, and a supportive environment.`;
    },
  },
};
</script>