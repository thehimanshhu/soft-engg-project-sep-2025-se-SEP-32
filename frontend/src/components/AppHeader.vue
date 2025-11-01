<template>
  <header
    class="sticky top-0 z-10 backdrop-blur-sm bg-white/10 dark:bg-gray-900/70"
  >
    <div
      class="flex items-center justify-between h-16 max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 select-none subpixel-antialiased"
    >
      <div class="relative inline-flex items-center gap-2 overflow-visible">
        <button
          v-if="hasMobileMenuItems"
          ref="mobileMenuButton"
          @click="toggleMobileMenu"
          class="sm:hidden flex items-center justify-center w-8 h-8 hover:bg-white dark:hover:bg-gray-800 rounded-full transition-colors"
        >
          <Menu class="w-5 h-5 text-gray-600" />
        </button>
        <router-link to="/" class="flex items-center">
          <svg
            class="w-5 h-5 mr-1 overflow-visible"
            viewBox="0 0 1000 1000"
            xmlns="http://www.w3.org/2000/svg"
            fill="none"
          >
            <path
              fill="#2563EB"
              fill-rule="evenodd"
              d="M68.692 334.16c-91.59 91.589-91.59 240.085 0 331.674L334.16 931.302c91.589 91.588 240.085 91.588 331.674-.001l265.468-265.467c91.588-91.59 91.588-240.085-.001-331.674L665.834 68.692c-91.59-91.59-240.085-91.59-331.674 0L68.692 334.16Zm431.302 330.06c90.694 0 164.216-73.522 164.216-164.216s-73.522-164.216-164.216-164.216-164.216 73.522-164.216 164.216S409.3 664.22 499.994 664.22Z"
              clip-rule="evenodd"
            />
          </svg>
          <span
            class="hidden sm:inline text-2xl font-semibold text-black font-brand leading-none tracking-extra-tight overflow-visible relative -[1px]"
            >Genhire</span
          >
        </router-link>
        <div
          v-if="hasMobileMenuItems"
          ref="mobileMenu"
          v-show="mobileMenuOpen"
          @click.stop
          class="absolute top-full left-0 mt-2 w-48 bg-white dark:bg-gray-800 rounded-lg border border-gray-200 dark:border-gray-700 z-50 p-2"
        >
          <router-link
            v-if="
              authStore.isLoggedIn && !authStore.isSupport && !authStore.isHR
            "
            to="/dashboard"
            @click="mobileMenuOpen = false"
            class="flex items-center gap-2 px-2 py-2 text-sm text-gray-700 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-700 font-medium font-display rounded-md"
          >
            <!-- <LayoutDashboard class="w-4 h-4" /> -->
            Dashboard
          </router-link>
          <router-link
            v-if="authStore.isHR"
            to="/hr-dashboard"
            @click="mobileMenuOpen = false"
            class="flex items-center gap-2 px-2 py-2 text-sm text-gray-700 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-700 font-medium font-display rounded-md"
          >
            <!-- <LayoutDashboard class="w-4 h-4" /> -->
            Dashboard
          </router-link>
          <router-link
            v-if="authStore.isLoggedIn && !authStore.isSupport"
            to="/jobs"
            @click="mobileMenuOpen = false"
            class="flex items-center gap-2 px-2 py-2 text-sm text-gray-700 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-700 font-medium font-display rounded-md"
          >
            Jobs
          </router-link>
          <router-link
            v-if="authStore.isSupport"
            to="/support-dashboard"
            @click="mobileMenuOpen = false"
            class="flex items-center gap-2 px-2 py-2 text-sm text-gray-700 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-700 font-medium font-display rounded-md"
          >
            <LayoutDashboard class="w-4 h-4" />
            Support Dashboard
          </router-link>
        </div>
      </div>
      <nav class="hidden md:flex items-center gap-8">
        <router-link
          v-if="authStore.isLoggedIn && !authStore.isSupport && !authStore.isHR"
          class="text-sm font-medium leading-normal hover:text-primary dark:hover:text-primary font-display"
          to="/dashboard"
          >Dashboard</router-link
        >
        <router-link
          v-if="authStore.isHR"
          class="text-sm font-medium leading-normal hover:text-primary dark:hover:text-primary font-display"
          to="/hr-dashboard"
          >Dashboard</router-link
        >
        <router-link
          v-if="authStore.isLoggedIn && !authStore.isSupport"
          class="text-sm font-medium leading-normal hover:text-primary dark:hover:text-primary font-display"
          to="/jobs"
          >Jobs</router-link
        >
        <router-link
          v-if="authStore.isSupport"
          class="text-sm font-medium leading-normal hover:text-primary dark:hover:text-primary font-display"
          to="/support-dashboard"
          >Support Dashboard</router-link
        >
      </nav>
      <div v-if="!authStore.isLoggedIn" class="flex items-center gap-2">
        <router-link
          to="/login"
          class="btn-secondary bg-white/30 h-10 flex items-center justify-center whitespace-nowrap px-4"
        >
          Log In
        </router-link>
        <!-- <router-link
          to="/register"
          class="btn-primary group h-10 flex items-center justify-center whitespace-nowrap px-4"
        >
          <span class="flex items-center gap-2 whitespace-nowrap">
            <span>Get Started</span>
            <ArrowRightIcon
              class="w-4 h-4 flex-shrink-0 transition-transform group-hover:translate-x-1"
            />
          </span>
        </router-link> -->
      </div>
      <div v-else class="relative">
        <button
          ref="dropdownButton"
          @click="toggleDropdown"
          class="flex items-center gap-2 px-3 py-2 rounded-lg hover:bg-white dark:hover:bg-gray-800 transition-colors"
        >
          <div
            class="w-8 h-8 bg-primary text-white rounded-full flex items-center justify-center text-sm font-bold"
          >
            {{ authStore.userInitials }}
          </div>
          <ChevronDown class="w-4 h-4 text-gray-600 dark:text-gray-400" />
        </button>
        <div
          ref="dropdown"
          v-show="dropdownOpen"
          @click.stop
          class="absolute right-0 mt-2 w-40 bg-white dark:bg-gray-800 rounded-lg border border-gray-200 dark:border-gray-700 z-50 p-2"
        >
          <router-link
            v-if="!authStore.isSupport && !authStore.isHR"
            to="/dashboard"
            @click="dropdownOpen = false"
            class="flex items-center gap-2 px-2 py-2 text-sm text-gray-700 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-700 font-medium font-display rounded-md"
          >
            <LayoutDashboard class="w-4 h-4" />
            Dashboard
          </router-link>
          <router-link
            v-if="authStore.isHR"
            to="/hr-dashboard"
            @click="dropdownOpen = false"
            class="flex items-center gap-2 px-2 py-2 text-sm text-gray-700 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-700 font-medium font-display rounded-md"
          >
            <LayoutDashboard class="w-4 h-4" />
            Dashboard
          </router-link>
          <router-link
            v-if="!authStore.isSupport"
            :to="
              authStore.isHR
                ? '/profile'
                : authStore.hasProfile
                ? '/profile'
                : '/profile-setup'
            "
            @click="dropdownOpen = false"
            class="flex items-center gap-2 px-2 py-2 text-sm text-gray-700 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-700 font-medium font-display rounded-md"
          >
            <User class="w-4 h-4" />
            Profile
          </router-link>
          <router-link
            v-if="authStore.isSupport"
            to="/support-dashboard"
            @click="dropdownOpen = false"
            class="flex items-center gap-2 px-2 py-2 text-sm text-gray-700 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-700 font-medium font-display rounded-md"
          >
            <LayoutDashboard class="w-4 h-4" />
            Dashboard
          </router-link>
          <div class="my-1 border-t border-gray-200 dark:border-gray-700"></div>
          <button
            @click="logout"
            class="flex items-center gap-2 w-full text-left px-2 py-2 text-sm text-red-700 dark:text-red-300 hover:bg-red-50 dark:hover:bg-red-900 font-medium font-display rounded-md"
          >
            <LogOut class="w-4 h-4" />
            Logout
          </button>
        </div>
      </div>
    </div>
  </header>
