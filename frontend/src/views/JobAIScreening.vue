<template>
  <div class="p-4 bg-gray-50 rounded-xl border border-gray-200">
    <h3 class="font-semibold text-gray-800 mb-4">AI Screening</h3>

    <!-- Table -->
    <div class="overflow-x-auto">
      <table class="min-w-full border-collapse bg-white shadow-sm rounded-lg overflow-hidden">
        <thead class="bg-gray-100 text-gray-700">
          <tr>
            <th class="px-4 py-2 text-left text-sm font-medium border-b">Candidate</th>
            <th class="px-4 py-2 text-left text-sm font-medium border-b">Match %</th>
            <th class="px-4 py-2 text-left text-sm font-medium border-b">AI Comments</th>
            <th class="px-4 py-2 text-center text-sm font-medium border-b">Action</th>
          </tr>
        </thead>
        <tbody>
          <tr
            v-for="(screening, index) in screenings"
            :key="index"
            class="hover:bg-gray-50 transition"
          >
            <td class="px-4 py-2 border-b font-medium text-gray-800">{{ screening.name }}</td>
            <td class="px-4 py-2 border-b">
              <span
                class="inline-block px-2 py-1 rounded-full text-xs font-semibold"
                :class="getMatchColor(screening.match)"
              >
                {{ screening.match }}%
              </span>
            </td>
            <td class="px-4 py-2 border-b text-gray-700 truncate max-w-xs">
              {{ screening.comment }}
            </td>
            <td class="px-4 py-2 border-b text-center">
              <button
                class="px-3 py-1 text-sm text-white bg-blue-600 hover:bg-blue-700 rounded-md transition"
                @click="openDetails(screening)"
              >
                Details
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
      <div class="bg-white rounded-lg shadow-lg w-full max-w-3xl p-6 relative max-h-[80vh] overflow-y-auto">
        <!-- Close Button -->
        <button
          class="absolute top-3 right-3 text-gray-500 hover:text-gray-700 text-xl"
          @click="closeModal"
        >
          &times;
        </button>

        <!-- Header -->
        <h2 class="text-xl font-semibold text-gray-800 mb-1">
          {{ selectedScreening.name }}
        </h2>
        <p class="text-gray-500 mb-4">Match Score: {{ selectedScreening.match }}%</p>

        <!-- Tabs -->
        <div class="flex border-b border-gray-200 mb-4">
          <button
            class="px-4 py-2 text-sm font-medium"
            :class="activeTab === 'conversation' ? 'border-b-2 border-blue-600 text-blue-600' : 'text-gray-600'"
            @click="activeTab = 'conversation'"
          >
            Screening Conversation
          </button>
          <button
            class="px-4 py-2 text-sm font-medium ml-4"
            :class="activeTab === 'skills' ? 'border-b-2 border-blue-600 text-blue-600' : 'text-gray-600'"
            @click="activeTab = 'skills'"
          >
            Skills Breakdown
          </button>
        </div>

        <!-- Tab Content -->
        <!-- Conversation Tab -->
        <div v-if="activeTab === 'conversation'">
          <div class="bg-gray-50 p-3 rounded-lg border border-gray-200 space-y-2 text-sm text-gray-700">
            <div v-for="(msg, i) in selectedScreening.conversation" :key="i">
              <p><span class="font-semibold text-blue-700">AI:</span> {{ msg.ai }}</p>
              <p><span class="font-semibold text-green-700">Candidate:</span> {{ msg.candidate }}</p>
              <hr class="my-2 border-gray-200" v-if="i < selectedScreening.conversation.length - 1" />
            </div>
          </div>
        </div>

        <!-- Skills Breakdown Tab -->
        <div v-else-if="activeTab === 'skills'">
          <div class="space-y-4">
            <div
              v-for="(value, skill) in selectedScreening.skills"
              :key="skill"
              class="flex items-center justify-between"
            >
              <span class="font-medium text-gray-700 w-32">{{ skill }}</span>
              <div class="w-full bg-gray-200 h-3 rounded-full mx-2">
                <div
                  class="h-3 bg-blue-600 rounded-full"
                  :style="{ width: value + '%' }"
                ></div>
              </div>
              <span class="text-sm text-gray-600">{{ value }}%</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from "vue";

const screenings = ref([
  {
    name: "Aditi Sharma",
    match: 92,
    comment: "Strong in Python and SQL, needs slight improvement in ML fundamentals.",
    conversation: [
      {
        ai: "Tell me about your experience with Python.",
        candidate: "I’ve used Python for 5 years in data analytics and automation.",
      },
      {
        ai: "How comfortable are you with SQL joins?",
        candidate: "Very comfortable — I use them daily for complex reports.",
      },
    ],
    skills: {
      Python: 95,
      SQL: 90,
      "Data Science": 88,
      ML: 76,
    },
  },
  {
    name: "Rahul Mehta",
    match: 81,
    comment: "Good backend knowledge, AI concepts need more clarity.",
    conversation: [
      {
        ai: "Describe your experience with Java and AI integrations.",
        candidate: "I’ve built microservices in Java but limited AI exposure.",
      },
      {
        ai: "How do you evaluate a model’s performance?",
        candidate: "Mainly accuracy and precision metrics so far.",
      },
    ],
    skills: {
      Java: 88,
      "Spring Boot": 85,
      "Machine Learning": 65,
      "Data Handling": 78,
    },
  },
]);

const showModal = ref(false);
const selectedScreening = ref({});
const activeTab = ref("conversation");

function openDetails(screening) {
  selectedScreening.value = screening;
  activeTab.value = "conversation";
  showModal.value = true;
}

function closeModal() {
  showModal.value = false;
}

function getMatchColor(match) {
  if (match >= 90) return "bg-green-100 text-green-700";
  if (match >= 75) return "bg-yellow-100 text-yellow-700";
  return "bg-red-100 text-red-700";
}
</script>
