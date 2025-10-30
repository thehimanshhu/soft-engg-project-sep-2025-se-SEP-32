<template>
  <div class="bg-background-light dark:bg-background-dark min-h-screen">
    <AppHeader />
    <div class="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      <h1 class="text-3xl font-bold text-gray-900 dark:text-white mb-6">Complete Your Profile</h1>
      <p class="text-gray-600 dark:text-gray-400 mb-8">Upload your resume to get started. Our AI will help extract and fill your profile details.</p>

      <!-- File Upload Section -->
      <div class="mb-8">
        <div
          @dragover.prevent
          @drop.prevent="onDrop"
          class="border-2 border-dashed border-gray-300 dark:border-gray-600 rounded-lg p-8 text-center hover:border-primary transition-colors"
        >
          <input
            ref="fileInput"
            type="file"
            accept=".pdf"
            @change="onFileChange"
            class="hidden"
          />
          <div v-if="!uploadedFile" class="space-y-4">
            <svg class="mx-auto h-12 w-12 text-gray-400" stroke="currentColor" fill="none" viewBox="0 0 48 48">
              <path d="M28 8H12a4 4 0 00-4 4v20m32-12v8m0 0v8a4 4 0 01-4 4H12a4 4 0 01-4-4v-4m32-4l-3.172-3.172a4 4 0 00-5.656 0L28 28M8 32l9.172-9.172a4 4 0 015.656 0L28 28m0 0l4 4m4-24h8m-4-4v8m-12 4h.02" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"></path>
            </svg>
            <div>
              <p class="text-lg font-medium text-gray-900 dark:text-white">Drop your resume here, or <button @click="$refs.fileInput.click()" class="text-primary hover:text-primary/80">browse</button></p>
              <p class="text-sm text-gray-500 dark:text-gray-400">PDF files only</p>
            </div>
          </div>
          <div v-else class="space-y-4">
            <svg class="mx-auto h-12 w-12 text-green-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"></path>
            </svg>
            <p class="text-lg font-medium text-gray-900 dark:text-white">{{ uploadedFile.name }}</p>
            <p class="text-sm text-gray-500 dark:text-gray-400">{{ (uploadedFile.size / 1024 / 1024).toFixed(2) }} MB</p>
          </div>
        </div>
        <div v-if="uploadedFile" class="mt-4 flex justify-center">
          <button
            @click="generateProfile"
            :disabled="generating"
            class="px-6 py-2 bg-primary text-white rounded-lg hover:bg-primary/90 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
          >
            {{ generating ? 'Extracting...' : 'Generate Profile from Resume' }}
          </button>
        </div>
      </div>

      <!-- Profile Form -->
      <div v-if="profileGenerated" class="bg-white dark:bg-gray-800 rounded-lg shadow-md p-6">
        <h2 class="text-xl font-semibold text-gray-900 dark:text-white mb-6">Your Profile Details</h2>
        <form @submit.prevent="submitProfile" class="space-y-6">
          <div class="grid md:grid-cols-2 gap-6">
            <div>
              <label class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">Full Name</label>
              <input
                v-model="profile.name"
                type="text"
                required
                class="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-white"
              />
            </div>
            <div>
              <label class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">Email</label>
              <input
                v-model="profile.email"
                type="email"
                required
                class="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-white"
              />
            </div>
            <div>
              <label class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">Phone</label>
              <input
                v-model="profile.phone"
                type="tel"
                required
                class="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-white"
              />
            </div>
            <div>
              <label class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">Years of Experience</label>
              <input
                v-model.number="profile.experience"
                type="number"
                min="0"
                required
                class="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-white"
              />
            </div>
          </div>
          <div>
            <label class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">Skills (comma-separated)</label>
            <input
              v-model="profile.skills"
              type="text"
              required
              class="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-white"
            />
          </div>
          <div>
            <label class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">Professional Summary</label>
            <textarea
              v-model="profile.summary"
              rows="4"
              required
              class="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-white"
            ></textarea>
          </div>
          <div class="flex justify-end">
            <button
              type="submit"
              class="px-6 py-2 bg-primary text-white rounded-lg hover:bg-primary/90 transition-colors"
            >
              Save Profile & Continue
            </button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>

<script>
import AppHeader from '../components/AppHeader.vue';
import { useAuthStore } from '../stores/authStore';

export default {
  name: 'ProfileSetupView',
  components: {
    AppHeader,
  },
  mounted() {
    const authStore = useAuthStore();
    if (authStore.hasProfile) {
      this.$router.push('/profile');
    }
  },
  data() {
    return {
      uploadedFile: null,
      generating: false,
      profileGenerated: false,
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
      } else {
        alert('Please upload a PDF file.');
      }
    },
    generateProfile() {
      if (!this.uploadedFile) return;

      this.generating = true;
      // Simulate AI processing
      setTimeout(() => {
        this.profile = {
          name: 'Arjun Sharma',
          email: 'arjun.sharma@example.com',
          phone: '+91 98765 43210',
          experience: 3,
          skills: 'JavaScript, Vue.js, Node.js, Python, SQL',
          summary: 'Experienced full-stack developer with 3 years in web technologies. Passionate about creating efficient and user-friendly applications.',
        };
        this.profileGenerated = true;
        this.generating = false;
      }, 2000);
    },
    submitProfile() {
      const authStore = useAuthStore();
      authStore.setProfile(this.profile);
      // Simulate saving profile
      alert('Profile saved successfully!');
      this.$router.push('/jobs');
    },
  },
};
</script>
