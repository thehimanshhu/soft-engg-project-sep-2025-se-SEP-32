<template>
  <TransitionRoot appear :show="isOpen" as="template">
    <Dialog as="div" @close="$emit('close')" class="relative z-50">
      <!-- Backdrop with blur -->
      <TransitionChild
        as="template"
        enter="ease-out duration-300"
        enter-from="opacity-0"
        enter-to="opacity-100"
        leave="ease-in duration-200"
        leave-from="opacity-100"
        leave-to="opacity-0"
      >
        <div class="fixed inset-0 bg-black/30 backdrop-blur-sm" />
      </TransitionChild>

      <!-- Modal container -->
      <div class="fixed inset-0 overflow-y-auto">
        <div class="flex min-h-full items-center justify-center p-4">
          <TransitionChild
            as="template"
            enter="ease-out duration-300"
            enter-from="opacity-0 scale-95"
            enter-to="opacity-100 scale-100"
            leave="ease-in duration-200"
            leave-from="opacity-100 scale-100"
            leave-to="opacity-0 scale-95"
          >
            <DialogPanel
              class="w-full max-w-lg rounded-2xl bg-white p-8 shadow-2xl dark:bg-neutral-900"
            >
              <!-- Title -->
              <DialogTitle class="text-lg font-bold text-gray-900 dark:text-white mb-6">
                Schedule AI Screening
              </DialogTitle>

              <!-- Body -->
              <div class="space-y-6">
                <!-- Min Score -->
                <div class="space-y-3">
                  <div class="flex items-center justify-between">
                    <label class="text-sm font-semibold text-gray-700 dark:text-gray-200">
                      Match Threshold
                    </label>
                    <span class="inline-flex items-center px-3 py-1 rounded-full text-xs font-bold bg-blue-100 dark:bg-blue-900/30 text-blue-600 dark:text-blue-400">
                      {{ localFilter.score }}%
                    </span>
                  </div>
                  <input
                    :value="localFilter.score"
                    @input="updateFilter('score', Number($event.target.value))"
                    type="range"
                    min="0"
                    max="100"
                    step="5"
                    class="w-full h-2 bg-gray-200 dark:bg-neutral-700 rounded-full appearance-none cursor-pointer accent-blue-500"
                  />
                  <p class="text-xs text-gray-500 dark:text-gray-400">
                    Screen candidates with {{ localFilter.score }}% or higher match
                  </p>
                </div>

                <!-- Date & Time in grid -->
                <div class="grid grid-cols-2 gap-4">
                  <!-- Date -->
                  <div class="space-y-2">
                    <label class="block text-sm font-semibold text-gray-700 dark:text-gray-200">
                      Date
                    </label>
                    <input
                      :value="localFilter.date"
                      @input="updateFilter('date', $event.target.value)"
                      type="date"
                      class="input !h-auto !rounded-lg !px-3 !py-2.5 text-sm"
                    />
                  </div>

                  <!-- Time -->
                  <div class="space-y-2">
                    <label class="block text-sm font-semibold text-gray-700 dark:text-gray-200">
                      Time
                    </label>
                    <input
                      :value="localFilter.time"
                      @input="updateFilter('time', $event.target.value)"
                      type="time"
                      class="input !h-auto !rounded-lg !px-3 !py-2.5 text-sm"
                    />
                  </div>
                </div>
              </div>

              <!-- Button group -->
              <div class="mt-8 flex gap-3 justify-end">
                <button
                  type="button"
                  class="btn-secondary !h-10"
                  @click="$emit('close')"
                >
                  Cancel
                </button>
                <button
                  type="button"
                  :disabled="!localFilter.date || !localFilter.time"
                  class="btn-primary !h-10 disabled:opacity-50 disabled:cursor-not-allowed"
                  @click="handleSchedule"
                >
                  Schedule
                </button>
              </div>
            </DialogPanel>
          </TransitionChild>
        </div>
      </div>
    </Dialog>
  </TransitionRoot>
</template>

<script>
import {
  TransitionRoot,
  TransitionChild,
  Dialog,
  DialogPanel,
  DialogTitle,
} from '@headlessui/vue';

export default {
  name: 'ScheduleAIScreeningModal',
  components: {
    TransitionRoot,
    TransitionChild,
    Dialog,
    DialogPanel,
    DialogTitle,
  },
  props: {
    isOpen: { type: Boolean, required: true },
    aiFilter: { type: Object, required: true },
  },
  emits: ['close', 'schedule'],
  data() {
    return {
      localFilter: { score: 40, date: '', time: '' },
    };
  },
  watch: {
    isOpen(newVal) {
      if (newVal) {
        this.localFilter = { ...this.aiFilter };
      }
    },
  },
  methods: {
    updateFilter(key, value) {
      this.localFilter = { ...this.localFilter, [key]: value };
    },
    handleSchedule() {
      this.$emit('schedule', this.localFilter);
    },
  },
};
</script>
