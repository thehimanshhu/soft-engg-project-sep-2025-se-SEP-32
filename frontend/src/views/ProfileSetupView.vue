<template>
    <div class="bg-background-light dark:bg-background-dark min-h-screen">
        <div class="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
            <!-- Header with Step Indicator -->
            <div class="mb-10">
                <!-- Step Progress Dots -->
                <div class="flex justify-center gap-2 mb-6">
                    <div v-for="step in 3" :key="step" class="h-2 rounded-full transition-all" :class="[
                        step <= currentStep
                            ? 'bg-primary w-8'
                            : 'bg-gray-300 dark:bg-gray-600 w-6',
                    ]"></div>
                </div>

                <!-- Step Breadcrumb -->
                <div class="text-center">
                    <p class="text-sm font-medium text-gray-600 dark:text-gray-400 mb-1">
                        Step {{ currentStep }} of 3
                    </p>
                    <h1 class="heading-2">
                        <template v-if="currentStep === 1">Upload Your Resume</template>
                        <template v-else-if="currentStep === 2">Review Your Profile Details</template>
                        <template v-else>Confirm Your Profile</template>
                    </h1>
                </div>
            </div>

            <!-- Step 1: Upload Resume -->
            <div v-if="currentStep === 1" class="animate-in fade-in">
                <div @dragover.prevent @dragenter.prevent="isDragging = true" @dragleave.prevent="isDragging = false"
                    @drop.prevent="onDrop" :class="[
                        'border-2 border-dashed rounded-xl p-16 text-center transition-all duration-200 flex flex-col items-center justify-center',
                        isDragging
                            ? 'border-primary bg-primary/5 dark:bg-primary/10'
                            : 'border-gray-300 dark:border-gray-600 hover:border-primary',
                    ]" style="min-height: 350px">
                    <input ref="fileInput" type="file" accept=".pdf" @change="onFileChange" class="hidden" />
                    <div v-if="!uploadedFile" class="space-y-4">
                        <IconUpload class="mx-auto h-12 w-12 text-gray-400" />
                        <div>
                            <p class="text-base font-medium text-gray-900 dark:text-white mb-2">
                                Drop your resume here,
                                <button @click="$refs.fileInput.click()"
                                    class="text-primary hover:text-blue-700 dark:hover:text-blue-400 transition-colors underline">
                                    or click to browse
                                </button>
                            </p>
                            <div class="flex items-center justify-center gap-2 text-sm text-muted">
                                <span>PDF files only • Maximum 10 MB</span>
                                <div class="group relative cursor-help">
                                    <IconInfoCircle class="w-4 h-4 text-gray-400 dark:text-gray-500" />
                                    <div
                                        class="absolute bottom-full left-1/2 -translate-x-1/2 mb-2 px-3 py-2 bg-gray-900 dark:bg-gray-800 text-white text-xs rounded whitespace-nowrap opacity-0 group-hover:opacity-100 transition-opacity pointer-events-none">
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
                        <button @click="resetFile" type="button"
                            class="px-4 py-2 text-sm font-medium text-red-600 dark:text-red-400 bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 rounded-lg hover:bg-red-100 dark:hover:bg-red-900/30 transition-colors">
                            Remove file
                        </button>
                    </div>
                </div>
                <div v-if="uploadedFile" class="mt-8 flex justify-center">
                    <button @click="generateProfile" :disabled="generating"
                        class="btn-primary disabled:opacity-50 disabled:cursor-not-allowed">
                        <span v-if="generating" class="flex items-center gap-2">
                            <IconLoader2 class="w-5 h-5 animate-spin" />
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
                            <label class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                                Full Name
                            </label>
                            <input v-model="formData.name" type="text" required class="input" />
                        </div>
                        <div>
                            <label class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                                Email
                            </label>
                            <input v-model="formData.email" type="email" required class="input" />
                        </div>
                        <div>
                            <label class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                                Phone
                            </label>
                            <input v-model="formData.phone" type="tel" required class="input" />
                        </div>
                        <div>
                            <label class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                                Institution
                            </label>
                            <input v-model="formData.institution" type="text" class="input" />
                        </div>
                        <div>
                            <label class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                                Years of Experience
                            </label>
                            <input v-model="formData.yearsOfExperience" type="text" class="input" />
                        </div>
                    </div>
                    <div>
                        <label class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                            Education
                        </label>
                        <textarea v-model="formData.education" rows="3" class="textarea resize-none py-3 px-4" style="field-sizing: content"></textarea>
                    </div>
                    <div>
                        <label class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                            Professional Experience
                        </label>
                        <textarea v-model="formData.professionalExperience" rows="3" class="textarea resize-none py-3 px-4" style="field-sizing: content"></textarea>
                    </div>
                    <div>
                        <label class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                            Projects
                        </label>
                        <textarea v-model="formData.projects" rows="3" class="textarea resize-none py-3 px-4" style="field-sizing: content"></textarea>
                    </div>
                    <div>
                        <label class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                            Achievements
                        </label>
                        <textarea v-model="formData.achievements" rows="3" class="textarea resize-none py-3 px-4" style="field-sizing: content"></textarea>
                    </div>
                    <div>
                        <label class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                            Professional Summary
                        </label>
                        <textarea v-model="formData.summary" rows="5" class="textarea resize-none py-3 px-4" style="field-sizing: content"></textarea>
                    </div>
                    
                    <!-- Skills Section - Full Width -->
                    <div>
                        <label class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-3">
                            Skills
                        </label>
                        <!-- Tags display with remove buttons -->
                        <div v-if="formData.skills.length > 0" class="flex flex-wrap gap-2 mb-3">
                            <div v-for="(skill, index) in formData.skills" :key="index"
                                class="inline-flex items-center gap-2 px-3 py-1.5 bg-blue-100 dark:bg-blue-900/50 text-blue-900 dark:text-blue-100 rounded-full text-sm font-medium transition-all duration-200 hover:bg-blue-200 dark:hover:bg-blue-800">
                                {{ skill }}
                                <button type="button" @click="removeSkill(index)"
                                    class="ml-1 rounded-full hover:bg-blue-300 dark:hover:bg-blue-700 transition-colors p-0.5">
                                    <IconX class="w-4 h-4" />
                                </button>
                            </div>
                        </div>
                        <!-- Input field for new skills -->
                        <div class="flex gap-2">
                            <input v-model="formData.skillInput" type="text"
                                placeholder="Type skill and press Enter or comma" @keydown="handleSkillKeydown"
                                class="input flex-1" />
                            <button type="button" @click="addSkill" :class="[
                                'px-4 py-2 rounded-full text-white text-sm font-medium transition-colors duration-200',
                                formData.skillInput 
                                    ? 'bg-primary hover:bg-blue-700 dark:hover:bg-blue-600' 
                                    : 'bg-gray-300 dark:bg-gray-600 text-gray-500 dark:text-gray-400 cursor-not-allowed'
                            ]">
                                Add
                            </button>
                        </div>
                    </div>


                </form>
            </div>

            <!-- Step 3: Confirm & Save -->
            <div v-if="currentStep === 3" class="animate-in fade-in">
                <div class="bg-white dark:bg-gray-800 rounded-xl p-10 space-y-8">
                    <div class="grid md:grid-cols-2 gap-8">
                         <div>
                             <p class="text-sm font-medium text-gray-600 dark:text-gray-400 mb-2">
                                 Full Name
                             </p>
                             <p class="text-base text-gray-900 dark:text-white">
                                 {{ formData.name }}
                             </p>
                         </div>
                         <div>
                             <p class="text-sm font-medium text-gray-600 dark:text-gray-400 mb-2">
                                 Email
                             </p>
                             <p class="text-base text-gray-900 dark:text-white">
                                 {{ formData.email }}
                             </p>
                         </div>
                         <div>
                             <p class="text-sm font-medium text-gray-600 dark:text-gray-400 mb-2">
                                 Phone
                             </p>
                             <p class="text-base text-gray-900 dark:text-white">
                                 {{ formData.phone }}
                             </p>
                         </div>
                         <div>
                             <p class="text-sm font-medium text-gray-600 dark:text-gray-400 mb-2">
                                 Institution
                             </p>
                             <p class="text-base text-gray-900 dark:text-white">
                                 {{ formData.institution || 'N/A' }}
                             </p>
                         </div>
                     </div>
                     <div v-if="formData.yearsOfExperience">
                        <p class="text-sm font-medium text-gray-600 dark:text-gray-400 mb-2">
                            Years of Experience
                        </p>
                        <p class="text-base text-gray-900 dark:text-white">
                            {{ formData.yearsOfExperience }}
                        </p>
                    </div>
                    <div v-if="formData.education">
                        <p class="text-sm font-medium text-gray-600 dark:text-gray-400 mb-2">
                            Education
                        </p>
                        <p class="text-base text-gray-900 dark:text-gray-100 leading-relaxed whitespace-pre-wrap">
                            {{ formData.education }}
                        </p>
                    </div>
                    <div v-if="formData.professionalExperience">
                        <p class="text-sm font-medium text-gray-600 dark:text-gray-400 mb-2">
                            Professional Experience
                        </p>
                        <p class="text-base text-gray-900 dark:text-gray-100 leading-relaxed whitespace-pre-wrap">
                            {{ formData.professionalExperience }}
                        </p>
                    </div>
                    <div v-if="formData.projects">
                        <p class="text-sm font-medium text-gray-600 dark:text-gray-400 mb-2">
                            Projects
                        </p>
                        <p class="text-base text-gray-900 dark:text-gray-100 leading-relaxed whitespace-pre-wrap">
                            {{ formData.projects }}
                        </p>
                    </div>
                    <div v-if="formData.achievements">
                        <p class="text-sm font-medium text-gray-600 dark:text-gray-400 mb-2">
                            Achievements
                        </p>
                        <p class="text-base text-gray-900 dark:text-gray-100 leading-relaxed whitespace-pre-wrap">
                            {{ formData.achievements }}
                        </p>
                    </div>
                    <div>
                        <p class="text-sm font-medium text-gray-600 dark:text-gray-400 mb-3">
                            Professional Summary
                        </p>
                        <p class="text-base text-gray-900 dark:text-gray-100 leading-relaxed">
                            {{ formData.summary || 'N/A' }}
                        </p>
                    </div>

                    <!-- Skills Section - Full Width at Bottom -->
                    <div v-if="formData.skills.length > 0">
                        <p class="text-sm font-medium text-gray-600 dark:text-gray-400 mb-3">
                            Skills
                        </p>
                        <div class="flex flex-wrap gap-2">
                            <span v-for="skill in formData.skills" :key="skill"
                                class="px-3 py-1.5 bg-blue-100 dark:bg-blue-900/50 text-blue-900 dark:text-blue-100 rounded-full text-sm font-medium">
                                {{ skill }}
                            </span>
                        </div>
                    </div>

                </div>
            </div>
        </div>
    </div>

    <!-- Sticky Bottom Navigation - Step 2 -->
    <div
      v-if="currentStep === 2"
      class="sticky bottom-0 w-full flex justify-center pointer-events-auto py-8 bg-gradient-to-t from-background-light via-background-light/80 to-transparent dark:from-background-dark dark:via-background-dark/80 dark:to-transparent"
    >
      <div class="flex gap-4 max-w-4xl">
        <button type="button" @click="goToStep(1)" class="px-6 py-2 bg-white/90 dark:bg-gray-800/90 backdrop-blur-sm text-gray-900 dark:text-white font-medium rounded-full border border-gray-200 dark:border-gray-700 hover:bg-white dark:hover:bg-gray-700 transition-colors flex items-center gap-2">
          <IconArrowLeft class="w-4 h-4" :stroke-width="2" />
          Back
        </button>
        <button type="button" @click="goToStep(3)" class="btn-primary flex items-center gap-2">
          Continue
          <IconArrowRight class="w-4 h-4" :stroke-width="2" />
        </button>
      </div>
    </div>

    <!-- Sticky Bottom Navigation - Step 3 -->
    <div
      v-if="currentStep === 3"
      class="sticky bottom-0 w-full flex justify-center pointer-events-auto py-8 bg-gradient-to-t from-background-light via-background-light/80 to-transparent dark:from-background-dark dark:via-background-dark/80 dark:to-transparent"
    >
      <div class="flex gap-4 max-w-4xl">
        <button type="button" @click="goToStep(2)" class="px-6 py-2 bg-white/90 dark:bg-gray-800/90 backdrop-blur-sm text-gray-900 dark:text-white font-medium rounded-full border border-gray-200 dark:border-gray-700 hover:bg-white dark:hover:bg-gray-700 transition-colors flex items-center gap-2">
          <IconArrowLeft class="w-4 h-4" :stroke-width="2" />
          Back
        </button>
        <button @click="submitProfile" :disabled="saving"
          class="btn-primary disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2">
          <span v-if="saving" class="flex items-center gap-2">
            <IconLoader2 class="w-5 h-5 animate-spin" />
            Saving...
          </span>
          <span v-else>Complete</span>
        </button>
      </div>
    </div>
