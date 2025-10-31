import { defineStore } from 'pinia';

export const useApplicationStore = defineStore('applicationStore', {
  state: () => ({
    applications: JSON.parse(localStorage.getItem('applications')) || [
      {
        id: '1',
        job: {
          id: 1,
          title: 'Frontend Developer',
          company: 'Infosys',
          location: 'Bangalore, Karnataka',
        },
        status: 'Under Review',
        appliedDate: '2024-01-15T10:00:00.000Z',
      },
      {
        id: '2',
        job: {
          id: 2,
          title: 'Backend Engineer',
          company: 'TCS',
          location: 'Mumbai, Maharashtra',
        },
        status: 'Pending',
        appliedDate: '2024-01-14T09:30:00.000Z',
      },
      {
        id: '3',
        job: {
          id: 3,
          title: 'Full Stack Developer',
          company: 'Wipro',
          location: 'Pune, Maharashtra',
        },
        status: 'Accepted',
        appliedDate: '2024-01-13T14:20:00.000Z',
      },
      {
        id: '4',
        job: {
          id: 4,
          title: 'UI/UX Designer',
          company: 'HCL Technologies',
          location: 'Noida, Uttar Pradesh',
        },
        status: 'Rejected',
        appliedDate: '2024-01-12T11:15:00.000Z',
      },
      {
        id: '5',
        job: {
          id: 5,
          title: 'DevOps Engineer',
          company: 'Tech Mahindra',
          location: 'Hyderabad, Telangana',
        },
        status: 'Under Review',
        appliedDate: '2024-01-11T16:45:00.000Z',
      },
      {
        id: '6',
        job: {
          id: 6,
          title: 'Data Analyst',
          company: 'Accenture',
          location: 'Chennai, Tamil Nadu',
        },
        status: 'Pending',
        appliedDate: '2024-01-10T08:30:00.000Z',
      },
    ],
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
