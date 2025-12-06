import { defineStore } from 'pinia';
import { debouncedStorage } from '@/utils/storage';
import apiClient from '@/services/api';

export const useApplicationStore = defineStore('applicationStore', {
  state: () => ({
    applications: debouncedStorage.getItem('applications') || [],
    isLoading: false,
  }),
  getters: {
    isApplied: (state) => (jobId) => {
      return state.applications.some(app => app.job.id === jobId);
    },
    getApplications: (state) => state.applications,
  },
  actions: {
    async fetchApplications(forceRefresh = false) {
      this.isLoading = true;
      try {
        const data = await this.cachedFetch(
          'user-applications',
          async () => {
            const response = await apiClient.get('/applicant/applications');
            return response.data.applications.map((app) => ({
              id: app.application_id,
              job: {
                id: app.job_id,
                title: app.job_title,
                location: app.job_location,
              },
              status: app.status,
              appliedDate: new Date(app.applied_on).toLocaleDateString(),
              match: app.ai_score !== null && app.ai_score !== undefined ? (Math.round(app.ai_score * 100) / 100) : null,
              test_details: app.test_details
            }));
          },
          forceRefresh
        );
        this.applications = data;
        debouncedStorage.setItem('applications', data);
      } catch (error) {
        console.error('Failed to fetch applications:', error);
      } finally {
        this.isLoading = false;
      }
    },
    
    addApplication(job) {
      if (this.isApplied(job.id)) {
        return;
      }
      const application = {
        id: Date.now().toString(),
        job: {
          id: job.id,
          title: job.title,
          location: job.location,
        },
        status: 'Applied',
        appliedDate: new Date().toLocaleDateString(),
      };
      this.applications.push(application);
      debouncedStorage.setItem('applications', this.applications);
    },

    completeInterview(applicationId, result) {
      const application = this.applications.find(app => app.id === applicationId);
      if (application && application.status === 'Under Review') {
        application.status = result;
        debouncedStorage.setItem('applications', this.applications);
      }
    },
    
    removeApplication(applicationId) {
      this.applications = this.applications.filter(app => app.id !== applicationId);
      debouncedStorage.setItem('applications', this.applications);
    },
  },
});
