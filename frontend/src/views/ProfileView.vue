<template>
  <div class="bg-background-light dark:bg-background-dark min-h-screen">
    <AppHeader />
    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      <h1 class="text-3xl font-bold text-gray-900 dark:text-white mb-6">
        {{ authStore.isHR ? 'Profile' : 'Profile Settings' }}
      </h1>
      <div
        class="bg-white dark:bg-gray-800 rounded-lg border border-gray-200 dark:border-gray-700 p-6"
      >
        <h2 class="text-xl font-semibold text-gray-900 dark:text-white mb-4">
          Your Information
        </h2>
        <div class="grid md:grid-cols-2 gap-6 mb-6">
          <div>
            <label
              class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1"
              >Full Name</label
            >
            <p class="text-gray-900 dark:text-white">
              {{ authStore.user.name }}
            </p>
          </div>
          <div>
            <label
              class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1"
              >Email</label
            >
            <p class="text-gray-900 dark:text-white">
              {{ authStore.user.email }}
            </p>
          </div>
          <div>
            <label
              class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1"
              >Phone</label
            >
            <p class="text-gray-900 dark:text-white">
              {{ authStore.user.phone }}
            </p>
          </div>
          <div v-if="!authStore.isHR">
            <label
              class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1"
              >Years of Experience</label
            >
            <p class="text-gray-900 dark:text-white">
              {{ authStore.user.experience }}
            </p>
          </div>
        </div>
        <div v-if="!authStore.isHR" class="mb-6">
          <label
            class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1"
            >Skills</label
          >
          <p class="text-gray-900 dark:text-white">
            {{ authStore.user.skills }}
          </p>
        </div>
        <div v-if="!authStore.isHR" class="mb-6">
          <label
            class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1"
            >Professional Summary</label
          >
          <p class="text-gray-900 dark:text-white">
            {{ authStore.user.summary }}
          </p>
        </div>
        <button
          v-if="!authStore.isHR"
          @click="updateResume"
          class="px-4 py-2 bg-primary text-white rounded-lg hover:bg-primary/90 transition-colors"
        >
          Update Resume
        </button>
      </div>
    </div>
  </div>
</template>

<script>
import AppHeader from '../components/AppHeader.vue';
import { useAuthStore } from '../stores/authStore';

export default {
  name: 'ProfileView',
  components: {
    AppHeader,
  },
  computed: {
    authStore() {
      return useAuthStore();
    },
  },
  methods: {
    updateResume() {
      this.$router.push('/profile-setup');
    },
  },
};
</script>
