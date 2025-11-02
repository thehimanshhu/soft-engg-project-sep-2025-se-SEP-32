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
      status: 'Pending',
      appliedDate: new Date().toISOString(),
      };
      this.applications.push(application);
      localStorage.setItem('applications', JSON.stringify(this.applications));

      // Simulate status progression
      setTimeout(() => {
        application.status = 'Under Review';
        localStorage.setItem('applications', JSON.stringify(this.applications));
      }, 5000);

      setTimeout(() => {
        application.status = Math.random() > 0.5 ? 'Accepted' : 'Rejected';
        localStorage.setItem('applications', JSON.stringify(this.applications));
      }, 10000);
    },
    removeApplication(applicationId) {
      this.applications = this.applications.filter(app => app.id !== applicationId);
      localStorage.setItem('applications', JSON.stringify(this.applications));
    },
  },
});