</template>

<script>
import { useAuthStore } from '../stores/authStore';
import {
  User,
  LogOut,
  ChevronDown,
  LayoutDashboard,
  Menu,
} from 'lucide-vue-next';

export default {
  name: 'AppHeader',
  components: {
    User,
    LogOut,
    ChevronDown,
    LayoutDashboard,
    Menu,
  },
  data() {
    return {
      dropdownOpen: false,
      mobileMenuOpen: false,
    };
  },
  computed: {
    authStore() {
      return useAuthStore();
    },
    hasMobileMenuItems() {
      return (
        (this.authStore.isLoggedIn && !this.authStore.isSupport && !this.authStore.isHR) ||
        this.authStore.isHR ||
        (this.authStore.isLoggedIn && !this.authStore.isSupport) ||
        this.authStore.isSupport
      );
    },
  },
  mounted() {
    document.addEventListener('click', this.handleClickOutside);
  },
  beforeUnmount() {
    document.removeEventListener('click', this.handleClickOutside);
  },
  methods: {
    toggleDropdown() {
      this.dropdownOpen = !this.dropdownOpen;
    },
    toggleMobileMenu() {
      this.mobileMenuOpen = !this.mobileMenuOpen;
    },
    handleClickOutside(event) {
      if (
        this.dropdownOpen &&
        this.$refs.dropdown &&
        !this.$refs.dropdown.contains(event.target) &&
        !this.$refs.dropdownButton.contains(event.target)
      ) {
        this.dropdownOpen = false;
      }
      if (
        this.mobileMenuOpen &&
        this.$refs.mobileMenu &&
        !this.$refs.mobileMenu.contains(event.target) &&
        !this.$refs.mobileMenuButton.contains(event.target)
      ) {
        this.mobileMenuOpen = false;
      }
    },
    logout() {
      this.authStore.logout();
      this.dropdownOpen = false;
      this.$router.push('/');
    },
  },
};
</script>
