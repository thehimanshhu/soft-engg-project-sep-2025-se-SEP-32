<template>
  <header
    class="sticky top-0 z-10 bg-background-light/80 dark:bg-background-dark/80 backdrop-blur-sm border-b border-gray-200 dark:border-gray-800 px-4 sm:px-10"
  >
    <div class="flex items-center justify-between h-16 max-w-7xl mx-auto">
      <div class="flex items-center gap-4">
        <span class="material-symbols-outlined text-primary text-3xl"
          >work</span
        >
        <router-link
          to="/"
          class="text-xl font-bold leading-tight tracking-[-0.015em] text-gray-800 dark:text-white"
          >GenHire</router-link
        >
        <span v-if="authStore.isLoggedIn" class="text-sm text-gray-600 dark:text-gray-400 hidden md:block">
          Welcome, {{ authStore.user.name }}!
        </span>
      </div>
      <nav class="hidden md:flex items-center gap-8">
        <router-link
          class="text-sm font-medium leading-normal hover:text-primary dark:hover:text-primary"
          to="/jobs"
          >Jobs</router-link
        >
        <router-link
          v-if="authStore.isLoggedIn"
          class="text-sm font-medium leading-normal hover:text-primary dark:hover:text-primary"
          to="/dashboard"
          >Dashboard</router-link
        >
      </nav>
      <div v-if="!authStore.isLoggedIn" class="flex items-center gap-2">
        <router-link
          to="/login"
          class="flex min-w-[84px] max-w-[480px] cursor-pointer items-center justify-center overflow-hidden rounded-lg h-10 px-4 bg-transparent text-primary border border-primary hover:bg-primary/10 text-sm font-bold leading-normal tracking-[0.015em] transition-colors"
        >
          <span class="truncate">Log In</span>
        </router-link>
        <router-link
          to="/register"
          class="flex min-w-[84px] max-w-[480px] cursor-pointer items-center justify-center overflow-hidden rounded-lg h-10 px-4 bg-primary text-white text-sm font-bold leading-normal tracking-[0.015em] hover:bg-primary/90 transition-colors"
        >
          <span class="truncate">Sign Up</span>
        </router-link>
      </div>
      <div v-else class="relative">
        <button @click="toggleDropdown" class="flex items-center gap-2 px-3 py-2 rounded-lg hover:bg-gray-100 dark:hover:bg-gray-800 transition-colors">
          <div class="w-8 h-8 bg-primary text-white rounded-full flex items-center justify-center text-sm font-bold">
            {{ authStore.userInitials }}
          </div>
          <span class="material-symbols-outlined text-gray-600 dark:text-gray-400">expand_more</span>
        </button>
        <div v-show="dropdownOpen" @click.stop class="absolute right-0 mt-2 w-48 bg-white dark:bg-gray-800 rounded-lg shadow-lg border border-gray-200 dark:border-gray-700 z-50">
          <router-link to="/dashboard" @click="dropdownOpen = false" class="block px-4 py-2 text-sm text-gray-700 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-700">Dashboard</router-link>
          <router-link :to="authStore.hasProfile ? '/profile' : '/profile-setup'" @click="dropdownOpen = false" class="block px-4 py-2 text-sm text-gray-700 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-700">Profile</router-link>
          <button @click="logout" class="block w-full text-left px-4 py-2 text-sm text-gray-700 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-700">Logout</button>
        </div>
      </div>
    </div>
  </header>
</template>

<script>
import { useAuthStore } from '../stores/authStore';

export default {
  name: 'AppHeader',
  data() {
    return {
      dropdownOpen: false,
    };
  },
  computed: {
    authStore() {
      return useAuthStore();
    },
  },
  methods: {
    toggleDropdown() {
      this.dropdownOpen = !this.dropdownOpen;
    },
    logout() {
      this.authStore.logout();
      this.dropdownOpen = false;
      this.$router.push('/');
    },
  },
};
</script>
