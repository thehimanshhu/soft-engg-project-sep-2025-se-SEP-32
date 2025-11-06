import { createRouter, createWebHistory } from 'vue-router';
import { useAuthStore } from '@/stores/authStore';
import LandingView from '@/views/LandingView.vue';
import HomeView from '@/views/HomeView.vue';
import ExploreView from '@/views/ExploreView.vue';
import JobDetailView from '@/views/JobDetailView.vue';
import LoginView from '@/views/LoginView.vue';
import RegisterView from '@/views/RegisterView.vue';
import ProfileSetupView from '@/views/ProfileSetupView.vue';
import ProfileView from '@/views/ProfileView.vue';

import SupportDashboardView from '@/views/SupportDashboardView.vue';
import HRDashboardView from '@/views/HRDashboardView.vue';
import TicketListView from '@/views/TicketListView.vue';
import TicketDetailView from '@/views/TicketDetailView.vue';
import InterviewView from '@/views/InterviewView.vue';
import InterviewResultsView from '@/views/InterviewResultsView.vue';
import NotFoundView from '@/views/NotFoundView.vue';
import ExploreDetailView from '@/views/ExploreDetailView.vue';

const routes = [
  {
    path: '/',
    name: 'Landing',
    component: LandingView,
  },
  {
    path: '/home',
    name: 'Home',
    component: HomeView,
  },
  {
    path: '/explore',
    name: 'Explore',
    component: ExploreView,
  },
  {
    path: '/jobs',
    name: 'Jobs',
    component: ExploreView,
  },
  {
    path: '/explore/:id',
    name: 'ExploreDetail',
    component: ExploreDetailView,
  },
  {
    path: '/jobs/:id',
    name: 'JobDetail',
    component: JobDetailView,
  },
  {
    path: '/login',
    name: 'Login',
    component: LoginView,
  },
  {
    path: '/register',
    name: 'Register',
    component: RegisterView,
  },
  {
    path: '/profile-setup',
    name: 'ProfileSetup',
    component: ProfileSetupView,
  },
  {
    path: '/profile',
    name: 'Profile',
    component: ProfileView,
  },

  {
    path: '/hr-dashboard',
    name: 'HRDashboard',
    component: HRDashboardView,
  },

  {
  path: '/jobs/create',
  name: 'CreateJobPosting',
  component: () => import('@/views/CreateJobPosting.vue'), // adjust path if you put it elsewhere
  meta: { requiresHR: true }
  },
  {
  path: '/jobs/description',
  name: 'JobDescription',
  component: () => import('@/views/JobDescriptionView.vue'),
  meta: { requiresHR: true }
  },
  
  {
    path: '/support-dashboard',
    name: 'SupportDashboard',
    component: SupportDashboardView,
  },
  {
    path: '/support/tickets',
    name: 'TicketList',
    component: TicketListView,
  },
  {
    path: '/support/tickets/:id',
    name: 'TicketDetail',
    component: TicketDetailView,
  },
  {
    path: '/interview/:jobId',
    name: 'Interview',
    component: InterviewView,
    meta: { hideSidebar: true },
  },
  {
    path: '/interview/results/:applicationId',
    name: 'InterviewResults',
    component: InterviewResultsView,
  },
  {
    path: '/:pathMatch(.*)*',
    name: 'NotFound',
    component: NotFoundView,
  },
];

const router = createRouter({
  history: createWebHistory(),
  routes,
});

router.beforeEach((to, from, next) => {
  const authStore = useAuthStore();

  // Public routes accessible to everyone
  const publicRoutes = ['/', '/jobs', '/explore', '/login', '/register'];

  // Routes requiring authentication
  const applicantRoutes = ['/home', '/profile', '/profile-setup', '/interview', '/interview/results'];
  const supportRoutes = ['/support-dashboard', '/support/tickets'];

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
    if (authStore.role === 'Applicant') {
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

    // HR can access HR dashboard, jobs page and public routes
    if (authStore.role === 'hr') {
      if (
        to.path === '/hr-dashboard' ||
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
    if (authStore.role === 'support') {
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
