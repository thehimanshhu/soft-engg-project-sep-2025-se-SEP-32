import { defineStore } from 'pinia';
import apiClient from '@/services/api';

export const useDashboardStore = defineStore('dashboardStore', {
  state: () => ({
    stats: {
      totalJobs: 0,
      totalApplications: 0,
      uniqueApplicants: 0,
    },
    recentApplications: [],
    loading: false,
    error: null,
  }),

  getters: {
    getStats: (state) => state.stats,
    getRecentApplications: (state) => state.recentApplications,
    isLoading: (state) => state.loading,
    getError: (state) => state.error,
  },

  actions: {
    async fetchDashboardData(forceRefresh = false) {
      this.loading = true;
      this.error = null;

      try {
        // Fetch all jobs for the HR manager with caching
        const jobs = await this.cachedFetch(
          'hr-dashboard-jobs',
          async () => {
            const jobsRes = await apiClient.get('/api/job-descriptions?mine=true');
            return jobsRes.data.job_descriptions || [];
          },
          forceRefresh
        );

        this.stats.totalJobs = jobs.length;

        // Fetch all candidates in parallel instead of sequentially
        const candidatePromises = jobs.map((job) =>
          this.cachedFetch(
            `job-candidates-${job.id}`,
            async () => {
              const res = await apiClient.get(`/api/job-posts/${job.id}/candidates`);
              return Array.isArray(res.data)
                ? res.data
                : res.data.candidates || [];
            },
            forceRefresh
          )
            .then((candidates) => ({
              jobId: job.id,
              jobTitle: job.title,
              candidates,
            }))
            .catch((err) => {
              console.error(`Failed to fetch candidates for job ${job.id}:`, err);
              return { jobId: job.id, jobTitle: job.title, candidates: [] };
            })
        );

        const jobCandidates = await Promise.all(candidatePromises);

        // Flatten and map candidates
        let allApplications = [];
        jobCandidates.forEach(({ jobTitle, candidates }) => {
          const applicationsWithJobTitle = candidates.map((candidate) => ({
            ...candidate,
            applicantName: candidate.name,
            jobTitle,
            status: candidate.status || 'Applied',
          }));
          allApplications = allApplications.concat(applicationsWithJobTitle);
        });

        // Calculate stats
        this.stats.totalApplications = allApplications.length;
        // Count unique applicants
        const uniqueApplicantIds = new Set(allApplications.map(app => app.id));
        this.stats.uniqueApplicants = uniqueApplicantIds.size;

        // Get recent applications (last 5)
        this.recentApplications = allApplications
          .sort((a, b) => new Date(b.appliedDate) - new Date(a.appliedDate))
          .slice(0, 5);
      } catch (err) {
        console.error('Error fetching dashboard data:', err);
        this.error = err.message;
      } finally {
        this.loading = false;
      }
    },

    resetDashboard() {
      this.stats = {
        totalJobs: 0,
        totalApplications: 0,
        uniqueApplicants: 0,
      };
      this.recentApplications = [];
      this.error = null;
    },
  },
});
