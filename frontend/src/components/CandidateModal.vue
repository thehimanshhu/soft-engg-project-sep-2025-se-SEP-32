<template>
  <div
    class="fixed inset-0 bg-black bg-opacity-50 z-50 flex items-center justify-center p-4"
  >
    <div
      class="bg-white dark:bg-gray-800 rounded-xl shadow-2xl max-w-4xl w-full max-h-[90vh] overflow-y-auto"
    >
      <div
        class="sticky top-0 bg-white dark:bg-gray-800 p-6 border-b border-gray-200 dark:border-gray-700 flex items-center justify-between"
      >
        <div class="flex items-center space-x-4">
          <button
            @click="$emit('close')"
            class="flex items-center text-gray-600 dark:text-gray-400 hover:text-gray-800 dark:hover:text-gray-200 transition-colors"
          >
            <svg
              class="w-5 h-5 mr-1"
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
            <span class="text-sm">Back</span>
          </button>
          <div>
            <h2 class="text-2xl font-semibold text-gray-900 dark:text-white">
              {{ candidate.name }}
            </h2>
            <p class="text-sm text-gray-600 dark:text-gray-400">
              Match Score:
              <span class="text-primary font-medium">{{ candidate.match }}%</span>
            </p>
          </div>
        </div>
        <button
          @click="$emit('close')"
          class="text-gray-400 hover:text-gray-600 dark:text-gray-400 dark:hover:text-gray-200"
        >
          <svg
            class="w-6 h-6"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
          >
            <path
              stroke-linecap="round"
              stroke-linejoin="round"
              stroke-width="2"
              d="M6 18L18 6M6 6l12 12"
            />
          </svg>
        </button>
      </div>
      <div class="p-6">
        <!-- Resume Section -->
        <div class="mb-6">
          <h4 class="text-xl font-semibold text-gray-900 dark:text-white mb-4">
            Resume
          </h4>
          <div
            class="bg-gray-50 dark:bg-gray-900 rounded-lg p-4 border border-gray-200 dark:border-gray-700"
          >
            <!-- Summary -->
            <div class="mb-6">
              <h5 class="font-semibold text-gray-900 dark:text-white mb-2">
                Professional Summary
              </h5>
              <p class="text-gray-700 dark:text-gray-300">
                {{ candidateInfo.summary }}
              </p>
            </div>

            <!-- Experience -->
            <div class="mb-6">
              <h5 class="font-semibold text-gray-900 dark:text-white mb-3">
                Experience
              </h5>
              <div class="space-y-4">
                <div
                  v-for="exp in candidateInfo.experience"
                  :key="exp.position + exp.company"
                  class="border-l-2 border-primary pl-4"
                >
                  <h6 class="font-medium text-gray-900 dark:text-white">
                    {{ exp.position }}
                  </h6>
                  <p class="text-sm text-gray-600 dark:text-gray-400 mb-1">
                    {{ exp.company }} • {{ exp.period }}
                  </p>
                  <p class="text-gray-700 dark:text-gray-300 mb-2">
                    {{ exp.description }}
                  </p>
                  <div class="flex flex-wrap gap-1">
                    <span
                      v-for="tech in exp.technologies"
                      :key="tech"
                      class="px-2 py-1 text-xs bg-gray-200 dark:bg-gray-700 text-gray-700 dark:text-gray-300 rounded"
                    >
                      {{ tech }}
                    </span>
                  </div>
                </div>
              </div>
            </div>

            <!-- Skills -->
            <div class="mb-6">
              <h5 class="font-semibold text-gray-900 dark:text-white mb-3">
                Skills
              </h5>
              <div class="space-y-3">
                <div
                  v-for="skillGroup in candidateInfo.skills"
                  :key="skillGroup.category"
                >
                  <h6 class="font-medium text-gray-900 dark:text-white mb-2">
                    {{ skillGroup.category }}
                  </h6>
                  <div class="flex flex-wrap gap-1">
                    <span
                      v-for="item in skillGroup.items"
                      :key="item"
                      class="px-2 py-1 text-xs bg-primary/10 text-primary rounded"
                    >
                      {{ item }}
                    </span>
                  </div>
                </div>
              </div>
            </div>

            <!-- Education -->
            <div class="mb-6">
              <h5 class="font-semibold text-gray-900 dark:text-white mb-3">
                Education
              </h5>
              <div class="space-y-2">
                <div
                  v-for="edu in candidateInfo.education"
                  :key="edu.degree + edu.institution"
                >
                  <p class="font-medium text-gray-900 dark:text-white">
                    {{ edu.degree }}
                  </p>
                  <p class="text-sm text-gray-600 dark:text-gray-400">
                    {{ edu.institution }} • {{ edu.year }}
                  </p>
                </div>
              </div>
            </div>

            <!-- Certifications -->
            <div>
              <h5 class="font-semibold text-gray-900 dark:text-white mb-3">
                Certifications
              </h5>
              <ul class="list-disc list-inside text-gray-700 dark:text-gray-300 space-y-1">
                <li v-for="cert in candidateInfo.certifications" :key="cert">
                  {{ cert }}
                </li>
              </ul>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'CandidateModal',
  props: {
    candidate: { type: Object, required: true },
    candidateInfo: { type: Object, required: true },
  },
  emits: ['close'],
};
</script>
