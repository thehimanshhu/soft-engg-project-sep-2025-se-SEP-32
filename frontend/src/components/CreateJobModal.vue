<template>
  <div
    v-if="show"
    @click.self="$emit('close')"
    class="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50"
    role="dialog"
    aria-modal="true"
  >
    <div
      @click.stop
      class="bg-gray-50 dark:bg-gray-900 rounded-lg border border-gray-200 dark:border-gray-700 max-w-2xl w-full mx-4 max-h-[90vh] overflow-y-auto"
    >
      <div class="p-6">
        <h2 class="text-2xl font-bold text-gray-900 dark:text-white mb-4">
          Create New Job Posting
        </h2>

        <!-- Step 1: Job Details -->
        <div v-if="step === 1">
          <form @submit.prevent="$emit('generate-description', newJob)">
            <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <label for="jobTitle" class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">Job Title</label>
                <input
                id="jobTitle"
                :value="newJob.title"
                @input="$emit('update:newJob', { ...newJob, title: $event.target.value })"
                type="text"
                required
                placeholder="e.g. Software Engineer"
                  :class="['input', errors.title ? 'border-red-500' : '']"
                  />
                <p v-if="errors.title" class="text-red-500 text-sm mt-1">{{ errors.title }}</p>
              </div>
              <div>
                <label for="level" class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">Level</label>
                <input
                  id="level"
                  :value="newJob.level"
                  @input="$emit('update:newJob', { ...newJob, level: $event.target.value })"
                  type="text"
                  required
                  placeholder="e.g. Senior, Junior"
                  :class="['input', errors.level ? 'border-red-500' : '']"
                />
                <p v-if="errors.level" class="text-red-500 text-sm mt-1">{{ errors.level }}</p>
              </div>
              <div>
                <label for="department" class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">Department</label>
                <input
                  id="department"
                  :value="newJob.department"
                  @input="$emit('update:newJob', { ...newJob, department: $event.target.value })"
                  type="text"
                  required
                  placeholder="e.g. Engineering"
                  :class="['input', errors.department ? 'border-red-500' : '']"
                />
                <p v-if="errors.department" class="text-red-500 text-sm mt-1">{{ errors.department }}</p>
              </div>
              <div>
                <label for="location" class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">Location</label>
                <input
                  id="location"
                  :value="newJob.location"
                  @input="$emit('update:newJob', { ...newJob, location: $event.target.value })"
                  type="text"
                  required
                  placeholder="e.g. New York, NY"
                  :class="['input', errors.location ? 'border-red-500' : '']"
                />
                <p v-if="errors.location" class="text-red-500 text-sm mt-1">{{ errors.location }}</p>
              </div>
            </div>
            <div class="flex justify-end gap-4 mt-6">
              <button type="button" @click="$emit('close')" class="btn-secondary">Cancel</button>
              <button type="submit" class="btn-primary">Generate Description</button>
            </div>
          </form>
        </div>

        <!-- Step 2: Generation -->
        <div v-if="step === 2" class="text-center py-8">
          <svg class="w-8 h-8 mx-auto mb-4 animate-spin opacity-30" viewBox="0 0 1000 1000" xmlns="http://www.w3.org/2000/svg" fill="none">
            <path fill="black" fill-rule="evenodd" d="M68.692 334.16c-91.59 91.589-91.59 240.085 0 331.674L334.16 931.302c91.589 91.588 240.085 91.588 331.674-.001l265.468-265.467c91.588-91.59 91.588-240.085-.001-331.674L665.834 68.692c-91.59-91.59-240.085-91.59-331.674 0L68.692 334.16Zm431.302 330.06c90.694 0 164.216-73.522 164.216-164.216s-73.522-164.216-164.216-164.216-164.216 73.522-164.216 164.216S409.3 664.22 499.994 664.22Z" clip-rule="evenodd" />
          </svg>
          <p class="text-gray-600 dark:text-gray-400">Generating your job description...</p>
        </div>

        <!-- Step 3: Review and Publish -->
        <div v-if="step === 3">
          <div class="mb-4">
            <label class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">Generated Job Description</label>
            <textarea
            :value="generatedDescription"
            @input="$emit('update:generatedDescription', $event.target.value)"
              class="w-full h-64 px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-md focus:outline-none focus:ring-2 focus:ring-primary focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-white resize-none"
                ></textarea>
          </div>
          <div class="flex justify-between items-center">
            <button @click="$emit('back-to-step1')" class="btn-secondary">Back</button>
            <div class="flex gap-4">
              <button @click="$emit('save-draft')" class="btn-secondary">Save Draft</button>
              <button @click="$emit('publish-job')" class="btn-primary">Publish Job</button>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'CreateJobModal',
  props: {
    show: {
      type: Boolean,
      default: false,
    },
    step: {
      type: Number,
      default: 1,
    },
    newJob: {
      type: Object,
      required: true,
    },
    generatedDescription: {
      type: String,
      default: '',
    },
    errors: {
      type: Object,
      default: () => ({}),
    },
  },
  emits: ['close', 'generate-description', 'back-to-step1', 'save-draft', 'publish-job', 'update:newJob', 'update:generatedDescription'],
};
</script>
