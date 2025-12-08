<template>
  <div
    class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3 sm:gap-4 lg:gap-6"
  >
    <div
      v-for="interview in interviews"
      :key="interview.interview_id"
      class="bg-white dark:bg-gray-800 rounded-lg sm:rounded-xl shadow-sm border border-gray-200 dark:border-gray-700 p-3 sm:p-5"
    >
      <h3
        class="text-base sm:text-lg font-medium text-gray-900 dark:text-white mb-2"
      >
        {{ interview.google_event_title || interview.applicant_name }}
      </h3>
      <p class="text-xs sm:text-sm text-gray-600 dark:text-gray-400">
        Applicant: {{ interview.applicant_name }}
      </p>

      <p class="text-xs sm:text-sm text-gray-600 dark:text-gray-400">
        Email: {{ interview.applicant_email }}
      </p>
      <p class="text-xs sm:text-sm text-gray-600 dark:text-gray-400">
        Date: {{ formatDate(interview.start_time) }}
      </p>
      <!-- <p class="text-xs sm:text-sm text-gray-600 dark:text-gray-400">
        Time: {{ formatTime(interview.start_time) }}
      </p> -->
      <p
        class="text-xs sm:text-sm font-medium mt-2"
        :class="
          interview.status === 'Done'
            ? 'text-emerald-600'
            : 'text-amber-600'
        "
      >
        Status: {{ interview.status }}
      </p>
      <div class="flex gap-2 mt-3 sm:mt-4">
        <a
          v-if="interview.meet_link"
          :href="interview.meet_link"
          target="_blank"
          rel="noopener noreferrer"
          class="flex-1 text-center px-2 sm:px-3 py-1.5 text-xs sm:text-sm border border-gray-300 dark:border-gray-600 rounded-lg text-gray-700 dark:text-gray-300 hover:bg-gray-50 dark:hover:bg-gray-700 transition-colors"
        >
          Join Meet
        </a>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: "InterviewsPanel",
  props: {
    interviews: { type: Array, required: true },
  },
  emits: ["view-interview"],
  methods: {
    formatDate(datetime) {
      if (!datetime) return "N/A";
      const date = new Date(datetime);

      const day = date.getDate().toString().padStart(2, "0");
      const monthNames = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
      const month = monthNames[date.getMonth()];
      const year = date.getFullYear();

      return `${day} ${month} ${year}`;
    },
    formatTime(datetime) {
      if (!datetime) return "N/A";
      const date = new Date(datetime);

      let hours = date.getHours();
      const minutes = date.getMinutes().toString().padStart(2, "0");

      const ampm = hours >= 12 ? "PM" : "AM";
      hours = hours % 12 || 12;

      return `${hours}:${minutes} ${ampm}`;
    },
  },
};
</script>
