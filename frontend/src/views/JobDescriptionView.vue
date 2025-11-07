<!-- src/views/JobDescriptionView.vue -->
<template>
  <div class="bg-background-light dark:bg-background-dark min-h-screen">
    <div class="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 pt-10 pb-20">

      <h1 class="text-3xl font-bold text-gray-900 dark:text-white mb-2">Job Description</h1>
      <p class="text-gray-600 dark:text-gray-400 mb-8">
        Here is the job description generated based on your requirements.
      </p>

      <!-- Description Card -->
      <div class="bg-white dark:bg-gray-800 rounded-lg shadow-md p-8 border border-gray-200 dark:border-gray-700">
        <pre class="whitespace-pre-wrap text-sm text-gray-700 dark:text-gray-300 font-sans leading-relaxed">{{ description }}</pre>
      </div>

      <!-- Action Buttons -->
      <div class="mt-12 flex justify-between items-center">
        <button @click="$router.go(-1)"
          class="px-5 py-2 border border-gray-300 dark:border-gray-600 rounded-lg text-gray-700 dark:text-gray-300 bg-white dark:bg-gray-800 hover:bg-gray-50 dark:hover:bg-gray-700 transition-colors">
          Back
        </button>

        <div class="flex gap-3">
          <button @click="edit"
            class="px-5 py-2 border border-gray-300 dark:border-gray-600 rounded-lg text-gray-700 dark:text-gray-300 bg-white dark:bg-gray-800 hover:bg-gray-50 dark:hover:bg-gray-700 transition-colors">
            Edit
          </button>
          <button @click="publish"
            class="btn-primary">
            Publish
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'JobDescriptionView',
  data() {
    return {
      description: '',
    };
  },
  created() {
    const encoded = this.$route.query.desc;
    if (encoded) {
      try {
        this.description = decodeURIComponent(escape(atob(encoded)));
      } catch (e) {
        this.description = 'Error loading description.';
      }
    } else {
      this.description = 'No description generated.';
    }
  },
  methods: {
    edit() {
      this.$router.push('/jobs/create');
    },
    publish() {
      alert('Job published successfully!');
      this.$router.push('/explore');
    },
  },
};
</script>

<style scoped>
pre {
  font-family: inherit;
}
</style>