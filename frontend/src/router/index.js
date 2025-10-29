import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  // Public routes
  {
    path: '/',
    name: 'Home',
    component: () => import('@/views/HomePage.vue')
  },
  {
    path: '/jobs',
    name: 'Jobs',
    component: () => import('@/views/applicant/JobList.vue')
  },
  {
    path: '/jobs/:id',
    name: 'JobDetail',
    component: () => import('@/views/applicant/JobDetail.vue'),
    props: true
  },
  {
    path: '/apply/:id',
    name: 'Apply',
    component: () => import('@/views/applicant/ApplyForm.vue'),
    props: true
  },
  // Protected app routes
  {
    path: '/app',
    component: () => import('@/layouts/AppLayout.vue'),
    meta: { requiresAuth: true },
    children: [
      {
        path: 'hr/dashboard',
        name: 'HRDashboard',
        component: () => import('@/views/hr/Dashboard.vue'),
        meta: { role: 'hr' }
      },
      {
        path: 'hr/jobs',
        name: 'HRJobs',
        component: () => import('@/views/hr/HrJobList.vue'),
        meta: { role: 'hr' }
      },
      {
        path: 'hr/jobs/create',
        name: 'CreateJob',
        component: () => import('@/views/hr/CreateJob.vue'),
        meta: { role: 'hr' }
      },
      {
        path: 'hr/jobs/:id/applicants',
        name: 'HRJobApplicants',
        component: () => import('@/views/hr/JobApplicants.vue'),
        meta: { role: 'hr' },
        props: true
      },
      {
        path: 'hr/jobs/:id/interviews',
        name: 'HRInterviews',
        component: () => import('@/views/hr/HrInterviewList.vue'),
        meta: { role: 'hr' },
        props: true
      },
      {
        path: 'hr/interviews/invites',
        name: 'InterviewInvites',
        component: () => import('@/views/hr/InterviewInvites.vue'),
        meta: { role: 'hr' }
      },
      {
        path: 'support/dashboard',
        name: 'SupportDashboard',
        component: () => import('@/views/support/Dashboard.vue'),
        meta: { role: 'support' }
      },
      {
        path: 'support/tickets/:id',
        name: 'SupportTicket',
        component: () => import('@/views/support/TicketDetail.vue'),
        meta: { role: 'support' },
        props: true
      }
    ]
  },
  // Auth routes
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/auth/AuthLogin.vue')
  },
  // 404 Not Found
  {
    path: '/:pathMatch(.*)*',
    name: 'NotFound',
    component: () => import('@/views/NotFound.vue')
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

// Navigation guard for auth and role check
// TODO: Implement with auth store
router.beforeEach((to, from, next) => {
  // const isAuthenticated = useAuthStore().isAuthenticated
  // const userRole = useAuthStore().userRole

  // Placeholder for now
  const isAuthenticated = true
  const userRole = 'hr'

  if (to.meta.requiresAuth && !isAuthenticated) {
    next('/login')
  } else if (to.meta.role && to.meta.role !== userRole) {
    next('/app/' + userRole + '/dashboard')
  } else {
    next()
  }
})

export default router