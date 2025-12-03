<template>
    <div class="bg-background-light dark:bg-background-dark min-h-screen">
        <div class="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
            <h1 class="heading-1 mb-8">Profile</h1>

            <!-- Profile Card -->
            <div
                class="bg-white dark:bg-gray-900 rounded-2xl border border-gray-200 dark:border-gray-800 overflow-hidden">
                <!-- Header Section -->
                <div class="border-b dark:border-gray-800 p-8">
                    <div class="grid grid-cols-2 md:grid-cols-4 gap-6">
                        <div class="space-y-2">
                            <p class="text-xs font-semibold text-gray-500 dark:text-gray-400 uppercase tracking-wide">
                                Full Name
                            </p>
                            <p class="text-lg font-semibold text-gray-900 dark:text-white">
                                {{
                                    authStore.profile.personal_info?.name || authStore.user.name
                                }}
                            </p>
                        </div>
                        <div class="space-y-2">
                            <p class="text-xs font-semibold text-gray-500 dark:text-gray-400 uppercase tracking-wide">
                                Email
                            </p>
                            <p class="text-lg font-semibold text-gray-900 dark:text-white break-all">
                                {{
                                    authStore.profile.personal_info?.email || authStore.user.email
                                }}
                            </p>
                        </div>
                        <div class="space-y-2">
                            <p class="text-xs font-semibold text-gray-500 dark:text-gray-400 uppercase tracking-wide">
                                Phone
                            </p>
                            <p class="text-lg font-semibold text-gray-900 dark:text-white">
                                {{ authStore.profile.personal_info?.phone || 'N/A' }}
                            </p>
                        </div>
                        <div v-if="!authStore.isHR" class="space-y-2">
                            <p class="text-xs font-semibold text-gray-500 dark:text-gray-400 uppercase tracking-wide">
                                Institution
                            </p>
                            <p class="text-lg font-semibold text-gray-900 dark:text-white">
                                {{ authStore.profile.personal_info?.institution || 'N/A' }}
                            </p>
                        </div>
                    </div>
                </div>

                <!-- Resume Section -->
                <div v-if="!authStore.isHR" class="border-b dark:border-gray-800 p-8">
                    <div class="flex items-center justify-between">
                        <h3 class="text-sm font-bold text-gray-900 dark:text-white uppercase tracking-wide">Resume</h3>
                        <div class="flex gap-2">
                            <button v-if="authStore.profile.resume_storage_path" @click="viewResume"
                                :disabled="loadingResume"
                                class="inline-flex items-center gap-2 px-5 py-2 rounded-full border border-gray-300 dark:border-gray-600 text-gray-700 dark:text-gray-300 font-medium bg-gray-50 dark:bg-gray-800/40 hover:bg-gray-100 dark:hover:bg-gray-800/60 disabled:opacity-50 disabled:cursor-not-allowed transition-all duration-150">
                                <IconEye v-if="!loadingResume" class="w-4 h-4" :stroke-width="2" />
                                <IconLoader2 v-else class="w-4 h-4 animate-spin" :stroke-width="2" />
                                {{ loadingResume ? 'Opening...' : 'View' }}
                            </button>
                            <button @click="openResumeModal" :class="authStore.profile.resume_storage_path
                                    ? 'inline-flex items-center gap-2 px-5 py-2 rounded-full border border-gray-300 dark:border-gray-600 text-gray-700 dark:text-gray-300 font-medium bg-gray-50 dark:bg-gray-800/40 hover:bg-gray-100 dark:hover:bg-gray-800/60 transition-all duration-150'
                                    : 'inline-flex items-center gap-2 px-5 py-2 rounded-full bg-gradient-to-b from-blue-500 to-blue-600 text-white font-medium shadow-lg hover:from-blue-600 hover:to-blue-700 dark:from-blue-600 dark:to-blue-700 dark:hover:from-blue-500 dark:hover:to-blue-600 transition-all duration-150'
                                ">
                                <IconPencil v-if="authStore.profile.resume_storage_path" class="w-4 h-4" :stroke-width="2" />
                                <IconUpload v-else class="w-4 h-4" :stroke-width="2" />
                                {{
                                    authStore.profile.resume_storage_path
                                        ? 'Update'
                                        : 'Upload'
                                }}
                            </button>
                        </div>
                    </div>
                </div>

                <!-- Professional Summary -->
                <div v-if="!authStore.isHR && authStore.profile.professional_summary" class="border-b dark:border-gray-800 p-8">
                    <h3 class="text-lg font-semibold text-gray-900 dark:text-white mb-4">
                        Professional Summary
                    </h3>
                    <p class="text-gray-600 dark:text-gray-400 leading-relaxed">
                        {{ authStore.profile.professional_summary }}
                    </p>
                </div>

                <!-- Professional Experience -->
                <div v-if="!authStore.isHR && authStore.profile.professional_experience"
                    class="border-b dark:border-gray-800 p-8">
                    <h3 class="text-lg font-semibold text-gray-900 dark:text-white mb-4">
                        Professional Experience
                    </h3>
                    <ul v-if="Array.isArray(authStore.profile.professional_experience) ? authStore.profile.professional_experience.length > 0 : authStore.profile.professional_experience.toString().trim()" class="space-y-3 list-disc list-inside">
                        <li v-for="(experience, index) in Array.isArray(authStore.profile.professional_experience)
                            ? authStore.profile.professional_experience
                            : authStore.profile.professional_experience.split('||').map(e => e.trim()).filter(e => e)" :key="index"
                            class="text-gray-600 dark:text-gray-400">
                            {{ experience }}
                        </li>
                    </ul>
                </div>

                <!-- Education -->
                <div v-if="!authStore.isHR && authStore.profile.education"
                    class="border-b dark:border-gray-800 p-8">
                    <h3 class="text-lg font-semibold text-gray-900 dark:text-white mb-4">
                        Education
                    </h3>
                    <ul v-if="Array.isArray(authStore.profile.education) ? authStore.profile.education.length > 0 : authStore.profile.education.toString().trim()" class="space-y-2 list-disc list-inside">
                        <li v-for="(edu, index) in Array.isArray(authStore.profile.education)
                            ? authStore.profile.education
                            : authStore.profile.education.split('|').map(e => e.trim()).filter(e => e)" :key="index"
                            class="text-gray-600 dark:text-gray-400">
                            {{ edu }}
                        </li>
                    </ul>
                </div>

                <!-- Projects -->
                <div v-if="!authStore.isHR && authStore.profile.projects"
                    class="border-b dark:border-gray-800 p-8">
                    <h3 class="text-lg font-semibold text-gray-900 dark:text-white mb-4">
                        Projects
                    </h3>
                    <ul v-if="Array.isArray(authStore.profile.projects) ? authStore.profile.projects.length > 0 : authStore.profile.projects.toString().trim()" class="space-y-2 list-disc list-inside">
                        <li v-for="(project, index) in Array.isArray(authStore.profile.projects)
                            ? authStore.profile.projects.map(p => typeof p === 'object' ? `${p.name}: ${p.summary}` : p)
                            : authStore.profile.projects.split(';').map(p => p.trim()).filter(p => p)" :key="index"
                            class="text-gray-600 dark:text-gray-400">
                            {{ project }}
                        </li>
                    </ul>
                </div>

                <!-- Achievements -->
                <div v-if="
                    !authStore.isHR &&
                    authStore.profile.achievements &&
                    (Array.isArray(authStore.profile.achievements) ? authStore.profile.achievements.length > 0 : authStore.profile.achievements.toString().trim())
                " class="border-b dark:border-gray-800 p-8">
                    <h3 class="text-lg font-semibold text-gray-900 dark:text-white mb-4">
                        Achievements
                    </h3>
                    <ul class="space-y-2">
                        <li v-for="(achievement, index) in Array.isArray(authStore.profile.achievements) 
                            ? authStore.profile.achievements 
                            : authStore.profile.achievements.split(';').map(a => a.trim()).filter(a => a)" :key="index"
                            class="flex gap-3 text-gray-600 dark:text-gray-400">
                            <span class="text-blue-500 dark:text-blue-400 font-bold flex-shrink-0 mt-1">•</span>
                            <span>{{ achievement }}</span>
                        </li>
                    </ul>
                </div>

                <!-- Skills Section - Full Width at Bottom -->
                <div v-if="
                    !authStore.isHR &&
                    authStore.profile.skills &&
                    authStore.profile.skills.length > 0
                " class="p-8">
                    <h3 class="text-lg font-semibold text-gray-900 dark:text-white mb-4">
                        Skills
                    </h3>
                    <div class="flex flex-wrap gap-2">
                        <span v-for="skill in authStore.profile.skills" :key="skill"
                            class="px-3 py-1.5 bg-blue-100 dark:bg-blue-900/50 text-blue-900 dark:text-blue-100 rounded-full text-sm font-medium">
                            {{ skill }}
                        </span>
                    </div>
                </div>
            </div>

            <!-- Resume Modal -->
            <TransitionRoot appear :show="showResumeModal" as="template">
                <DialogRoot :open="showResumeModal" @update:open="showResumeModal = $event">
                    <DialogPortal>
                        <TransitionChild as="template" enter="ease-out duration-300" enter-from="opacity-0"
                            enter-to="opacity-100" leave="ease-in duration-200" leave-from="opacity-100"
                            leave-to="opacity-0">
                            <DialogOverlay class="fixed inset-0 z-40 bg-black/50 backdrop-blur-sm" />
                        </TransitionChild>

                        <div class="fixed inset-0 overflow-y-auto z-50">
                            <div class="flex min-h-full items-center justify-center p-4 sm:p-6">
                                <TransitionChild as="template" enter="ease-out duration-300"
                                    enter-from="opacity-0 scale-95" enter-to="opacity-100 scale-100"
                                    leave="ease-in duration-200" leave-from="opacity-100 scale-100"
                                    leave-to="opacity-0 scale-95">
                                    <DialogContent
                                        class="relative w-full max-w-2xl rounded-2xl bg-white dark:bg-gray-900 shadow-2xl overflow-hidden">
                                        <!-- Header with close button -->
                                        <div
                                            class="sticky top-0 bg-white dark:bg-gray-900 border-b dark:border-gray-800 px-8 py-6 flex items-start justify-between z-10">
                                            <div class="flex-1 pr-8">
                                                <DialogTitle class="text-2xl font-bold text-gray-900 dark:text-white">
                                                    {{
                                                        authStore.profile.resume_storage_path
                                                            ? 'Update Resume'
                                                            : 'Upload Resume'
                                                    }}
                                                </DialogTitle>
                                                <p class="text-sm text-gray-600 dark:text-gray-400 mt-2">
                                                    {{
                                                        authStore.profile.resume_storage_path
                                                            ? 'Update your resume'
                                                            : 'Upload a PDF resume to complete your profile'
                                                    }}
                                                </p>
                                            </div>
                                            <button @click="showResumeModal = false"
                                                class="flex-shrink-0 p-2 rounded-full hover:bg-gray-100 dark:hover:bg-gray-800 text-gray-500 dark:text-gray-400 hover:text-gray-700 dark:hover:text-gray-200 transition-all duration-200"
                                                aria-label="Close modal">
                                                <IconX class="w-6 h-6" :stroke-width="2" />
                                            </button>
                                        </div>

                                        <!-- Modal Content -->
                                        <div class="p-8">
                                            <!-- Drag and Drop Zone -->
                                            <div @dragover.prevent @dragenter.prevent="isDragging = true"
                                                @dragleave.prevent="isDragging = false" @drop.prevent="onDropResume"
                                                :class="[
                                                    'relative border-2 border-dashed rounded-2xl p-12 text-center transition-all duration-300 cursor-pointer',
                                                    isDragging
                                                        ? 'border-blue-500 bg-blue-50 dark:bg-blue-950/40 scale-105'
                                                        : 'border-gray-300 dark:border-gray-700 bg-gray-50 dark:bg-gray-800/50 hover:border-blue-400 hover:bg-blue-50/50 dark:hover:bg-blue-950/20',
                                                ]">
                                                <input ref="resumeFileInput" type="file" accept=".pdf"
                                                    @change="onResumeFileChange" class="hidden" />

                                                <div v-if="!resumeFile" class="space-y-4">
                                                    <div class="flex justify-center">
                                                        <div class="p-4 bg-blue-100 dark:bg-blue-900/30 rounded-full">
                                                            <IconUpload
                                                                class="w-12 h-12 text-blue-600 dark:text-blue-400"
                                                                :stroke-width="1.5" />
                                                        </div>
                                                    </div>
                                                    <div>
                                                        <p class="text-base text-gray-700 dark:text-gray-300">
                                                            <button @click="$refs.resumeFileInput.click()" type="button"
                                                                class="text-blue-600 dark:text-blue-400 font-semibold hover:text-blue-700 dark:hover:text-blue-300 transition-colors underline">
                                                                Click to upload
                                                            </button>
                                                            <span class="text-gray-600 dark:text-gray-400">
                                                                or drag and drop</span>
                                                        </p>
                                                    </div>
                                                    <p class="text-sm text-gray-500 dark:text-gray-400">
                                                        PDF files only • Maximum 10 MB
                                                    </p>
                                                </div>

                                                <div v-else class="space-y-4">
                                                    <div class="flex justify-center">
                                                        <div class="p-4 bg-green-100 dark:bg-green-900/30 rounded-full">
                                                            <IconCircleCheck
                                                                class="w-12 h-12 text-green-600 dark:text-green-400"
                                                                :stroke-width="1.5" />
                                                        </div>
                                                    </div>
                                                    <div>
                                                        <p class="text-lg font-semibold text-gray-900 dark:text-white">
                                                            {{ resumeFile.name }}
                                                        </p>
                                                        <p class="text-sm text-gray-500 dark:text-gray-400 mt-1">
                                                            Size:
                                                            {{
                                                                (resumeFile.size / 1024 / 1024).toFixed(2)
                                                            }}
                                                            MB
                                                        </p>
                                                    </div>
                                                    <button @click="resetResume" type="button"
                                                        class="inline-block text-sm font-medium text-blue-600 dark:text-blue-400 hover:text-blue-700 dark:hover:text-blue-300 hover:bg-blue-50 dark:hover:bg-blue-950/30 px-4 py-2 rounded-lg transition-colors">
                                                        Choose different file
                                                    </button>
                                                </div>
                                            </div>
                                        </div>

                                        <!-- Action Buttons -->
                                        <div
                                            class="border-t dark:border-gray-800 bg-gray-50 dark:bg-gray-800/50 px-8 py-6 flex gap-3">
                                            <DialogClose
                                                class="flex-1 px-6 py-3 rounded-full border border-gray-300 dark:border-gray-600 text-gray-700 dark:text-gray-200 font-medium hover:bg-red-50 dark:hover:bg-red-900/20 bg-gray-50 dark:bg-gray-800/40 transition-all duration-150">
                                                Cancel
                                            </DialogClose>
                                            <button v-if="resumeFile" @click="uploadResume" :disabled="uploading"
                                                class="flex-1 px-6 py-3 rounded-full bg-gradient-to-b from-blue-500 to-blue-700 text-white font-medium shadow-lg hover:from-blue-600 hover:to-blue-800 dark:from-blue-600 dark:to-blue-800 dark:hover:from-blue-500 dark:hover:to-blue-700 disabled:opacity-50 disabled:cursor-not-allowed transition-all duration-150 flex items-center justify-center gap-2"
                                                aria-label="Upload resume">
                                                <IconLoader2 v-if="uploading" class="h-5 w-5 animate-spin" :stroke-width="2" />
                                                <span>{{
                                                    uploading ? 'Uploading...' : 'Upload Resume'
                                                }}</span>
                                            </button>
                                        </div>
                                    </DialogContent>
                                </TransitionChild>
                            </div>
                        </div>
                    </DialogPortal>
                </DialogRoot>
            </TransitionRoot>
        </div>
    </div>
