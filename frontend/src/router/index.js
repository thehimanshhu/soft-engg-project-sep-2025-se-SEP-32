import { createRouter, createWebHistory } from 'vue-router';
import { useAuthStore } from '@/stores/authStore';
import HomeView from '@/views/HomeView.vue';
import JobsView from '@/views/JobsView.vue';
import LoginView from '@/views/LoginView.vue';
import RegisterView from '@/views/RegisterView.vue';
import ProfileSetupView from '@/views/ProfileSetupView.vue';
import ProfileView from '@/views/ProfileView.vue';
import DashboardView from '@/views/DashboardView.vue';
import SupportDashboardView from '@/views/SupportDashboardView.vue';
import TicketListView from '@/views/TicketListView.vue';
import TicketDetailView from '@/views/TicketDetailView.vue';

const routes = [
  {
    path: '/',
    name: 'Home',
    component: HomeView,
  },
  {
    path: '/jobs',
    name: 'Jobs',
    component: JobsView,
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
  path: '/dashboard',
  name: 'Dashboard',
  component: DashboardView,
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
 ];

const router = createRouter({
  history: createWebHistory(),
  routes,
});

router.beforeEach((to, from, next) => {
  const authStore = useAuthStore();
  const applicantRoutes = ['/dashboard', '/profile', '/profile-setup'];
  const supportRoutes = ['/support-dashboard', '/support/tickets'];

  if (applicantRoutes.includes(to.path) && !authStore.isLoggedIn) {
    next('/login');
  } else if (supportRoutes.some(route => to.path.startsWith(route)) && !authStore.isSupport) {
    next('/login');
  } else if (to.path.startsWith('/support/tickets/') && !authStore.isSupport) {
    next('/login');
  } else {
    next();
  }
});

export default router;
