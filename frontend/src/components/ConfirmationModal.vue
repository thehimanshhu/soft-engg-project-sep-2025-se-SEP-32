<template>
  <TransitionRoot appear :show="open" as="template">
    <Dialog as="div" class="relative z-50" @close="handleClose">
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
              class="w-full max-w-sm rounded-3xl bg-white p-6 shadow-lg dark:bg-neutral-900"
            >
              <!-- Title -->
              <DialogTitle
                class="text-base font-semibold text-gray-900 dark:text-white"
              >
                {{ title }}
              </DialogTitle>

              <!-- Description -->
              <p
                class="mt-3 text-sm text-gray-600 dark:text-gray-400 leading-relaxed"
              >
                {{ description }}
              </p>

              <!-- Button group -->
              <div class="mt-6 flex gap-3 justify-end">
                <button
                  type="button"
                  class="inline-flex items-center px-4 py-2 text-sm font-medium text-gray-700 dark:text-gray-300 bg-gray-100 dark:bg-neutral-800 rounded-full hover:bg-gray-200 dark:hover:bg-neutral-700 transition-colors duration-150 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-gray-300 dark:focus:ring-offset-neutral-900"
                  @click="handleCancel"
                >
                  {{ cancelLabel }}
                </button>
                <button
                  type="button"
                  :class="[
                    'inline-flex items-center px-4 py-2 text-sm font-medium text-white rounded-full transition-colors duration-150 focus:outline-none focus:ring-2 focus:ring-offset-2',
                    isDestructive
                      ? 'bg-red-500 hover:bg-red-600 focus:ring-red-400'
                      : 'bg-blue-500 hover:bg-blue-600 focus:ring-blue-400',
                    isDestructive
                      ? 'dark:focus:ring-offset-neutral-900'
                      : 'dark:focus:ring-offset-neutral-900',
                  ]"
                  @click="handleConfirm"
                >
                  {{ confirmLabel }}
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
  Dialog,
  DialogPanel,
  DialogTitle,
  TransitionRoot,
  TransitionChild,
} from '@headlessui/vue';

export default {
  name: 'ConfirmationModal',
  components: {
    Dialog,
    DialogPanel,
    DialogTitle,
    TransitionRoot,
    TransitionChild,
  },
  props: {
    open: {
      type: Boolean,
      required: true,
    },
    title: {
      type: String,
      default: 'Confirm action?',
    },
    description: {
      type: String,
      required: true,
    },
    confirmLabel: {
      type: String,
      default: 'Confirm',
    },
    cancelLabel: {
      type: String,
      default: 'Cancel',
    },
    isDestructive: {
      type: Boolean,
      default: true,
    },
    onConfirm: {
      type: Function,
      required: true,
    },
    onCancel: {
      type: Function,
      required: true,
    },
  },
  methods: {
    handleConfirm() {
      this.onConfirm();
      this.$emit('update:open', false);
    },
    handleCancel() {
      this.onCancel();
      this.$emit('update:open', false);
    },
    handleClose() {
      this.onCancel();
      this.$emit('update:open', false);
    },
  },
};
</script>
