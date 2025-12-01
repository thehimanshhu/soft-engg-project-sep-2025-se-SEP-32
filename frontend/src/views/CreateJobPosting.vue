<script setup>
import { ref, computed, onMounted } from 'vue';
import { toast } from 'vue-sonner';
import {
  IconArrowRight,
  IconCheck,
  IconEdit,
  IconEye,
  IconRefresh,
  IconBriefcase,
  IconStar,
  IconBuilding,
  IconMapPin,
  IconClock,
  IconFileText,
  IconPlus,
  IconX,
  IconAlignLeft,
  IconListDetails,
  IconCode,
  IconGift,
  IconHeart,
} from '@tabler/icons-vue';
import { useRouter, useRoute } from 'vue-router';
import { TabGroup, TabList, Tab, TabPanels, TabPanel } from '@headlessui/vue';
import { NumberFieldRoot, NumberFieldInput } from 'reka-ui';
import ListboxSelector from '../components/ListboxSelector.vue';
import apiClient from '../services/api';

const router = useRouter();
const route = useRoute();
const currentStep = ref(0);
const isPublishing = ref(false);
const isLoading = ref(false);
const isEditing = computed(() => !!route.params.id);

const form = ref({
  title: '',
  level: '',
  department: '',
  location: '',
  employmentType: '',
  salaryRange: [5, 7],
  description: '',
  generatedJDObj: {},
  jobId: null,
});

const levelOptions = ['Junior', 'Mid', 'Senior', 'Lead'];
const departmentOptions = [
  'Engineering',
  'Product',
  'Marketing',
  'Sales',
  'HR',
  'Finance',
];
const locationGroups = [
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
];
const employmentTypeOptions = [
  'Full-time',
  'Part-time',
  'Contract',
  'Internship',
];

const isStep1Valid = () => {
   return (
     form.value.title &&
     form.value.level &&
     form.value.department &&
     form.value.location &&
     form.value.employmentType &&
     form.value.salaryRange[0] &&
     form.value.salaryRange[1] &&
     form.value.description
   );
 };

const isGenerating = ref(false);

const fetchDraftJob = async () => {
    const jobId = route.params.id;
    isLoading.value = true;
    try {
      const response = await apiClient.get(`/api/job-descriptions/${jobId}`);
      const job = response.data.job_description;
      
      // Parse salary range from string format
      const salaryMatch = job.salary_range?.match(/₹(\d+)L?\s*-\s*₹(\d+)L?/);
      const salaryRange = salaryMatch ? [parseInt(salaryMatch[1]), parseInt(salaryMatch[2])] : [5, 7];
      
      // Parse generated_jd
      const jd = job.generated_jd;
      const generatedJDObj = typeof jd === 'object' ? jd : (typeof jd === 'string' ? JSON.parse(jd) : {});
      
      form.value = {
        title: job.title || '',
        level: job.education_level || '',
        department: job.department || '',
        location: job.location || '',
        employmentType: job.employment_type || '',
        salaryRange: salaryRange,
        description: job.description || '',
        generatedJDObj: generatedJDObj,
        jobId: job.id,
      };
    } catch (error) {
      console.error('Error fetching job:', error);
      toast.error('Failed to load job. Redirecting...');
      router.push('/jobs');
    } finally {
      isLoading.value = false;
    }
  };

const continueToStep2 = async () => {
  if (!isStep1Valid()) {
    toast.error('Please fill in all required fields.');
    return;
  }
  currentStep.value = 1;
  await generateJobDescription();
};

const generateJobDescription = async () => {
  isGenerating.value = true;

  try {
    const payload = {
      title: form.value.title,
      level: form.value.level,
      department: form.value.department,
      location: form.value.location,
      employment_type: form.value.employmentType,
      salary_range: `₹${form.value.salaryRange[0]}L - ₹${form.value.salaryRange[1]}L`,
      description: form.value.description,
    };

    const response = await apiClient.post(
      '/api/job-descriptions/generate',
      payload
    );

    // Store the generated job description for review
    const jd = response.data.job_description.generated_jd;
    form.value.generatedJDObj = typeof jd === 'object' ? jd : JSON.parse(jd);
    form.value.jobId = response.data.job_description.id;

    toast.success('Job description generated!');
    isGenerating.value = false;
  } catch (error) {
    console.error('Error generating job description:', error);
    toast.error(
      error.response?.data?.error ||
        'Failed to generate job description. Please try again.'
    );
    currentStep.value = 0;
    isGenerating.value = false;
  }
};

