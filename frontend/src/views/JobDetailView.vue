<template>
  <div class="p-6 min-h-screen bg-gray-50">
    <h2 class="text-xl font-semibold mb-4 text-gray-700">Job Page - 1</h2>

    <!-- Job Header -->
    <div class="bg-white shadow-md rounded-2xl p-6 border border-gray-200 mb-6">
      <div class="flex flex-col md:flex-row justify-between items-start md:items-center">
        <div>
          <h1 class="text-2xl font-bold text-gray-800">{{ jobData.title }}</h1>
          <p class="text-gray-600 mt-1">
            <span class="font-medium">Job Name:</span> {{ jobData.name }}
          </p>
          <p class="text-gray-600 mt-1">
            <span class="font-medium">Level:</span> {{ jobData.level }}
          </p>
          <p class="text-gray-600 mt-1">
            <span class="font-medium">Location:</span> {{ jobData.location }}
          </p>
        </div>

        <!-- Skills -->
        <div class="flex flex-wrap gap-2 mt-3 md:mt-0">
          <span
            v-for="(skill, idx) in jobData.skills"
            :key="idx"
            class="px-3 py-1 text-sm rounded-full"
            :class="skillColors[idx % skillColors.length]"
          >
            {{ skill }}
          </span>
        </div>
      </div>
    </div>

    <!-- Tabs -->
    <div class="bg-white shadow-sm rounded-xl p-4 border border-gray-200">
      <!-- Tab Buttons -->
      <div class="flex gap-3 mb-4 border-b border-gray-200 pb-2">
        <button
          v-for="tab in tabs"
          :key="tab.name"
          @click="activeTab = tab.name"
          :class="[
            'px-4 py-1 rounded-md border text-sm font-medium transition',
            activeTab === tab.name
              ? 'bg-blue-600 text-white border-blue-600'
              : 'bg-white text-gray-700 border-gray-300 hover:bg-gray-100'
          ]"
        >
          {{ tab.label }}
        </button>
      </div>

      <!-- Dynamic Component -->
      <component :is="components[activeTab]" />
    </div>
    <!-- Chatbot popup appears at bottom right -->
    <ChatBot v-if="showChatbot" @close="showChatbot = false" />
    <!-- Floating Help and Chatbot Buttons -->
    <div class="fixed bottom-6 right-6 flex flex-col gap-3 z-50">
      <!-- Help Button -->
      <button
        @click="showHelp = true"
        class="w-12 h-12 flex items-center justify-center rounded-full bg-white shadow-md hover:bg-gray-100 border transition"
        title="Help"
      >
        <CircleHelp class="w-6 h-6 text-gray-600" />
      </button>

      <!-- Chatbot Button -->
      <button
        @click="showChatbot = true"
        class="w-12 h-12 flex items-center justify-center rounded-full bg-yellow-400 hover:bg-yellow-500 shadow-md transition"
        title="Chat with Assistant"
      >
        <MessageCircle class="w-6 h-6 text-white" />
      </button>
    </div>




  </div>
</template>

<script setup>
import { ref } from "vue";
import JobJD from "./JobJD.vue";
import JobCandidates from "./JobCandidates.vue";
import JobAIScreening from "./JobAIScreening.vue";
import JobInterviews from "./JobInterviews.vue";

import { useApplicationStore } from '../stores/applicationStore';
import { useAuthStore } from '../stores/authStore';
import { formatSalary, formatDate } from '@/utils/formatters';
import jobsData from '@/assets/jobs.json';

const components = { JobJD, JobCandidates, JobAIScreening, JobInterviews };

const tabs = [
  { name: "JobJD", label: "JD" },
  { name: "JobCandidates", label: "Candidates" },
  { name: "JobAIScreening", label: "AI Screening" },
  { name: "JobInterviews", label: "Interviews" },
];

const activeTab = ref("JobJD");

/* Mock job data (replace with API response later) */
const jobData = ref({
  title: "Senior Data Analyst",
  name: "Data Insights Lead",
  level: "Senior",
  location: "Pune, India",
  skills: ["Python", "Data Science", "SQL"],
});

const skillColors = [
  "bg-blue-100 text-blue-700",
  "bg-green-100 text-green-700",
  "bg-purple-100 text-purple-700",
  "bg-yellow-100 text-yellow-700",
];
import { CircleHelp, MessageCircle } from "lucide-vue-next";

import ChatBot from "./ChatBot.vue";

const showChatbot = ref(false);

</script>

