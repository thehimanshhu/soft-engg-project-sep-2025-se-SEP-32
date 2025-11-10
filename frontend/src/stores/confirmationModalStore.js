import { defineStore } from 'pinia'

export const useConfirmationModalStore = defineStore('confirmationModal', {
  state: () => ({
    isOpen: false,
    config: {
      title: 'Confirm action?',
      description: '',
      confirmLabel: 'Confirm',
      cancelLabel: 'Cancel',
      isDestructive: true,
      onConfirm: () => {},
      onCancel: () => {},
    },
  }),

  actions: {
    open(modalConfig) {
      this.config = {
        title: 'Confirm action?',
        description: '',
        confirmLabel: 'Confirm',
        cancelLabel: 'Cancel',
        isDestructive: true,
        onConfirm: () => {},
        onCancel: () => {},
        ...modalConfig,
      }
      this.isOpen = true
    },

    close() {
      this.isOpen = false
    },

    confirm() {
      if (this.config.onConfirm) {
        this.config.onConfirm()
      }
      this.close()
    },

    cancel() {
      if (this.config.onCancel) {
        this.config.onCancel()
      }
      this.close()
    },
  },
})