onMounted(() => {
  if (isEditing.value) {
    fetchDraftJob();
  }
});

const onPublish = async () => {
    isPublishing.value = true;

    try {
      const payload = {
        title: form.value.title,
        education_level: form.value.level,
        department: form.value.department,
        location: form.value.location,
        employment_type: form.value.employmentType,
        salary_range: `₹${form.value.salaryRange[0]}L - ₹${form.value.salaryRange[1]}L`,
        description: form.value.description,
        generated_jd: form.value.generatedJDObj,
        status: 'Published',
      };

      // Always use PUT since job is created during generate step
      await apiClient.put(`/api/job-descriptions/${form.value.jobId}`, payload);
      toast.success('Job posting published successfully!');

      router.push({
        name: 'JobDetail',
        params: { id: form.value.jobId },
      });
   } catch (error) {
      console.error('Error publishing job posting:', error);

      if (error.response?.status === 401) {
        toast.error('Session expired. Please login again.');
        router.push('/login');
        return;
      }

      toast.error(
        error.response?.data?.error ||
          'Failed to publish job posting. Please try again.'
      );
      isPublishing.value = false;
    }
  };
</script>

<template>
  <div class="bg-background-light dark:bg-background-dark min-h-screen">
    <div class="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
      <!-- Back Button -->
      <!-- <button
        v-if="currentStep === 0"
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
      </button> -->

      <!-- Loading State -->
      <div v-if="isLoading" class="flex items-center justify-center min-h-[400px]">
        <div class="text-center">
          <div class="loader-icon w-10 h-10 opacity-30 mx-auto mb-4">
            <img src="/favicon.svg" alt="Loading" />
          </div>
          <p class="text-gray-600 dark:text-gray-400">
            Loading job...
          </p>
        </div>
      </div>

      <!-- Header -->
      <div v-else class="mb-8">
        <h1 class="text-3xl font-bold dark:text-white mb-2 heading-1">
          {{ currentStep === 0 ? (isEditing ? 'Edit Job Posting' : 'Create Job Posting') : 'Review & Publish' }}
        </h1>
        <p class="text-gray-600 dark:text-gray-400 text-sm">
          {{
            currentStep === 0
              ? (isEditing ? 'Update the job details.' : 'Fill in the essential details to get started.')
              : 'Review the generated job description and make edits if needed, then publish.'
          }}
        </p>
      </div>

      <!-- Stepper Progress Indicator -->
      <div v-if="!isLoading" class="mb-8">
        <div class="flex items-center gap-3">
          <!-- Step 1 -->
          <div class="flex items-center flex-1 min-w-0">
            <div
              :class="[
                'w-10 h-10 rounded-full flex items-center justify-center font-semibold text-white text-sm transition-all duration-300 flex-shrink-0 shadow-md',
                currentStep >= 0
                  ? 'bg-gradient-to-b from-blue-500 to-blue-700 dark:from-blue-600 dark:to-blue-800'
                  : 'bg-gradient-to-b from-gray-400 to-gray-500 dark:from-gray-600 dark:to-gray-700',
              ]"
            >
              {{ currentStep >= 1 ? '✓' : '1' }}
            </div>
            <div class="ml-2 min-w-0">
              <p
                class="text-xs font-semibold text-gray-500 dark:text-gray-400 uppercase tracking-wider"
              >
                Step 1
              </p>
              <p
                :class="[
                  'text-xs font-medium truncate',
                  currentStep >= 0
                    ? 'text-gray-700 dark:text-gray-300'
                    : 'text-gray-500 dark:text-gray-400',
                ]"
              >
                Essential
              </p>
            </div>
          </div>

          <!-- Connector -->
          <div
            :class="[
              'h-0.5 flex-1 transition-all duration-300',
              currentStep >= 1 ? 'bg-blue-600' : 'bg-gray-300 dark:bg-gray-600',
            ]"
          ></div>

          <!-- Step 2 -->
          <div class="flex items-center flex-1 min-w-0">
            <div
              :class="[
                'w-10 h-10 rounded-full flex items-center justify-center font-semibold text-white text-sm transition-all duration-300 flex-shrink-0 shadow-md',
                currentStep >= 1
                  ? 'bg-gradient-to-b from-blue-500 to-blue-700 dark:from-blue-600 dark:to-blue-800'
                  : 'bg-gradient-to-b from-gray-400 to-gray-500 dark:from-gray-600 dark:to-gray-700',
              ]"
            >
              2
            </div>
            <div class="ml-2 min-w-0">
              <p
                class="text-xs font-semibold text-gray-500 dark:text-gray-400 uppercase tracking-wider"
              >
                Step 2
              </p>
              <p
                :class="[
                  'text-xs font-medium truncate',
                  currentStep >= 1
                    ? 'text-gray-700 dark:text-gray-300'
                    : 'text-gray-500 dark:text-gray-400',
                ]"
              >
                Review
              </p>
            </div>
          </div>
        </div>
      </div>

      <!-- Step 1: Essential Details -->
      <div v-if="!isLoading" v-show="currentStep === 0" class="pb-32">
        <form @submit.prevent="continueToStep2" class="space-y-6">
          <!-- Job Title + Salary Range -->
          <div class="grid grid-cols-1 md:grid-cols-3 gap-6">
            <div class="md:col-span-2">
              <label
                class="block text-sm font-semibold text-gray-700 dark:text-gray-300 mb-2"
              >
                <span class="flex items-center">
                  <IconBriefcase class="w-4 h-4 mr-2" :stroke-width="2" />
                  <span>Job Title</span>
                  <span class="text-red-500 ml-1.5 text-base">*</span>
                </span>
              </label>
              <input
                v-model="form.title"
                type="text"
                class="input w-full"
                placeholder="e.g. Senior Software Engineer, Product Manager"
              />
            </div>

            <div>
              <label
                class="block text-sm font-semibold text-gray-700 dark:text-gray-300 mb-2"
              >
                <span class="flex items-center">
                  <span class="text-lg mr-1.5">₹</span>
                  <span>Salary</span>
                  <span class="text-red-500 ml-1.5 text-base">*</span>
                </span>
              </label>

              <div class="flex items-center gap-2">
                <NumberFieldRoot
                  v-model="form.salaryRange[0]"
                  :max="form.salaryRange[1]"
                  :min="1"
                >
                  <NumberFieldInput class="input" />
                </NumberFieldRoot>
                <span class="text-gray-400 font-medium text-sm">-</span>
                <NumberFieldRoot
                  v-model="form.salaryRange[1]"
                  :min="form.salaryRange[0]"
                  :max="50"
                >
                  <NumberFieldInput class="input" />
                </NumberFieldRoot>
              </div>
            </div>
          </div>

          <!-- Level + Department -->
          <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div>
              <label
                class="block text-sm font-semibold text-gray-700 dark:text-gray-300 mb-2"
              >
                <span class="flex items-center">
                  <IconStar class="w-4 h-4 mr-2" :stroke-width="2" />
                  <span>Level</span>
                  <span class="text-red-500 ml-1.5 text-base">*</span>
                </span>
              </label>
              <ListboxSelector
                v-model="form.level"
                placeholder="Select"
                :options="levelOptions"
                :show-label="false"
              />
            </div>
            <div>
              <label
                class="block text-sm font-semibold text-gray-700 dark:text-gray-300 mb-2"
              >
                <span class="flex items-center">
                  <IconBuilding class="w-4 h-4 mr-2" :stroke-width="2" />
                  <span>Department</span>
                  <span class="text-red-500 ml-1.5 text-base">*</span>
                </span>
              </label>
              <ListboxSelector
                v-model="form.department"
                placeholder="Select"
                :options="departmentOptions"
                :show-label="false"
              />
            </div>
          </div>

          <!-- Location + Employment Type -->
          <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div>
              <label
                class="block text-sm font-semibold text-gray-700 dark:text-gray-300 mb-2"
              >
                <span class="flex items-center">
                  <IconMapPin class="w-4 h-4 mr-2" :stroke-width="2" />
                  <span>Location</span>
                  <span class="text-red-500 ml-1.5 text-base">*</span>
                </span>
              </label>
              <ListboxSelector
                v-model="form.location"
                placeholder="Select"
                :grouped-options="locationGroups"
                :show-label="false"
              />
            </div>
            <div>
              <label
                class="block text-sm font-semibold text-gray-700 dark:text-gray-300 mb-2"
              >
                <span class="flex items-center">
                  <IconClock class="w-4 h-4 mr-2" :stroke-width="2" />
                  <span>Employment Type</span>
                  <span class="text-red-500 ml-1.5 text-base">*</span>
                </span>
              </label>
              <ListboxSelector
                v-model="form.employmentType"
                placeholder="Select"
                :options="employmentTypeOptions"
                :show-label="false"
              />
            </div>
          </div>

          <!-- Role Description -->
          <div>
            <label
              class="block text-sm font-semibold text-gray-700 dark:text-gray-300 mb-2"
            >
              <span class="flex items-center">
                <IconFileText class="w-4 h-4 mr-2" :stroke-width="2" />
                <span>About the Role</span>
                <span class="text-red-500 ml-1.5 text-base">*</span>
              </span>
            </label>
            <textarea
              v-model="form.description"
              rows="10"
              class="input w-full resize-none py-3 px-4 h-auto rounded-xl"
              placeholder="Share what makes this role unique. Include: key responsibilities, team context, required skills, growth opportunities, and what success looks like in the first 90 days."
            ></textarea>
          </div>
        </form>
      </div>

      <!-- Step 2: Review & Publish -->
      <div v-if="!isLoading" v-show="currentStep === 1" class="pb-32">
        <!-- Loading State -->
        <div
          v-if="isGenerating"
          class="flex items-center justify-center min-h-[400px] mt-20"
        >
          <div class="text-center">
            <div class="loader-icon w-10 h-10 opacity-30 mx-auto mb-4">
              <img src="/favicon.svg" alt="Loading" />
            </div>
            <p class="text-gray-600 dark:text-gray-400">
              Generating your job description...
            </p>
          </div>
        </div>

        <!-- Review State -->
        <div v-else class="space-y-6">
          <TabGroup>
            <TabList
              class="flex space-x-8 border-b-[1px] dark:border-border-dark/50 w-full mb-6"
            >
              <Tab v-slot="{ selected }" as="template">
                <button
                  class="relative inline-flex items-center justify-center pb-4 text-md font-medium focus:outline-none"
                  :class="
                    selected
                      ? 'text-gray-800 dark:text-blue-400 border-b-2 border-blue-600 dark:border-blue-400'
                      : 'text-gray-500 dark:text-gray-400 border-b-2 border-transparent'
                  "
                >
                  <IconEdit class="w-5 h-5 mr-2" :stroke-width="1.5" />
                  Edit
                </button>
              </Tab>
              <Tab v-slot="{ selected }" as="template">
                <button
                  class="relative inline-flex items-center justify-center pb-4 text-md font-medium focus:outline-none"
                  :class="
                    selected
                      ? 'text-gray-800 dark:text-blue-400 border-b-2 border-blue-600 dark:border-blue-400'
                      : 'text-gray-500 dark:text-gray-400 border-b-2 border-transparent'
                  "
                >
                  <IconEye class="w-5 h-5 mr-2" :stroke-width="1.5" />
                  Preview
                </button>
              </Tab>
            </TabList>

            <TabPanels>
              <TabPanel>
                 <!-- Edit Mode -->
                 <div class="space-y-8">
                   <!-- Title -->
                   <div class="border-b dark:border-gray-800 pb-6">
                     <label class="flex items-center gap-2 text-sm font-bold text-gray-900 dark:text-white mb-3 uppercase tracking-wide">
                       <IconBriefcase class="w-4 h-4 text-gray-600 dark:text-gray-400" :stroke-width="1.5" />
                       Job Title
                     </label>
                     <input
                       v-model="form.generatedJDObj.title"
                       type="text"
                       class="input w-full"
                       placeholder="e.g., Senior Software Engineer"
                     />
                   </div>

                   <!-- Overview -->
                   <div class="border-b dark:border-gray-800 pb-6">
                     <label class="flex items-center gap-2 text-sm font-bold text-gray-900 dark:text-white mb-3 uppercase tracking-wide">
                       <IconAlignLeft class="w-4 h-4 text-gray-600 dark:text-gray-400" :stroke-width="1.5" />
                       Overview
                     </label>
                     <textarea
                       v-model="form.generatedJDObj.overview"
                       rows="3"
                       class="input w-full resize-none py-3 px-4 h-auto rounded-xl"
                       placeholder="Brief summary of the role"
                     ></textarea>
                   </div>

                   <!-- Key Details Grid -->
                   <div class="border-b dark:border-gray-800 pb-6">
                     <h3 class="flex items-center gap-2 text-sm font-bold text-gray-900 dark:text-white mb-4 uppercase tracking-wide">
                       <IconListDetails class="w-4 h-4 text-gray-600 dark:text-gray-400" :stroke-width="1.5" />
                       Key Details
                     </h3>
                     <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
                       <div>
                        <label class="block text-xs font-semibold text-gray-600 dark:text-gray-400 mb-2 uppercase">Location</label>
                        <input
                          v-model="form.generatedJDObj.location"
                          type="text"
                          class="input w-full"
                        />
                       </div>
                       <div>
                        <label class="block text-xs font-semibold text-gray-600 dark:text-gray-400 mb-2 uppercase">Employment Type</label>
                        <input
                          v-model="form.generatedJDObj.employment_type"
                          type="text"
                          class="input w-full"
                        />
                       </div>
                       <div>
                        <label class="block text-xs font-semibold text-gray-600 dark:text-gray-400 mb-2 uppercase">Experience Required</label>
                        <input
                          v-model="form.generatedJDObj.experience_years"
                          type="text"
                          class="input w-full"
                        />
                       </div>
                       <div>
                        <label class="block text-xs font-semibold text-gray-600 dark:text-gray-400 mb-2 uppercase">Salary Range</label>
                        <input
                          v-model="form.generatedJDObj.salary_range"
                          type="text"
                          class="input w-full"
                        />
                       </div>
                       <div>
                        <label class="block text-xs font-semibold text-gray-600 dark:text-gray-400 mb-2 uppercase">Department</label>
                        <input
                          v-model="form.generatedJDObj.department"
                          type="text"
                          class="input w-full"
                        />
                       </div>
                       <div>
                        <label class="block text-xs font-semibold text-gray-600 dark:text-gray-400 mb-2 uppercase">Company Overview</label>
                        <input
                          v-model="form.generatedJDObj.company_overview"
                          type="text"
                          class="input w-full"
                        />
                       </div>
                     </div>
                   </div>

                   <!-- Responsibilities -->
                   <div class="border-b dark:border-gray-800 pb-6">
                     <h3 class="flex items-center gap-2 text-sm font-bold text-gray-900 dark:text-white mb-4 uppercase tracking-wide">
                       <IconFileText class="w-4 h-4 text-gray-600 dark:text-gray-400" :stroke-width="1.5" />
                       Responsibilities
                     </h3>
                     <div class="space-y-3">
                       <div
                         v-for="(item, idx) in form.generatedJDObj.responsibilities"
                         :key="idx"
                         class="flex gap-3 items-center"
                       >
                         <input
                           v-model="form.generatedJDObj.responsibilities[idx]"
                           type="text"
                           class="input flex-1"
                         />
                         <button
                           @click="form.generatedJDObj.responsibilities.splice(idx, 1)"
                           class="text-gray-400 hover:text-red-600 hover:bg-red-50 dark:hover:bg-red-900/20 mt-2.5 flex-shrink-0 p-1 rounded transition-colors"
                           title="Remove"
                         >
                           <IconX class="w-4 h-4" :stroke-width="2" />
                         </button>
                       </div>
                       <button
                         @click="form.generatedJDObj.responsibilities.push('')"
                         class="flex items-center gap-2 text-blue-600 hover:text-blue-700 dark:hover:text-blue-400 text-sm font-medium mt-3 px-3 py-2 rounded-lg hover:bg-blue-50 dark:hover:bg-blue-900/20 transition-colors"
                       >
                         <IconPlus class="w-4 h-4" :stroke-width="2" />
                         Add Responsibility
                       </button>
                     </div>
                   </div>

                   <!-- Core Qualifications -->
                   <div class="border-b dark:border-gray-800 pb-6">
                     <h3 class="flex items-center gap-2 text-sm font-bold text-gray-900 dark:text-white mb-4 uppercase tracking-wide">
                       <IconStar class="w-4 h-4 text-gray-600 dark:text-gray-400" :stroke-width="1.5" />
                       Qualifications
                     </h3>
                     <div class="space-y-3">
                       <div
                         v-for="(item, idx) in form.generatedJDObj.core_qualifications"
                         :key="idx"
                         class="flex gap-3 items-center"
                       >
                         <input
                           v-model="form.generatedJDObj.core_qualifications[idx]"
                           type="text"
                           class="input flex-1"
                         />
                         <button
                           @click="form.generatedJDObj.core_qualifications.splice(idx, 1)"
                           class="text-gray-400 hover:text-red-600 hover:bg-red-50 dark:hover:bg-red-900/20 mt-2.5 flex-shrink-0 p-1 rounded transition-colors"
                           title="Remove"
                         >
                           <IconX class="w-4 h-4" :stroke-width="2" />
                         </button>
                       </div>
                       <button
                         @click="form.generatedJDObj.core_qualifications.push('')"
                         class="flex items-center gap-2 text-blue-600 hover:text-blue-700 dark:hover:text-blue-400 text-sm font-medium mt-3 px-3 py-2 rounded-lg hover:bg-blue-50 dark:hover:bg-blue-900/20 transition-colors"
                       >
                         <IconPlus class="w-4 h-4" :stroke-width="2" />
                         Add Qualification
                       </button>
                     </div>
                   </div>

                   <!-- Tech Stack -->
                   <div class="border-b dark:border-gray-800 pb-6">
                     <h3 class="flex items-center gap-2 text-sm font-bold text-gray-900 dark:text-white mb-4 uppercase tracking-wide">
                       <IconCode class="w-4 h-4 text-gray-600 dark:text-gray-400" :stroke-width="1.5" />
                       Tech Stack
                     </h3>
                     <div class="space-y-3">
                       <div
                         v-for="(item, idx) in form.generatedJDObj.tech_stack"
                         :key="idx"
                         class="flex gap-3 items-center"
                       >
                         <input
                           v-model="form.generatedJDObj.tech_stack[idx]"
                           type="text"
                           class="input flex-1"
                         />
                         <button
                           @click="form.generatedJDObj.tech_stack.splice(idx, 1)"
                           class="text-gray-400 hover:text-red-600 hover:bg-red-50 dark:hover:bg-red-900/20 mt-2.5 flex-shrink-0 p-1 rounded transition-colors"
                           title="Remove"
                         >
                           <IconX class="w-4 h-4" :stroke-width="2" />
                         </button>
                       </div>
                       <button
                         @click="form.generatedJDObj.tech_stack.push('')"
                         class="flex items-center gap-2 text-blue-600 hover:text-blue-700 dark:hover:text-blue-400 text-sm font-medium mt-3 px-3 py-2 rounded-lg hover:bg-blue-50 dark:hover:bg-blue-900/20 transition-colors"
                       >
                         <IconPlus class="w-4 h-4" :stroke-width="2" />
                         Add Technology
                       </button>
                     </div>
                   </div>

                   <!-- Benefits -->
                   <div class="border-b dark:border-gray-800 pb-6">
                     <h3 class="flex items-center gap-2 text-sm font-bold text-gray-900 dark:text-white mb-4 uppercase tracking-wide">
                       <IconGift class="w-4 h-4 text-gray-600 dark:text-gray-400" :stroke-width="1.5" />
                       Benefits
                     </h3>
                     <div class="space-y-3">
                       <div
                         v-for="(item, idx) in form.generatedJDObj.benefits"
                         :key="idx"
                         class="flex gap-3 items-center"
                       >
                         <input
                           v-model="form.generatedJDObj.benefits[idx]"
                           type="text"
                           class="input flex-1"
                         />
                         <button
                           @click="form.generatedJDObj.benefits.splice(idx, 1)"
                           class="text-gray-400 hover:text-red-600 hover:bg-red-50 dark:hover:bg-red-900/20 mt-2.5 flex-shrink-0 p-1 rounded transition-colors"
                           title="Remove"
                         >
                           <IconX class="w-4 h-4" :stroke-width="2" />
                         </button>
                       </div>
                       <button
                         @click="form.generatedJDObj.benefits.push('')"
                         class="flex items-center gap-2 text-blue-600 hover:text-blue-700 dark:hover:text-blue-400 text-sm font-medium mt-3 px-3 py-2 rounded-lg hover:bg-blue-50 dark:hover:bg-blue-900/20 transition-colors"
                       >
                         <IconPlus class="w-4 h-4" :stroke-width="2" />
                         Add Benefit
                       </button>
                     </div>
                   </div>

                   <!-- Why Join -->
                   <div>
                     <label class="flex items-center gap-2 text-sm font-bold text-gray-900 dark:text-white mb-3 uppercase tracking-wide">
                       <IconHeart class="w-4 h-4 text-gray-600 dark:text-gray-400" :stroke-width="1.5" />
                       Why Join Us
                     </label>
                     <textarea
                       v-model="form.generatedJDObj.why_join"
                       rows="3"
                       class="input w-full resize-none py-3 px-4 h-auto rounded-xl"
                       placeholder="Tell candidates why they should join your team"
                     ></textarea>
                   </div>
                 </div>
               </TabPanel>

              <TabPanel>
                <!-- Preview Mode -->
                <div
                  class="bg-white dark:bg-gray-900 rounded-xl p-8 border border-gray-200 dark:border-gray-800 space-y-6"
                >
                  <div v-if="form.generatedJDObj.title" class="border-b dark:border-gray-700 pb-4">
                    <h2 class="text-2xl font-bold text-gray-900 dark:text-white">{{ form.generatedJDObj.title }}</h2>
                  </div>
                  
                  <div v-if="form.generatedJDObj.overview" class="space-y-2">
                    <h3 class="font-semibold text-gray-700 dark:text-gray-300">Overview</h3>
                    <p class="text-gray-600 dark:text-gray-400">{{ form.generatedJDObj.overview }}</p>
                  </div>

                  <div class="grid grid-cols-2 gap-4 md:grid-cols-4">
                    <div v-if="form.generatedJDObj.location" class="space-y-1">
                      <p class="text-xs font-semibold text-gray-500 dark:text-gray-400 uppercase">Location</p>
                      <p class="text-gray-900 dark:text-white">{{ form.generatedJDObj.location }}</p>
                    </div>
                    <div v-if="form.generatedJDObj.employment_type" class="space-y-1">
                      <p class="text-xs font-semibold text-gray-500 dark:text-gray-400 uppercase">Type</p>
                      <p class="text-gray-900 dark:text-white">{{ form.generatedJDObj.employment_type }}</p>
                    </div>
                    <div v-if="form.generatedJDObj.experience_years" class="space-y-1">
                      <p class="text-xs font-semibold text-gray-500 dark:text-gray-400 uppercase">Experience</p>
                      <p class="text-gray-900 dark:text-white">{{ form.generatedJDObj.experience_years }}</p>
                    </div>
                    <div v-if="form.generatedJDObj.salary_range" class="space-y-1">
                      <p class="text-xs font-semibold text-gray-500 dark:text-gray-400 uppercase">Salary</p>
                      <p class="text-gray-900 dark:text-white">{{ form.generatedJDObj.salary_range }}</p>
                    </div>
                  </div>

                  <div v-if="form.generatedJDObj.responsibilities && form.generatedJDObj.responsibilities.length" class="space-y-2">
                    <h3 class="font-semibold text-gray-700 dark:text-gray-300">Responsibilities</h3>
                    <ul class="list-disc list-inside space-y-1">
                      <li v-for="(item, idx) in form.generatedJDObj.responsibilities" :key="idx" class="text-gray-600 dark:text-gray-400">
                        {{ item }}
                      </li>
                    </ul>
                  </div>

                  <div v-if="form.generatedJDObj.core_qualifications && form.generatedJDObj.core_qualifications.length" class="space-y-2">
                    <h3 class="font-semibold text-gray-700 dark:text-gray-300">Qualifications</h3>
                    <ul class="list-disc list-inside space-y-1">
                      <li v-for="(item, idx) in form.generatedJDObj.core_qualifications" :key="idx" class="text-gray-600 dark:text-gray-400">
                        {{ item }}
                      </li>
                    </ul>
                  </div>

                  <div v-if="form.generatedJDObj.benefits && form.generatedJDObj.benefits.length" class="space-y-2">
                    <h3 class="font-semibold text-gray-700 dark:text-gray-300">Benefits</h3>
                    <ul class="list-disc list-inside space-y-1">
                      <li v-for="(item, idx) in form.generatedJDObj.benefits" :key="idx" class="text-gray-600 dark:text-gray-400">
                        {{ item }}
                      </li>
                    </ul>
                  </div>
                </div>
              </TabPanel>
            </TabPanels>
          </TabGroup>
        </div>
      </div>
    </div>

    <!-- Sticky Bottom Floating Action Buttons -->
    <div
      v-if="!isLoading && currentStep === 0"
      class="sticky bottom-0 w-full flex justify-center z-[99] pointer-events-auto py-8 bg-gradient-to-t from-background-light via-background-light/80 to-transparent dark:from-background-dark dark:via-background-dark/80 dark:to-transparent"
    >
      <form @submit.prevent="continueToStep2">
        <button
          type="submit"
          class="btn-primary shadow-xl hover:shadow-2xl transition-shadow flex items-center gap-2"
        >
          <span>Continue</span>
          <IconArrowRight class="w-5 h-5" :stroke-width="1.5" />
        </button>
      </form>
    </div>

    <div
      v-if="!isLoading && currentStep === 1 && !isGenerating"
      class="sticky bottom-0 w-full flex justify-center z-[99] pointer-events-auto py-8 bg-gradient-to-t from-background-light via-background-light/80 to-transparent dark:from-background-dark dark:via-background-dark/80 dark:to-transparent"
    >
      <div class="flex gap-4">
        <button @click="currentStep = 0" class="btn-secondary">Back</button>
        <button
          @click="generateJobDescription"
          :disabled="isGenerating"
          class="btn-secondary flex items-center gap-2 disabled:opacity-50 disabled:cursor-not-allowed"
        >
          <IconRefresh
            class="w-5 h-5"
            :stroke-width="1.5"
            :class="{ 'animate-spin': isGenerating }"
          />
          Regenerate
        </button>
        <button
          @click="onPublish"
          :disabled="isPublishing"
          class="btn-primary flex items-center gap-2 disabled:opacity-50 disabled:cursor-not-allowed shadow-xl hover:shadow-2xl transition-shadow"
        >
          <svg
            v-if="isPublishing"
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
          <IconCheck v-else class="w-5 h-5" />
          <span>{{
            isPublishing ? 'Publishing...' : 'Publish Job Posting'
          }}</span>
        </button>
      </div>
    </div>
  </div>
</template>

<style scoped>
.loader-icon {
  animation: smooth-spin 2s cubic-bezier(0.4, 0.1, 0.6, 0.9) infinite;
}

@keyframes smooth-spin {
  0% {
    transform: rotate(0deg);
  }
  100% {
    transform: rotate(360deg);
  }
}

.loader-icon img {
  filter: grayscale(100%);
}
</style>
