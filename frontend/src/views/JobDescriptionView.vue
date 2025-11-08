<template>
  <div class="bg-background-light dark:bg-background-dark min-h-screen">
    <div class="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 pt-6 pb-20">
      <!-- Back Button -->
      <button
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
        Back
      </button>

      <!-- Header -->
      <div class="mb-8">
        <h1
          class="text-3xl font-bold text-gray-900 dark:text-white mb-2 heading-1"
        >
          Job Description
        </h1>
        <p class="text-gray-600 dark:text-gray-400">
          {{
            isEditing
              ? 'Edit your job description'
              : 'Review and publish your job description'
          }}
        </p>
      </div>

      <!-- Error State -->
      <div
        v-if="hasError"
        class="bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 rounded-lg p-4 mb-6 flex items-start gap-3"
      >
        <svg
          class="w-5 h-5 text-red-600 dark:text-red-400 flex-shrink-0 mt-0.5"
          fill="none"
          stroke="currentColor"
          viewBox="0 0 24 24"
        >
          <path
            stroke-linecap="round"
            stroke-linejoin="round"
            stroke-width="2"
            d="M12 9v2m0 4v2m0-10a8 8 0 100 16 8 8 0 000-16z"
          ></path>
        </svg>
        <div>
          <h3 class="font-semibold text-red-800 dark:text-red-200">Error</h3>
          <p class="text-sm text-red-700 dark:text-red-300">
            {{ errorMessage }}
          </p>
        </div>
      </div>

      <!-- Loading State -->
      <div v-if="loading" class="flex items-center justify-center py-12">
        <div class="flex flex-col items-center gap-3">
          <div
            class="animate-spin rounded-full h-8 w-8 border-b-2 border-primary"
          ></div>
          <p class="text-gray-600 dark:text-gray-400">Loading description...</p>
        </div>
      </div>

      <!-- Description Card -->
      <template v-else>
        <div class="card mb-8 flex flex-col">
          <div class="mb-4 flex items-center justify-between">
            <h2 class="text-lg font-semibold text-gray-900 dark:text-white">
              {{ isEditing ? 'Edit Description' : 'Generated Description' }}
            </h2>
            <button
              v-if="!isEditing"
              @click="copyToClipboard"
              class="flex items-center gap-2 px-3 py-1.5 rounded text-sm font-medium text-gray-600 dark:text-gray-400 hover:bg-gray-200 dark:hover:bg-gray-600 transition-colors"
              :title="copyButtonTitle"
            >
              <svg
                v-if="!copied"
                class="w-4 h-4"
                fill="none"
                stroke="currentColor"
                viewBox="0 0 24 24"
              >
                <path
                  stroke-linecap="round"
                  stroke-linejoin="round"
                  stroke-width="2"
                  d="M8 16H6a2 2 0 01-2-2V6a2 2 0 012-2h8a2 2 0 012 2v2m-6 12h8a2 2 0 002-2v-8a2 2 0 00-2-2h-8a2 2 0 00-2 2v8a2 2 0 002 2z"
                ></path>
              </svg>
              <svg
                v-else
                class="w-4 h-4 text-green-600"
                fill="currentColor"
                viewBox="0 0 20 20"
              >
                <path
                  fill-rule="evenodd"
                  d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z"
                  clip-rule="evenodd"
                ></path>
              </svg>
              {{ copied ? 'Copied!' : 'Copy' }}
            </button>
          </div>

          <!-- View Mode -->
          <div
            v-if="!isEditing"
            class="overflow-y-auto flex-1"
            style="max-height: 500px"
          >
            <pre
              class="text-sm text-gray-700 dark:text-gray-300 font-sans leading-relaxed whitespace-pre-wrap"
              >{{ description }}</pre
            >
          </div>

          <!-- Edit Mode -->
          <textarea
            v-else
            v-model="descriptionEdit"
            class="input w-full resize-none flex-1 p-4 font-mono text-sm outline-none border-none rounded-none bg-transparent border-transparent"
            style="min-height: 500px"
            placeholder="Enter your job description..."
          ></textarea>
        </div>

        <!-- Action Buttons -->
        <div
          class="flex flex-col sm:flex-row gap-3 justify-start items-start sm:items-center"
        >
          <div class="flex gap-3 w-full sm:w-auto">
            <template v-if="!isEditing">
              <button
                @click="toggleEdit"
                class="btn-secondary flex-1 sm:flex-none"
              >
                Edit
              </button>
              <button
                @click="publishDescription"
                :disabled="publishing"
                class="btn-primary flex-1 sm:flex-none flex items-center justify-center gap-2 disabled:opacity-70 disabled:cursor-not-allowed"
              >
                <svg
                  v-if="publishing"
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
                <span>{{ publishing ? 'Publishing...' : 'Publish' }}</span>
              </button>
            </template>

            <template v-else>
              <button
                @click="cancelEdit"
                class="btn-secondary flex-1 sm:flex-none"
              >
                Cancel
              </button>
              <button @click="saveEdit" class="btn-primary flex-1 sm:flex-none">
                Save Changes
              </button>
            </template>
          </div>
        </div>

        <!-- Success Message -->
        <Transition name="slide-fade">
          <div
            v-if="showSuccess"
            class="fixed bottom-4 right-4 bg-green-50 dark:bg-green-900/20 border border-green-200 dark:border-green-800 rounded-lg p-4 shadow-lg flex items-center gap-3"
          >
            <svg
              class="w-5 h-5 text-green-600 dark:text-green-400 flex-shrink-0"
              fill="currentColor"
              viewBox="0 0 20 20"
            >
              <path
                fill-rule="evenodd"
                d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z"
                clip-rule="evenodd"
              ></path>
            </svg>
            <span class="text-green-800 dark:text-green-200"
              >Job published successfully!</span
            >
          </div>
        </Transition>
      </template>
    </div>
  </div>
