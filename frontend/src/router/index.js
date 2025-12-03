import { createRouter, createWebHistory } from 'vue-router';
import { useAuthStore } from '@/stores/authStore';

const routes = [
  {
    path: '/',
    name: 'Landing',
    component: () => import('@/views/LandingView.vue'),
  },
  {
    path: '/home',
    name: 'Home',
    component: () => import('@/views/HomeView.vue'),
  },
  {
    path: '/explore',
    name: 'Explore',
    component: () => import('@/views/ExploreView.vue'),
  },
  {
    path: '/jobs',
    name: 'Jobs',
    component: () => import('@/views/ExploreView.vue'),
  },
  {
    path: '/explore/:id',
    name: 'ExploreDetail',
    component: () => import('@/views/ExploreDetailView.vue'),
  },
  {
    path: '/jobs/:id',
    name: 'JobDetail',
    component: () => import('@/views/JobDetailView.vue'),
  },
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/LoginView.vue'),
  },
  {
    path: '/register',
    name: 'Register',
    component: () => import('@/views/RegisterView.vue'),
  },
  {
    path: '/auth-callback',
    name: 'AuthCallback',
    component: () => import('@/views/AuthCallbackView.vue'),
  },
  {
    path: '/profile-setup',
    name: 'ProfileSetup',
    component: () => import('@/views/ProfileSetupView.vue'),
  },
  {
    path: '/profile',
    name: 'Profile',
    component: () => import('@/views/ProfileView.vue'),
  },
  {
    path: '/notifications',
    name: 'Notifications',
    component: () => import('@/pages/NotificationsPage.vue'),
  },

  {
    path: '/hr-dashboard',
    name: 'HRDashboard',
    component: () => import('@/views/HRDashboardView.vue'),
  },

  {
    path: '/jobs/create',
    name: 'CreateJobPosting',
    component: () => import('@/views/CreateJobPosting.vue'),
    meta: { requiresHR: true },
  },
  {
    path: '/jobs/:id/edit',
    name: 'EditJobPosting',
    component: () => import('@/views/CreateJobPosting.vue'),
    meta: { requiresHR: true },
  },
  {
    path: '/jobs/description',
    name: 'JobDescription',
    component: () => import('@/views/JobDescriptionView.vue'),
    meta: { requiresHR: true },
  },

  {
    path: '/support-dashboard',
    name: 'SupportDashboard',
    component: () => import('@/views/SupportDashboardView.vue'),
  },
  {
    path: '/support/tickets',
    name: 'TicketList',
    component: () => import('@/views/TicketListView.vue'),
  },
  {
    path: '/support/tickets/:id',
    name: 'TicketDetail',
    component: () => import('@/views/TicketDetailView.vue'),
  },
  {
    path: '/interview/:testResultId',
    name: 'Interview',
    component: () => import('@/views/AIInterviewView.vue'),
    meta: { hideSidebar: false },
  },
  {
    path: '/interview/results/:applicationId',
    name: 'InterviewResults',
    component: () => import('@/views/InterviewResultsView.vue'),
  },
  {
    path: '/:pathMatch(.*)*',
    name: 'NotFound',
    component: () => import('@/views/NotFoundView.vue'),
  },
  {
    path: '/contact-support',
    name: 'ContactSupport',
    component: () => import('@/pages/SupportTicketPage.vue'),
  }
];

const router = createRouter({
  history: createWebHistory(),
  routes,
});

router.beforeEach((to, from, next) => {
  const authStore = useAuthStore();

  // Public routes accessible to everyone
  const publicRoutes = ['/', '/jobs', '/explore', '/login', '/register', '/auth-callback'];

  // Allow NotFound page for everyone
  if (to.name === 'NotFound') {
    next();
    return;
  }

  // Routes requiring authentication
  const applicantRoutes = [
    '/home',
    '/profile',
    '/profile-setup',
    '/interview',
    '/interview/results',
    '/notifications',
    '/contact-support'
  ];
  const supportRoutes = ['/support-dashboard', '/support/tickets', '/notifications'];

  // If not logged in, only allow public routes and job details
  if (
    !authStore.isLoggedIn &&
    !publicRoutes.includes(to.path) &&
    !to.path.startsWith('/jobs/') &&
    !to.path.startsWith('/explore/')
  ) {
    next('/login');
    return;
  }

  // If logged in and trying to access login/register or home, redirect to appropriate dashboard
  if (
    authStore.isLoggedIn &&
    (to.path === '/login' || to.path === '/register' || to.path === '/')
  ) {
    if (authStore.isHR) next('/hr-dashboard');
    else if (authStore.isSupport) next('/support-dashboard');
    else next('/home');
    return;
  }

  // For authenticated routes
  if (authStore.isLoggedIn) {
    // Applicants can access applicant routes and public routes
    if (authStore.isApplicant) {
      if (
        applicantRoutes.some((route) => to.path.startsWith(route)) ||
        publicRoutes.includes(to.path) ||
        to.path === '/profile' ||
        to.path.startsWith('/explore/') ||
        to.path.startsWith('/interview/') ||
        to.path.startsWith('/interview/results/')
      ) {
        next();
        return;
      } else {
        next('/'); // Redirect to home if trying to access unauthorized route
        return;
      }
    }

    // HR can access HR dashboard, jobs page, notifications and public routes
    if (authStore.isHR) {
      if (
        to.path === '/hr-dashboard' ||
        to.path === '/notifications' ||
        to.path ==='/contact-support'||
        to.path.startsWith('/jobs/') ||
        publicRoutes.includes(to.path)
      ) {
        next();
        return;
      } else {
        next('/hr-dashboard'); // Redirect to HR dashboard for HR
        return;
      }
    }

    // Support can access support routes and public routes
    if (authStore.isSupport) {
      if (
        supportRoutes.some((route) => to.path.startsWith(route)) ||
        publicRoutes.includes(to.path) ||
        to.path.startsWith('/support/tickets/')
      ) {
        next();
        return;
      } else {
        next('/'); // Redirect to home if trying to access unauthorized route
        return;
      }
    }
  }

  // Allow public routes
  next();
});

export default router;
