<template>
  <div class="bg-background-light dark:bg-background-dark min-h-screen">
    <div class="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
      <!-- Header with Step Indicator -->
      <div class="mb-10">
        <!-- Step Progress Dots -->
        <div class="flex justify-center gap-2 mb-6">
          <div
            v-for="step in 3"
            :key="step"
            class="h-2 rounded-full transition-all"
            :class="[
              step <= currentStep
                ? 'bg-primary w-8'
                : 'bg-gray-300 dark:bg-gray-600 w-6',
            ]"
          ></div>
        </div>

        <!-- Step Breadcrumb -->
        <div
          class="text-center pb-6 border-b border-gray-100 dark:border-gray-700"
        >
          <p class="text-sm font-medium text-gray-600 dark:text-gray-400 mb-1">
            Step {{ currentStep }} of 3
          </p>
          <h1 class="heading-2">
            <template v-if="currentStep === 1">Upload Your Resume</template>
            <template v-else-if="currentStep === 2"
              >Review Your Profile Details</template
            >
            <template v-else>Confirm Your Profile</template>
          </h1>
        </div>
      </div>

      <!-- Step 1: Upload Resume -->
      <div v-if="currentStep === 1" class="animate-in fade-in">
        <div
          @dragover.prevent
          @drop.prevent="onDrop"
          class="border-2 border-dashed border-gray-300 dark:border-gray-600 rounded-xl p-12 text-center hover:border-primary transition-colors"
        >
          <input
            ref="fileInput"
            type="file"
            accept=".pdf"
            @change="onFileChange"
            class="hidden"
          />
          <div v-if="!uploadedFile" class="space-y-4">
            <DocumentAddIcon class="mx-auto h-12 w-12 text-gray-400" />
            <div>
              <p
                class="text-base font-medium text-gray-900 dark:text-white mb-2"
              >
                Drop your resume here, or
                <button
                  @click="$refs.fileInput.click()"
                  class="text-primary hover:text-blue-700 dark:hover:text-blue-400 transition-colors"
                >
                  browse
                </button>
              </p>
              <p class="text-sm text-muted">PDF files only</p>
            </div>
          </div>
          <div v-else class="space-y-4">
            <IconCircleCheck class="mx-auto h-12 w-12 text-green-500" />
            <div>
              <p class="text-base font-medium text-gray-900 dark:text-white">
                {{ uploadedFile.name }}
              </p>
              <p class="text-sm text-muted mt-1">
                {{ (uploadedFile.size / 1024 / 1024).toFixed(2) }} MB
              </p>
            </div>
            <button
              @click="resetFile"
              type="button"
              class="text-sm text-red-500 hover:text-red-600 transition-colors"
            >
              Remove file
            </button>
          </div>
        </div>
        <div v-if="uploadedFile" class="mt-8 flex justify-center">
          <button
            @click="generateProfile"
            :disabled="generating"
            class="btn-primary disabled:opacity-50 disabled:cursor-not-allowed"
          >
            <span v-if="generating" class="flex items-center gap-2">
              <svg
                class="animate-spin h-5 w-5"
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
              Extracting...
            </span>
            <span v-else>Generate Profile from Resume</span>
          </button>
        </div>
      </div>

      <!-- Step 2: Review Profile Details -->
      <div v-if="currentStep === 2" class="animate-in fade-in">
        <form @submit.prevent="goToStep(3)" class="space-y-6">
          <div class="grid md:grid-cols-2 gap-6">
            <div>
              <label
                class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2"
              >
                Full Name
              </label>
              <input
                v-model="profile.name"
                type="text"
                required
                class="input"
              />
            </div>
            <div>
              <label
                class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2"
              >
                Email
              </label>
              <input
                v-model="profile.email"
                type="email"
                required
                class="input"
              />
            </div>
            <div>
              <label
                class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2"
              >
                Phone
              </label>
              <input
                v-model="profile.phone"
                type="tel"
                required
                class="input"
              />
            </div>
            <div>
              <label
                class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2"
              >
                Years of Experience
              </label>
              <input
                v-model.number="profile.experience"
                type="number"
                min="0"
                required
                class="input"
              />
            </div>
          </div>
          <div>
            <label
              class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2"
            >
              Skills (comma-separated)
            </label>
            <input
              v-model="profile.skills"
              type="text"
              required
              class="input"
            />
          </div>
          <div>
            <label
              class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2"
            >
              Professional Summary
            </label>
            <textarea
              v-model="profile.summary"
              rows="5"
              required
              class="textarea"
            ></textarea>
          </div>

          <!-- Step 2 Navigation -->
          <div class="flex justify-between gap-4 pt-8">
            <button type="button" @click="goToStep(1)" class="btn-secondary">
              Back
            </button>
            <button type="submit" class="btn-primary">Continue</button>
          </div>
        </form>
      </div>

      <!-- Step 3: Confirm & Save -->
      <div v-if="currentStep === 3" class="animate-in fade-in">
        <div class="bg-white dark:bg-gray-800 rounded-xl p-10 space-y-8">
          <div class="grid md:grid-cols-2 gap-8">
            <div>
              <p
                class="text-sm font-medium text-gray-600 dark:text-gray-400 mb-2"
              >
                Full Name
              </p>
              <p class="text-base text-gray-900 dark:text-white">
                {{ profile.name }}
              </p>
            </div>
            <div>
              <p
                class="text-sm font-medium text-gray-600 dark:text-gray-400 mb-2"
              >
                Email
              </p>
              <p class="text-base text-gray-900 dark:text-white">
                {{ profile.email }}
              </p>
            </div>
            <div>
              <p
                class="text-sm font-medium text-gray-600 dark:text-gray-400 mb-2"
              >
                Phone
              </p>
              <p class="text-base text-gray-900 dark:text-white">
                {{ profile.phone }}
              </p>
            </div>
            <div>
              <p
                class="text-sm font-medium text-gray-600 dark:text-gray-400 mb-2"
              >
                Experience
              </p>
              <p class="text-base text-gray-900 dark:text-white">
                {{ profile.experience }} years
              </p>
            </div>
          </div>
          <div>
            <p
              class="text-sm font-medium text-gray-600 dark:text-gray-400 mb-3"
            >
              Skills
            </p>
            <div class="flex flex-wrap gap-2">
              <span
                v-for="skill in profile.skills.split(',')"
                :key="skill"
                class="px-3 py-1.5 bg-primary/10 text-primary rounded-full text-sm font-medium"
              >
                {{ skill.trim() }}
              </span>
            </div>
          </div>
          <div>
            <p
              class="text-sm font-medium text-gray-600 dark:text-gray-400 mb-3"
            >
              Professional Summary
            </p>
            <p
              class="text-base text-gray-900 dark:text-gray-100 leading-relaxed"
            >
              {{ profile.summary }}
            </p>
          </div>

          <!-- Step 3 Navigation -->
          <div
            class="flex justify-between gap-4 pt-6 border-t border-gray-200 dark:border-gray-700"
          >
            <button type="button" @click="goToStep(2)" class="btn-secondary">
              Back
            </button>
            <button
              @click="submitProfile"
              :disabled="saving"
              class="btn-primary disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2"
            >
              <span v-if="saving" class="flex items-center gap-2">
                <svg
                  class="animate-spin h-5 w-5"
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
                Saving...
              </span>
              <span v-else>Save & Complete</span>
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import {
  IconFilePlus as DocumentAddIcon,
  IconCircleCheck,
} from '@tabler/icons-vue';
import { toast } from 'vue-sonner';
import { useAuthStore } from '../stores/authStore';