</template>

<script>
export default {
  name: 'JobDescriptionView',
  data() {
    return {
      description: '',
      descriptionEdit: '',
      loading: true,
      publishing: false,
      hasError: false,
      errorMessage: '',
      copied: false,
      showSuccess: false,
      isEditing: false,
    };
  },
  computed: {
    copyButtonTitle() {
      return this.copied ? 'Copied to clipboard' : 'Copy to clipboard';
    },
  },
  created() {
    this.loadDescription();
  },
  methods: {
    loadDescription() {
      this.loading = true;
      this.hasError = false;

      try {
        const encoded = this.$route.query.desc;
        if (encoded) {
          try {
            this.description = decodeURIComponent(escape(atob(encoded)));
            this.descriptionEdit = this.description;
          } catch (e) {
            this.setError(
              'Failed to decode job description. Please try again.'
            );
          }
        } else {
          this.setError(
            'No job description found. Please generate one from the create job page.'
          );
        }
      } catch (e) {
        this.setError('An unexpected error occurred.');
      } finally {
        this.loading = false;
      }
    },

    setError(message) {
      this.hasError = true;
      this.errorMessage = message;
    },

    async copyToClipboard() {
      try {
        await navigator.clipboard.writeText(this.description);
        this.copied = true;
        setTimeout(() => {
          this.copied = false;
        }, 2000);
      } catch (error) {
        console.error('Failed to copy to clipboard:', error);
        const textArea = document.createElement('textarea');
        textArea.value = this.description;
        textArea.style.position = 'fixed';
        textArea.style.left = '-999999px';
        textArea.style.top = '-999999px';
        document.body.appendChild(textArea);
        textArea.focus();
        textArea.select();
        try {
          document.execCommand('copy');
          this.copied = true;
          setTimeout(() => {
            this.copied = false;
          }, 2000);
        } catch (err) {
          console.error('Fallback copy failed:', err);
        }
        document.body.removeChild(textArea);
      }
    },

    goBack() {
      if (this.isEditing) {
        this.cancelEdit();
      } else {
        this.$router.go(-1);
      }
    },

    toggleEdit() {
      this.isEditing = true;
      this.descriptionEdit = this.description;
    },

    cancelEdit() {
      this.isEditing = false;
      this.descriptionEdit = this.description;
    },

    saveEdit() {
      this.description = this.descriptionEdit;
      this.isEditing = false;
    },

    async publishDescription() {
      this.publishing = true;
      try {
        await new Promise((resolve) => setTimeout(resolve, 1500));

        this.showSuccess = true;
        setTimeout(() => {
          this.showSuccess = false;
          this.$router.push('/jobs');
        }, 1500);
      } catch (error) {
        console.error('Failed to publish:', error);
        this.setError('Failed to publish job description. Please try again.');
      } finally {
        this.publishing = false;
      }
    },
  },
};
</script>

<style scoped>
.slide-fade-enter-active,
.slide-fade-leave-active {
  transition: all 0.3s ease;
}

.slide-fade-enter-from {
  transform: translateX(10px);
  opacity: 0;
}

.slide-fade-leave-to {
  transform: translateX(10px);
  opacity: 0;
}
</style>
