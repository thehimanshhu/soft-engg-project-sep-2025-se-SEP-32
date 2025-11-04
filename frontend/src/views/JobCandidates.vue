<template>
  <div class="p-4 bg-gray-50 rounded-xl border border-gray-200">
    <h3 class="font-semibold text-gray-800 mb-4">Candidates</h3>

    <!-- Candidate Table -->
    <div class="overflow-x-auto">
      <table class="min-w-full border-collapse bg-white shadow-sm rounded-lg overflow-hidden">
        <thead class="bg-gray-100 text-gray-700">
          <tr>
            <th class="px-4 py-2 text-left text-sm font-medium border-b">Name</th>
            <th class="px-4 py-2 text-left text-sm font-medium border-b">Match %</th>
            <th class="px-4 py-2 text-left text-sm font-medium border-b">Email</th>
            <th class="px-4 py-2 text-left text-sm font-medium border-b">Experience</th>
            <th class="px-4 py-2 text-left text-sm font-medium border-b">Location</th>
            <th class="px-4 py-2 text-left text-sm font-medium border-b">Applied Date</th>
            <th class="px-4 py-2 text-left text-sm font-medium border-b">Skills</th>
            <th class="px-4 py-2 text-center text-sm font-medium border-b">Action</th>
          </tr>
        </thead>
        <tbody>
          <tr
            v-for="(candidate, index) in candidates"
            :key="index"
            class="hover:bg-gray-50 transition"
          >
            <td class="px-4 py-2 border-b text-gray-800 font-medium">{{ candidate.name }}</td>
            <td class="px-4 py-2 border-b">
              <span
                class="inline-block px-2 py-1 rounded-full text-xs font-semibold"
                :class="getMatchColor(candidate.match)"
              >
                {{ candidate.match }}%
              </span>
            </td>
            <td class="px-4 py-2 border-b text-gray-700">{{ candidate.email }}</td>
            <td class="px-4 py-2 border-b text-gray-700">{{ candidate.experience }} yrs</td>
            <td class="px-4 py-2 border-b text-gray-700">{{ candidate.location }}</td>
            <td class="px-4 py-2 border-b text-gray-700">{{ candidate.appliedDate }}</td>
            <td class="px-4 py-2 border-b">
              <div class="flex flex-wrap gap-2">
                <span
                  v-for="(skill, i) in candidate.skills"
                  :key="i"
                  class="bg-blue-100 text-blue-700 text-xs font-medium px-2 py-1 rounded-full"
                >
                  {{ skill }}
                </span>
              </div>
            </td>
            <td class="px-4 py-2 border-b text-center">
              <button
                class="px-3 py-1 text-sm text-white bg-blue-600 hover:bg-blue-700 rounded-md transition"
                @click="openModal(candidate)"
              >
                View
              </button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <!-- Popup Modal -->
    <div
      v-if="showModal"
      class="fixed inset-0 bg-black bg-opacity-40 flex items-center justify-center z-50"
    >
      <div class="bg-white rounded-lg shadow-lg w-full max-w-3xl p-6 relative">
        <!-- Close Button -->
        <button
          class="absolute top-3 right-3 text-gray-500 hover:text-gray-700 text-xl"
          @click="closeModal"
        >
          &times;
        </button>

        <!-- Candidate Info -->
        <h2 class="text-xl font-semibold text-gray-800 mb-1">
          {{ selectedCandidate.name }}
        </h2>
        <p class="text-gray-500 mb-4">{{ selectedCandidate.email }}</p>

        <!-- Tabs -->
        <div class="flex border-b border-gray-200 mb-4">
          <button
            class="px-4 py-2 text-sm font-medium"
            :class="activeTab === 'resume' ? 'border-b-2 border-blue-600 text-blue-600' : 'text-gray-600'"
            @click="activeTab = 'resume'"
          >
            Resume
          </button>
          <button
            class="px-4 py-2 text-sm font-medium ml-4"
            :class="activeTab === 'match' ? 'border-b-2 border-blue-600 text-blue-600' : 'text-gray-600'"
            @click="activeTab = 'match'"
          >
            Match Score Details
          </button>
        </div>

        <!-- Tab Content -->
        <div v-if="activeTab === 'resume'">
          <h3 class="text-gray-700 font-semibold mb-2">Resume Overview</h3>
          <p class="text-gray-600 text-sm leading-relaxed">
            {{ selectedCandidate.resume }}
          </p>
        </div>

        <div v-else-if="activeTab === 'match'">
          <h3 class="text-gray-700 font-semibold mb-2">Match Score Details</h3>
          <ul class="list-disc list-inside text-gray-600 text-sm space-y-1">
            <li>Technical Skills Match: {{ selectedCandidate.match }}%</li>
            <li>Experience Match: {{ selectedCandidate.experienceMatch }}%</li>
            <li>Education Match: {{ selectedCandidate.educationMatch }}%</li>
            <li>Overall Fit: {{ selectedCandidate.match }}%</li>
          </ul>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from "vue";

const candidates = ref([
  {
    name: "Aditi Sharma",
    match: 92,
    email: "aditi.sharma@example.com",
    experience: 5,
    location: "Pune",
    appliedDate: "2025-10-29",
    skills: ["Python", "Data Science", "SQL"],
    resume: "Experienced data analyst with 5 years in Python and SQL projects across fintech.",
    experienceMatch: 95,
    educationMatch: 90,
  },
  {
    name: "Rahul Mehta",
    match: 85,
    email: "rahul.mehta@example.com",
    experience: 4,
    location: "Bangalore",
    appliedDate: "2025-10-27",
    skills: ["Java", "Spring Boot", "AWS"],
    resume: "Software developer with strong backend skills in Java, Spring Boot, and cloud deployment.",
    experienceMatch: 88,
    educationMatch: 82,
  },
]);

const showModal = ref(false);
const selectedCandidate = ref({});
const activeTab = ref("resume");

function getMatchColor(match) {
  if (match >= 90) return "bg-green-100 text-green-700";
  if (match >= 75) return "bg-yellow-100 text-yellow-700";
  return "bg-red-100 text-red-700";
}

function openModal(candidate) {
  selectedCandidate.value = candidate;
  activeTab.value = "resume";
  showModal.value = true;
}

function closeModal() {
  showModal.value = false;
}
</script>