export default {
  name: 'ProfileSetupView',
  components: {
    DocumentAddIcon,
    IconCircleCheck,
  },
  mounted() {
    const authStore = useAuthStore();
    if (authStore.hasProfile) {
      this.$router.push('/profile');
    }
  },
  data() {
    return {
      currentStep: 1,
      uploadedFile: null,
      generating: false,
      saving: false,
      profile: {
        name: '',
        email: '',
        phone: '',
        experience: 0,
        skills: '',
        summary: '',
      },
    };
  },
  methods: {
    onDrop(e) {
      const files = e.dataTransfer.files;
      if (files.length > 0) {
        this.setFile(files[0]);
      }
    },
    onFileChange(e) {
      const file = e.target.files[0];
      if (file) {
        this.setFile(file);
      }
    },
    setFile(file) {
      if (file.type === 'application/pdf') {
        this.uploadedFile = file;
        toast.success('Resume uploaded successfully!');
      } else {
        toast.error('Please upload a PDF file.');
      }
    },
    resetFile() {
      this.uploadedFile = null;
      this.$refs.fileInput.value = '';
    },
    generateProfile() {
      if (!this.uploadedFile) return;

      this.generating = true;
      toast('Extracting profile from resume...');
      // Simulate AI processing
      setTimeout(() => {
        this.profile = {
          name: 'Arjun Sharma',
          email: 'arjun.sharma@example.com',
          phone: '+91 98765 43210',
          experience: 3,
          skills: 'JavaScript, Vue.js, Node.js, Python, SQL',
          summary:
            'Experienced full-stack developer with 3 years in web technologies. Passionate about creating efficient and user-friendly applications.',
        };
        this.generating = false;
        toast.success('Profile extracted successfully!');
        this.goToStep(2);
      }, 2000);
    },
    goToStep(step) {
      if (step === 2 && !this.profile.name) {
        toast.error('Please extract your profile first.');
        return;
      }
      this.currentStep = step;
    },
    submitProfile() {
      this.saving = true;
      const authStore = useAuthStore();

      setTimeout(() => {
        authStore.setProfile(this.profile);
        this.saving = false;
        toast.success('Profile saved successfully!');
        const redirectPath = this.$route.query.redirect || '/explore';
        this.$router.push(redirectPath);
      }, 1500);
    },
  },
};
</script>

<style scoped>
@keyframes fadeIn {
  from {
    opacity: 0;
    transform: translateY(10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.animate-in {
  animation: fadeIn 0.3s ease-in;
}
</style>
