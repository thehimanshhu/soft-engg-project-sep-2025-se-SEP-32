import { defineStore } from 'pinia';

export const useApplicationStore = defineStore('applicationStore', {
  state: () => ({
    applications: [],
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
          company: job.company,
          location: job.location,
        },
        status: 'Pending',
        appliedDate: new Date().toISOString(),
      };
      this.applications.push(application);

      // Simulate status progression
      setTimeout(() => {
        application.status = 'Under Review';
      }, 5000);

      setTimeout(() => {
        application.status = Math.random() > 0.5 ? 'Accepted' : 'Rejected';
      }, 10000);
    },
  },
});