</template>

<script>
import {
    IconUpload,
    IconCircleCheck,
    IconInfoCircle,
    IconWand,
    IconX,
    IconLoader2,
    IconArrowLeft,
    IconArrowRight,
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
        IconX,
        IconLoader2,
        IconArrowLeft,
        IconArrowRight,
    },
    mounted() {
        const authStore = useAuthStore();

        if (authStore.hasProfile) {
            this.$router.push('/profile');
        } else if (authStore.extractedDataCache.formData) {
            // Resume extraction was cached, populate form and show toast
            const { formData: formData_, structuredData } = authStore.extractedDataCache;
            this.extractedStructuredData = structuredData;
            this.formData = {
                name: formData_.full_name || '',
                email: formData_.email_address || '',
                phone: formData_.phone_number || '',
                institution: structuredData.personal_info?.institution || '',
                skills: Array.isArray(formData_.skills) ? formData_.skills : (formData_.skills?.split(',').map(s => s.trim()).filter(s => s) || []),
                yearsOfExperience: formData_.years_of_experience || '',
                education: formData_.education || '',
                professionalExperience: formData_.professional_experience || '',
                projects: formData_.projects || '',
                achievements: formData_.achievements || '',
                summary: formData_.professional_summary || '',
            };
            this.currentStep = 2;
            toast.success('Your profile details have been restored from your previous session.');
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
            // Form data (editable during steps 2-3, NOT stored in auth)
            formData: {
                name: '',
                email: '',
                phone: '',
                institution: '',
                skills: [], // array of skill tags
                skillInput: '', // temporary input for new skills
                yearsOfExperience: '',
                education: '',
                professionalExperience: '',
                projects: '',
                achievements: '',
                summary: '',
            },
            // Original extracted data (for reference/reset)
            extractedStructuredData: null,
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

<<<<<<< HEAD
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
=======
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
        addSkill() {
            const skill = this.formData.skillInput.trim();
            if (skill && !this.formData.skills.includes(skill)) {
                this.formData.skills.push(skill);
                this.formData.skillInput = '';
            }
        },
        removeSkill(index) {
            this.formData.skills.splice(index, 1);
        },
        handleSkillKeydown(e) {
            if (e.key === 'Enter' || e.key === ',') {
                e.preventDefault();
                this.addSkill();
            }
        },
        async generateProfile() {
            if (!this.uploadedFile) return;

            this.generating = true;

            const promise = (async () => {
                try {
                    const formDataObj = new FormData();
                    formDataObj.append('file', this.uploadedFile);

                    // Call /api/autofill-form
                    const response = await apiClient.post('/api/autofill-form', formDataObj, {
                        headers: {
                            'Content-Type': 'multipart/form-data',
                        },
                    });

                    const formData_ = response.data.form_data || {};
                    const structuredData = response.data.structured_data || {};

                    // Store extracted data for reference
                    this.extractedStructuredData = structuredData;

                    // Populate form fields from extracted data
                    this.formData = {
                        name: formData_.full_name || '',
                        email: formData_.email_address || '',
                        phone: formData_.phone_number || '',
                        institution: structuredData.personal_info?.institution || '',
                        skills: Array.isArray(formData_.skills) ? formData_.skills : (formData_.skills?.split(',').map(s => s.trim()).filter(s => s) || []),
                        skillInput: '',
                        yearsOfExperience: formData_.years_of_experience || '',
                        education: formData_.education || '',
                        professionalExperience: formData_.professional_experience || '',
                        projects: formData_.projects || '',
                        achievements: formData_.achievements || '',
                        summary: formData_.professional_summary || '',
                    };

                    // Store in auth store's temp cache (not in user)
                    const authStore = useAuthStore();
                    authStore.setExtractedData(formData_, structuredData);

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
            if (step === 2 && !this.formData.name) {
                toast.error('Please extract your profile first.');
                return;
            }
            this.currentStep = step;
        },
        async submitProfile() {
            this.saving = true;
            const authStore = useAuthStore();

            try {
                // Transform form data into structured_data for backend
                const structuredDataToSave = {
                    personal_info: {
                        name: this.formData.name,
                        email: this.formData.email,
                        phone: this.formData.phone,
                        institution: this.formData.institution,
                    },
                    education: this.formData.education
                        ? this.formData.education
                            .split('|')
                            .map(e => e.trim())
                            .filter(e => e)
                        : this.extractedStructuredData?.education || [],
                    skills: this.formData.skills,
                    professional_experience: this.formData.professionalExperience
                        ? this.formData.professionalExperience
                            .split('||')
                            .map(e => e.trim())
                            .filter(e => e)
                        : this.extractedStructuredData?.professional_experience || [],
                    projects: this.formData.projects
                        ? this.formData.projects
                            .split(';')
                            .map(p => p.trim())
                            .filter(p => p)
                        : this.extractedStructuredData?.projects || [],
                    professional_summary: this.formData.summary,
                    achievements: this.formData.achievements
                        ? this.formData.achievements
                            .split(';')
                            .map(a => a.trim())
                            .filter(a => a)
                        : this.extractedStructuredData?.achievements || [],
                };

                // POST to /api/profile/<user_id>
                await apiClient.post(
                    `/api/profile/${authStore.user.id}`,
                    {
                        structured_data: structuredDataToSave,
                    }
                );

                // Only if success, commit to auth store
                authStore.commitProfile(structuredDataToSave);

                // Upload resume file to Supabase
                if (this.uploadedFile) {
                    try {
                        const resumeFormData = new FormData();
                        resumeFormData.append('file', this.uploadedFile);

                        await apiClient.post('/api/resume', resumeFormData, {
                            headers: {
                                'Content-Type': 'multipart/form-data',
                            },
                        });

                        toast.success('Resume uploaded successfully!');
                    } catch (resumeError) {
                        toast.error('Profile saved but resume upload failed. You can upload it later from your profile.');
                    }
                }

                this.saving = false;
                const redirectPath = this.$route.query.redirect || '/explore';
                this.$router.push(redirectPath);
            } catch (error) {
                this.saving = false;
                toast.error(error.response?.data?.error || 'Failed to save profile');
            }
        },
>>>>>>> feature/services-final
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