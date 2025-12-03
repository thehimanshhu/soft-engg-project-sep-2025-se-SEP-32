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
          @dragenter.prevent="isDragging = true"
          @dragleave.prevent="isDragging = false"
          @drop.prevent="onDrop"
          :class="[
            'border-2 border-dashed rounded-xl p-16 text-center transition-all duration-200 flex flex-col items-center justify-center',
            isDragging
              ? 'border-primary bg-primary/5 dark:bg-primary/10'
              : 'border-gray-300 dark:border-gray-600 hover:border-primary',
          ]"
          style="min-height: 350px"
        >
          <input
            ref="fileInput"
            type="file"
            accept=".pdf"
            @change="onFileChange"
            class="hidden"
          />
          <div v-if="!uploadedFile" class="space-y-4">
            <IconUpload class="mx-auto h-12 w-12 text-gray-400" />
            <div>
              <p
                class="text-base font-medium text-gray-900 dark:text-white mb-2"
              >
                Drop your resume here,
                <button
                  @click="$refs.fileInput.click()"
                  class="text-primary hover:text-blue-700 dark:hover:text-blue-400 transition-colors underline"
                >
                  or click to browse
                </button>
              </p>
              <div
                class="flex items-center justify-center gap-2 text-sm text-muted"
              >
                <span>PDF files only • Maximum 10 MB</span>
                <div class="group relative cursor-help">
                  <IconInfoCircle
                    class="w-4 h-4 text-gray-400 dark:text-gray-500"
                  />
                  <div
                    class="absolute bottom-full left-1/2 -translate-x-1/2 mb-2 px-3 py-2 bg-gray-900 dark:bg-gray-800 text-white text-xs rounded whitespace-nowrap opacity-0 group-hover:opacity-100 transition-opacity pointer-events-none"
                  >
                    Only PDF format is supported. File size must not exceed 10
                    MB.
                  </div>
                </div>
              </div>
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
              class="px-4 py-2 text-sm font-medium text-red-600 dark:text-red-400 bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 rounded-lg hover:bg-red-100 dark:hover:bg-red-900/30 transition-colors"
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
            <span v-else class="flex items-center gap-2">
              <IconWand class="w-5 h-5" :stroke-width="1.5" />
              Extract
            </span>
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
              <span v-else>Complete</span>
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import {
  IconUpload,
  IconCircleCheck,
  IconInfoCircle,
  IconWand,
} from '@tabler/icons-vue';
import { toast } from 'vue-sonner';
import { useAuthStore } from '../stores/authStore';
import apiClient from '../services/api';
import { indexedDbService } from '../services/indexedDbService';

export default {
  name: 'ProfileSetupView',
  components: {
    IconUpload,
    IconCircleCheck,
    IconInfoCircle,
    IconWand,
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
      isDragging: false,
      fileHash: null,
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
      this.isDragging = false;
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
    async setFile(file) {
      const MAX_FILE_SIZE = 10 * 1024 * 1024; // 10 MB

      if (file.type !== 'application/pdf') {
        toast.error('Please upload a PDF file.');
        return;
      }

      if (file.size > MAX_FILE_SIZE) {
        toast.error('File size must not exceed 10 MB.');
        return;
      }

      this.uploadedFile = file;
      this.fileHash = await this.hashFile(file);
      toast.success('Resume uploaded successfully!');
    },
    async hashFile(file) {
      const buffer = await file.arrayBuffer();
      const hashBuffer = await crypto.subtle.digest('SHA-256', buffer);
      const hashArray = Array.from(new Uint8Array(hashBuffer));
      return hashArray.map(b => b.toString(16).padStart(2, '0')).join('');
    },
    resetFile() {
      this.uploadedFile = null;
      this.$refs.fileInput.value = '';
    },
    async generateProfile() {
      if (!this.uploadedFile) return;

      this.generating = true;

      const promise = (async () => {
        try {
          const authStore = useAuthStore();
          
          // Check cache first
          const cachedProfile = authStore.getCachedProfile(this.fileHash);
          if (cachedProfile) {
            console.log('Using cached profile');
            await new Promise(resolve => setTimeout(resolve, 800));
            this.profile = cachedProfile;
            this.generating = false;
            this.goToStep(2);
            return 'Using cached profile...';
          }

          const formData = new FormData();
          formData.append('file', this.uploadedFile);

          const response = await apiClient.post('/api/autofill-form', formData, {
            headers: {
              'Content-Type': 'multipart/form-data'
            }
          });

          const formData_ = response.data.form_data;

          this.profile = {
            name: formData_.full_name || '',
            email: formData_.email_address || '',
            phone: formData_.phone_number || '',
            experience: parseFloat(formData_.years_of_experience) || 0,
            skills: formData_.skills || '',
            summary: formData_.professional_experience || '',
          };

          // Cache the profile
          authStore.cacheProfile(this.fileHash, this.profile);

          this.generating = false;
          this.goToStep(2);
          return 'Profile extracted successfully!';
        } catch (error) {
          this.generating = false;
          throw error;
        }
      })();

      toast.promise(promise, {
        loading: 'Extracting profile from resume...',
        success: 'Profile extracted successfully!',
        error: (err) => err.message || 'Failed to extract profile from resume',
      });
    },
    goToStep(step) {
      if (step === 2 && !this.profile.name) {
        toast.error('Please extract your profile first.');
        return;
      }
      this.currentStep = step;
    },
    async submitProfile() {
     this.saving = true;
     let resumeUploadSuccess = false;

     try {
       const authStore = useAuthStore();
       const user = authStore.user;

       if (!user || !user.id) {
         throw new Error('User not authenticated');
       }

       // Upload resume file to backend if available
       if (this.uploadedFile) {
         try {
            // Save to IndexedDB for future use
            await indexedDbService.saveResume(this.uploadedFile);

           const formData = new FormData();
           formData.append('file', this.uploadedFile);

           // Fetch an existing job to use as job_id
           const jobsResponse = await apiClient.get('/api/job-descriptions');
           const jobs = jobsResponse.data.job_descriptions || [];

           if (jobs.length === 0) {
             console.warn('No jobs available for resume upload');
           } else {
             const job_id = jobs[0].id;

             // Create application first (with applicant_id = current user and a valid job_id)
             const appResponse = await apiClient.post('/api/applications', {
               job_id: job_id,
               applicant_id: user.id,
             });

             const application_id = appResponse.data.application_id;

             // Upload resume to backend - this saves to Supabase bucket and database
             await apiClient.post(
               `/api/applications/${application_id}/resume`,
               formData,
               {
                 headers: { 'Content-Type': 'multipart/form-data' },
               }
             );

             resumeUploadSuccess = true;
           }
         } catch (resumeError) {
           console.error('Resume upload error:', resumeError);
           toast.warning(
             'Profile saved but resume upload failed. Try uploading resume from applications page.'
           );
         }
       }

       // Save profile to auth store
       authStore.setProfile(this.profile);
       this.saving = false;

       if (resumeUploadSuccess) {
         toast.success('Profile and resume saved successfully!');
       } else {
         toast.success('Profile saved successfully!');
       }

       const redirectPath = this.$route.query.redirect || '/explore';
       this.$router.push(redirectPath);
     } catch (error) {
       this.saving = false;
       toast.error(
         error.message || 'Failed to save profile'
       );
     }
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
