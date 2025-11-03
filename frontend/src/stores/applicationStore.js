import { defineStore } from 'pinia';

export const useApplicationStore = defineStore('applicationStore', {
  state: () => ({
    applications: JSON.parse(localStorage.getItem('applications')) || [],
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
      localStorage.setItem('applications', JSON.stringify(this.applications));
    },
    startInterview(applicationId) {
      const application = this.applications.find(app => app.id === applicationId);
      if (application && application.status === 'Applied') {
        application.status = 'Under Review';
        localStorage.setItem('applications', JSON.stringify(this.applications));
      }
    },
    completeInterview(applicationId, result) {
      const application = this.applications.find(app => app.id === applicationId);
      if (application && application.status === 'Under Review') {
        application.status = result; // 'Accepted' or 'Rejected'
        localStorage.setItem('applications', JSON.stringify(this.applications));
      }
    },
    removeApplication(applicationId) {
      this.applications = this.applications.filter(app => app.id !== applicationId);
      localStorage.setItem('applications', JSON.stringify(this.applications));
    },
  },
});
