<template>
  <div class="p-4">
    <h3 class="text-xl font-semibold text-gray-800 mb-4">Interview Schedule</h3>

    <!-- Interview Cards -->
    <div class="grid md:grid-cols-2 gap-4">
      <div
        v-for="(interview, index) in interviews"
        :key="index"
        class="border border-gray-200 rounded-xl p-4 shadow-sm bg-white"
      >
        <div class="flex justify-between items-start mb-3">
          <div>
            <h4 class="text-lg font-semibold text-gray-800">{{ interview.name }}</h4>
            <p class="text-sm text-gray-500">
              {{ interview.date }} — {{ interview.time }}
            </p>
            <p class="text-sm mt-1">
              <span
                :class="[
                  'px-2 py-0.5 rounded-full text-xs font-medium',
                  interview.status === 'Completed'
                    ? 'bg-green-100 text-green-700'
                    : 'bg-yellow-100 text-yellow-700'
                ]"
              >
                {{ interview.status }}
              </span>
            </p>
          </div>
          <div class="space-x-2">
            <button
              v-if="!authStore.isHR"  
              :disabled="interview.status === 'Completed'"
              @click="joinMeet(interview)"
              :class="[
                'px-3 py-1 rounded-md text-sm font-medium',
                interview.status === 'Completed'
                  ? 'bg-gray-200 text-gray-400 cursor-not-allowed'
                  : 'bg-blue-600 text-white hover:bg-blue-700'
              ]"
            >
              Join Meet
            </button>
            <button
              class="px-3 py-1 rounded-md bg-gray-100 hover:bg-gray-200 text-gray-800 text-sm font-medium"
              @click="openDetails(interview)"
            >
              View
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- Details Popup -->
    <div
      v-if="showPopup"
      class="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50"
    >
      <div class="bg-white rounded-xl shadow-lg w-full max-w-2xl">
        <!-- Header -->
        <div class="flex justify-between items-center border-b p-4">
          <h4 class="font-semibold text-gray-800">
            Interview Details — {{ selectedInterview.name }}
          </h4>
          <button
            @click="showPopup = false"
            class="text-gray-500 hover:text-gray-700 text-xl"
          >
            ✕
          </button>
        </div>

        <!-- Content -->
        <div class="p-5 space-y-4">
          <div>
            <p class="text-gray-700">
              <span class="font-medium">Resume Link:</span>
              <a
                :href="selectedInterview.resume"
                target="_blank"
                class="text-blue-600 hover:underline ml-1"
              >
                View Resume
              </a>
            </p>
          </div>

          <div class="border-t pt-4">
            <h5 class="font-semibold text-gray-800 mb-2">AI Interview Feedback</h5>
            <p class="text-gray-700 mb-2">
              The AI interviewer analyzed candidate responses on communication,
              problem-solving, and technical proficiency.
            </p>

            <ul class="list-disc ml-6 text-gray-700">
              <li>
                <strong>Technical Skills:</strong>
                {{ selectedInterview.feedback.skills }}
              </li>
              <li>
                <strong>Soft Skills:</strong>
                {{ selectedInterview.feedback.soft }}
              </li>
              <li>
                <strong>Improvement Area:</strong>
                {{ selectedInterview.feedback.improvement }}
              </li>
            </ul>
          </div>
        </div>
      </div>
    </div>

    <!-- GMeet-like window -->
    <div
      v-if="showMeet"
      class="fixed inset-0 bg-black bg-opacity-80 flex items-center justify-center z-50"
    >
      <div class="bg-gray-900 rounded-xl shadow-lg w-full max-w-4xl h-[80vh] relative">
        <div class="flex justify-between items-center bg-gray-800 text-white px-4 py-2 rounded-t-xl">
          <h4 class="font-semibold">Meeting with {{ selectedInterview.name }}</h4>
          <button @click="endMeet" class="text-red-400 hover:text-red-500 text-xl">
            ✕
          </button>
        </div>

        <div class="flex-1 flex items-center justify-center text-white text-2xl">
          <p>🔴 Live Meeting Interface</p>
        </div>

        <div class="flex justify-center gap-4 pb-4">
          <button
            @click="endMeet"
            class="bg-red-600 hover:bg-red-700 text-white px-4 py-2 rounded-full font-semibold"
          >
            End Call
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from "vue";

const interviews = ref([
  {
    name: "John Doe",
    date: "2025-11-10",
    time: "10:30 AM",
    status: "Scheduled",
    resume: "#",
    feedback: {
      skills: "Strong backend development (Flask, REST APIs).",
      soft: "Excellent communication and problem-solving clarity.",
      improvement: "Could elaborate more on deployment automation.",
    },
  },
  {
    name: "Priya Sharma",
    date: "2025-11-08",
    time: "2:00 PM",
    status: "Completed",
    resume: "#",
    feedback: {
      skills: "Great understanding of Vue and component-based design.",
      soft: "Confident speaker with structured answers.",
      improvement: "Needs to improve real-time debugging explanation.",
    },
  },
]);

const showPopup = ref(false);
const selectedInterview = ref({});
const showMeet = ref(false);

function openDetails(interview) {
  selectedInterview.value = interview;
  showPopup.value = true;
}

function joinMeet(interview) {
  if (interview.status !== "Completed") {
    selectedInterview.value = interview;
    showMeet.value = true;
  }
}

function endMeet() {
  showMeet.value = false;
}
</script>

<script>
import { useApplicationStore } from '../stores/applicationStore';
import { useAuthStore } from '../stores/authStore';
import { formatSalary, formatDate } from '@/utils/formatters';
import jobsData from '@/assets/jobs.json';

export default {
  name: 'JobDetailView',
  computed: {
    authStore() {
      return useAuthStore();
    },
    job() {
      const jobId = parseInt(this.$route.params.id);
      return jobsData.find((job) => job.id === jobId);
    },
    isApplied() {
      return (jobId) => {
        const applicationStore = useApplicationStore();
        return applicationStore.isApplied(jobId);
      };
    },
  },
  methods: {
    applyToJob(job) {
      const authStore = useAuthStore();
      if (!authStore.isLoggedIn) return this.$router.push('/login');
      if (!authStore.hasProfile) return this.$router.push('/profile-setup');
      const appStore = useApplicationStore();
      appStore.addApplication(job);
    },
    editJob() {
      alert('Edit functionality coming soon!');
    },
    deleteJob() {
      if (confirm('Are you sure you want to delete this job?')) {
        alert('Delete functionality coming soon!');
      }
    },
    formatSalary,
    formatDate,
  },
};
</script>