</template>

<script>
import { useAuthStore } from '../stores/authStore';
import apiClient from '../services/api';
import { toast } from 'vue-sonner';
import {
    DialogRoot,
    DialogPortal,
    DialogOverlay,
    DialogContent,
    DialogTitle,
    DialogClose,
} from 'reka-ui';
import { TransitionRoot, TransitionChild } from '@headlessui/vue';
import { IconUpload, IconCircleCheck, IconEye, IconLoader2, IconX, IconPencil } from '@tabler/icons-vue';

export default {
    name: 'ProfileView',
    components: {
        DialogRoot,
        DialogPortal,
        DialogOverlay,
        DialogContent,
        DialogTitle,
        DialogClose,
        TransitionRoot,
        TransitionChild,
        IconUpload,
        IconCircleCheck,
        IconEye,
        IconLoader2,
        IconX,
        IconPencil,
    },
    data() {
        return {
            resumeFile: null,
            isDragging: false,
            uploading: false,
            showResumeModal: false,
            loadingResume: false,
        };
    },
    computed: {
        authStore() {
            return useAuthStore();
        },
    },
    mounted() {
        // Fetch fresh profile data on component mount
        if (this.authStore.user.id) {
            this.authStore.fetchProfile(this.authStore.user.id);
        }
    },
    methods: {
        onDropResume(e) {
            this.isDragging = false;
            const files = e.dataTransfer.files;
            if (files.length > 0) {
                this.setResume(files[0]);
            }
        },
        onResumeFileChange(e) {
            const file = e.target.files[0];
            if (file) {
                this.setResume(file);
            }
        },
        async setResume(file) {
            const MAX_FILE_SIZE = 10 * 1024 * 1024; // 10 MB

            if (file.type !== 'application/pdf') {
                toast.error('Please upload a PDF file.');
                return;
            }

            if (file.size > MAX_FILE_SIZE) {
                toast.error('File size must not exceed 10 MB.');
                return;
            }

            this.resumeFile = file;
            toast.success('Resume ready to upload.');
        },
        resetResume() {
            this.resumeFile = null;
            this.$refs.resumeFileInput.value = '';
        },
        async uploadResume() {
            if (!this.resumeFile) return;

            this.uploading = true;
            try {
                const formData = new FormData();
                formData.append('file', this.resumeFile);

                const response = await apiClient.post('/api/resume', formData, {
                    headers: {
                        'Content-Type': 'multipart/form-data',
                    },
                });

                toast.success('Resume uploaded successfully!');
                this.showResumeModal = false;
                this.resetResume();

                // Fetch updated profile from server
                if (response.data.profile_id) {
                    await this.authStore.fetchProfile(this.authStore.user.id);
                }
            } catch (error) {
                toast.error(error.response?.data?.error || 'Failed to upload resume');
            } finally {
                this.uploading = false;
            }
        },
        openResumeModal() {
            this.showResumeModal = true;
        },
        closeResumeModal() {
            this.resetResume();
        },
        async viewResume() {
            if (!this.authStore.profile.resume_storage_path) {
                toast.error('No resume available');
                return;
            }

            this.loadingResume = true;
            try {
                // Generate signed URL by calling backend
                const response = await apiClient.get(
                    `/api/resume/${this.authStore.user.id}`,
                    {
                        params: { path: this.authStore.profile.resume_storage_path },
                    }
                );

                if (response.data.signed_url) {
                    window.open(response.data.signed_url, '_blank');
                }
            } catch (error) {
                toast.error('Failed to open resume');
            } finally {
                this.loadingResume = false;
            }
        },
    },
};
</script>