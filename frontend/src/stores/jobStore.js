import { defineStore } from 'pinia';
import apiClient from '@/services/api';

export const useJobStore = defineStore('jobStore', {
  state: () => ({
    jobs: [],
    isLoading: false,
  }),
  getters: {
    getJobs: (state) => state.jobs,
    getJobById: (state) => (jobId) => {
      return state.jobs.find(job => job.id === jobId);
    },
  },
  actions: {
    async fetchJobs(forceRefresh = false) {
      this.isLoading = true;
      try {
        const data = await this.cachedFetch(
          'all-jobs',
          async () => {
            const response = await apiClient.get('/api/job-descriptions');
            return response.data.job_descriptions.map(job => ({
              id: job.id,
              title: job.title,
              description: job.description,
              location: job.location,
              jobType: job.employment_type,
              status: job.status,
              salary: job.salary_range,
              generated_jd: job.generated_jd,
              created_at: job.created_at,
            }));
          },
          forceRefresh
        );
        this.jobs = data;
      } catch (error) {
        console.error('Failed to fetch jobs:', error);
      } finally {
        this.isLoading = false;
      }
    },

    async fetchJobById(jobId, forceRefresh = false) {
      try {
        const data = await this.cachedFetch(
          `job-${jobId}`,
          async () => {
            const response = await apiClient.get(`/api/job-descriptions/${jobId}`);
            const job = response.data.job_description;
            return {
              id: job.id,
              title: job.title,
              description: job.description,
              location: job.location,
              jobType: job.employment_type,
              status: job.status,
              salary: job.salary_range,
              generated_jd: job.generated_jd,
              created_at: job.created_at,
            };
          },
          forceRefresh
        );
        return data;
      } catch (error) {
        console.error('Failed to fetch job:', error);
        throw error;
      }
    },

    invalidateCache(jobId = null) {
      if (jobId) {
        this.invalidateCache(`job-${jobId}`);
      } else {
        this.invalidateCache();
      }
    },
  },
});
