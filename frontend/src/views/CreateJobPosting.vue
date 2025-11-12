<template>
  <div class="bg-background-light dark:bg-background-dark min-h-screen">
    <div class="max-w-3xl mx-auto px-4 sm:px-6 lg:px-8 pt-6 pb-20">
      <!-- Back Button -->
      <button
        @click="goBack"
        class="btn-secondary mb-8 flex items-center text-sm"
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

      <!-- Header -->
      <div class="mb-8">
        <h1 class="text-3xl font-bold dark:text-white mb-2 heading-1">
          Create a new job posting
        </h1>
        <p class="text-gray-600 dark:text-gray-400">
          Fill in the details below to get started.
        </p>
      </div>

      <form @submit.prevent="onGenerate" class="space-y-6">
        <!-- Job Title -->
        <div>
          <label
            class="block text-sm font-semibold text-gray-700 dark:text-gray-300 mb-2"
          >
            <span class="flex items-center">
              <span>Title</span>
            </span>
          </label>
          <input
            v-model="form.title"
            type="text"
            required
            class="input w-full"
            placeholder="e.g. Senior Software Engineer, Product Manager"
          />
        </div>

        <!-- Level + Department -->
        <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
          <ListboxSelector
            v-model="form.level"
            label="Level"
            placeholder="Select"
            :options="levelOptions"
            :show-label="true"
          />
          <ListboxSelector
            v-model="form.department"
            label="Department"
            placeholder="Select"
            :options="departmentOptions"
            :show-label="true"
          />
        </div>

        <!-- Location + Employment Type -->
        <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
          <ListboxSelector
            v-model="form.location"
            label="Location"
            placeholder="Select"
            :grouped-options="locationGroups"
            :show-label="true"
          />
          <ListboxSelector
            v-model="form.employmentType"
            label="Employment Type"
            placeholder="Select"
            :options="employmentTypeOptions"
            :show-label="true"
          />
        </div>

        <!-- Required Skills -->
        <div>
          <label
            class="block text-sm font-semibold text-gray-700 dark:text-gray-300 mb-2"
          >
            Required Skills
          </label>
          <textarea
            v-model="form.skills"
            rows="3"
            class="input w-full resize-none py-2 px-3"
            placeholder="e.g. React, Node.js, TypeScript, AWS, Docker"
          ></textarea>
          <p class="mt-2 text-xs text-gray-500 dark:text-gray-400">
            Separate skills with commas
          </p>
        </div>

        <!-- Generate Button -->
        <div class="flex justify-start pt-4">
          <button
            type="submit"
            :disabled="generating"
            class="btn-primary py-4 text-base font-medium flex items-center space-x-2 disabled:opacity-70 disabled:cursor-not-allowed"
          >
            <svg
              v-if="generating"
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
            <IconSparkles
              v-if="!generating"
              class="w-5 h-5"
              :stroke-width="1.5"
            />
            <span>{{
              generating ? 'Generating…' : 'Generate Job Description'
            }}</span>
          </button>
        </div>
      </form>
    </div>
  </div>
</template>

<script>
import { toast } from 'vue-sonner';
import { IconSparkles } from '@tabler/icons-vue';
import ListboxSelector from '../components/ListboxSelector.vue';

export default {
  name: 'CreateJobPosting',
  components: {
    IconSparkles,
    ListboxSelector,
  },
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
      levelOptions: ['Junior', 'Mid', 'Senior', 'Lead'],
      departmentOptions: [
        'Engineering',
        'Product',
        'Marketing',
        'Sales',
        'HR',
        'Finance',
      ],
      locationGroups: [
        {
          label: 'Mode',
          options: ['Remote', 'Hybrid'],
        },
        {
          label: 'Cities',
          options: [
            'Bangalore',
            'Mumbai',
            'Delhi',
            'Hyderabad',
            'Pune',
            'Gurgaon',
            'Noida',
            'Ahmedabad',
            'Chennai',
            'Kolkata',
            'Jaipur',
            'Indore',
          ],
        },
      ],
      employmentTypeOptions: [
        'Full-time',
        'Part-time',
        'Contract',
        'Internship',
      ],
    };
  },
  methods: {
    goBack() {
      this.$router.push('/jobs');
    },

    async onGenerate() {
      if (
        !this.form.title ||
        !this.form.level ||
        !this.form.department ||
        !this.form.location ||
        !this.form.employmentType
      ) {
        toast.error('Please fill in all required fields.');
        return;
      }

      this.generating = true;
      await new Promise((r) => setTimeout(r, 3000)); // Simulate AI generation
      const description = this.mockGenerate();
      this.generating = false;

      this.$router.push({
        path: '/jobs/description',
        query: { desc: btoa(unescape(encodeURIComponent(description))) },
      });
    },

    mockGenerate() {
      const skills =
        this.form.skills
          .split(',')
          .map((s) => s.trim())
          .filter(Boolean)
          .join(' • ') || '—';

      return `Job Title: ${this.form.title}
Level: ${this.form.level}
Department: ${this.form.department}
Location: ${this.form.location}
Employment Type: ${this.form.employmentType}

Required Skills: ${skills}

Job Description:
We are looking for a ${this.form.level} ${this.form.title} to join our ${
        this.form.department
      } team.
This is a ${this.form.employmentType} ${
        this.form.location === 'Remote' ? 'remote' : this.form.location
      } role.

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
