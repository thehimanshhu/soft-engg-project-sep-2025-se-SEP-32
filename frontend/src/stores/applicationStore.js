import { defineStore } from 'pinia';
import { debouncedStorage } from '@/utils/storage';

export const useApplicationStore = defineStore('applicationStore', {
  state: () => ({
    applications: debouncedStorage.getItem('applications') || [],
  }),
  getters: {
    isApplied: (state) => (jobId) => {
      return state.applications.some(app => app.job.id === jobId);
    },
    getApplications: (state) => state.applications,
  },
  actions: {
    addApplication(job) {
      if (this.isApplied(job.id)) {
        return; // Already applied
      }
      const application = {
      id: Date.now().toString(), // Unique ID
      job: {
      id: job.id,
      title: job.title,
      location: job.location,
      },
      status: 'Applied',
      appliedDate: new Date().toISOString(),
      };
      this.applications.push(application);
      debouncedStorage.setItem('applications', this.applications);
    },
    startInterview(applicationId) {
      const application = this.applications.find(app => app.id === applicationId);
      if (application && application.status === 'Applied') {
        application.status = 'Under Review';
        debouncedStorage.setItem('applications', this.applications);
      }
    },
    completeInterview(applicationId, result) {
      const application = this.applications.find(app => app.id === applicationId);
      if (application && application.status === 'Under Review') {
        application.status = result; // 'Accepted' or 'Rejected'
        debouncedStorage.setItem('applications', this.applications);
      }
    },
    removeApplication(applicationId) {
      this.applications = this.applications.filter(app => app.id !== applicationId);
      debouncedStorage.setItem('applications', this.applications);
    },
  },
});
