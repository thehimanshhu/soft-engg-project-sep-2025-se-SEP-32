<template>
  <div
    v-if="showReveal"
    class="fixed inset-0 bg-black z-[9999] animate-reveal"
  ></div>

  <!-- Vue Sonner Toaster -->
  <Toaster position="top-right" richColors duration="2000" />

  <!-- Global Loading Spinner -->
  <LoadingSpinner v-if="loadingStore.isLoading" :message="loadingStore.message" />

  <!-- Global Confirmation Modal -->
  <ConfirmationModal
    :open="confirmationModalStore.isOpen"
    :title="confirmationModalStore.config.title"
    :description="confirmationModalStore.config.description"
    :confirm-label="confirmationModalStore.config.confirmLabel"
    :cancel-label="confirmationModalStore.config.cancelLabel"
    :is-destructive="confirmationModalStore.config.isDestructive"
    :on-confirm="confirmationModalStore.confirm"
    :on-cancel="confirmationModalStore.cancel"
    @update:open="confirmationModalStore.close"
  />

  <div class="flex h-screen w-screen overflow-hidden">
    <AppSidebar
      v-if="
        authStore.isLoggedIn &&
        route.name !== 'Landing' &&
        !$route.meta.hideSidebar
      "
      :sidebar-open="sidebarStore.open"
      @update:sidebar-open="sidebarStore.setOpen"
      :collapsed="sidebarStore.collapsed"
      @update:collapsed="sidebarStore.setCollapsed"
    />
    <main
      id="main-content"
      :class="[
        'flex-1 h-screen overflow-y-auto transition-[margin,width] duration-300 ease-in-out',
        authStore.isLoggedIn &&
        route.name !== 'Landing' &&
        sidebarVisible &&
        !$route.meta.hideSidebar
          ? sidebarStore.collapsed
            ? 'md:ml-16'
            : 'md:ml-64'
          : 'ml-0',
      ]"
    >
      <!-- TODO: Implement proper mobile sidebar with menu button and dimmed backdrop -->
      <button
        v-if="
          authStore.isLoggedIn &&
          route.name !== 'Landing' &&
          !$route.meta.hideSidebar &&
          !sidebarVisible
        "
        @click="sidebarStore.setOpen(true)"
        :class="[
          'fixed bottom-6 left-6 z-50 p-3 bg-white dark:bg-neutral-900 rounded-full',
          'md:hidden',
          'border border-neutral-200 dark:border-neutral-700',
          'shadow-2xl hover:shadow-[0_20px_25px_-5px_rgba(0,0,0,0.3)] dark:shadow-2xl dark:shadow-black/50 transition-all duration-200',
          'hover:bg-neutral-50 dark:hover:bg-neutral-800 hover:scale-110',
        ]"
      >
        <IconMenu2 class="w-6 h-6 text-neutral-700 dark:text-neutral-300" />
      </button>
      <AppHeader
        v-if="
          !authStore.isLoggedIn &&
          (route.name === 'Landing' ||
            route.name === 'Explore' ||
            route.name === 'ExploreDetail' ||
            route.name === 'Jobs' ||
            route.name === 'JobDetail')
        "
        @toggle-sidebar="sidebarStore.setOpen(!sidebarStore.open)"
      />
      <RouterView v-slot="{ Component }">
        <Transition
          enter-active-class="transition-all duration-200 ease-out"
          enter-from-class="opacity-0 translate-y-4"
          enter-to-class="opacity-100 translate-y-0"
          leave-active-class="transition-all duration-100 ease-in"
          leave-from-class="opacity-100 translate-y-0"
          leave-to-class="opacity-0 -translate-y-4"
          mode="out-in"
        >
          <component :is="Component" />
        </Transition>
      </RouterView>
      <!-- Chatbot Backdrop -->
      <div
        v-if="isChatOpen"
        class="fixed inset-0 bg-black bg-opacity-50 backdrop-blur-sm z-40"
        @click="isChatOpen = false"
      ></div>
      <Chatbot
      :key="route.params.id"
        v-if="authStore.isLoggedIn && route.name === 'JobDetail'"
        :isOpen="isChatOpen"
        :messages="chatMessages"
        :userRole="authStore.isHR ? 'hr' : 'applicant'"
        :jobId="route.params.id" 
        @toggle-chat="isChatOpen = !isChatOpen"
        @close-chat="isChatOpen = false"
        @add-message="addChatMessage"
      />
    </main>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted , watch} from 'vue';
import { useRoute } from 'vue-router';
import { Toaster } from 'vue-sonner';
import 'vue-sonner/style.css';
import AppHeader from './components/AppHeader.vue';
import AppSidebar from './components/AppSidebar.vue';
import ConfirmationModal from './components/ConfirmationModal.vue';
import LoadingSpinner from './components/LoadingSpinner.vue';
import Chatbot from './components/Chatbot.vue'; //shouldn't be lazy loaded
import { useAuthStore } from './stores/authStore';
import { useSidebarStore } from './stores/sidebarStore';
import { useConfirmationModalStore } from './stores/confirmationModalStore';
import { useLoadingStore } from './stores/loadingStore';
import { IconMenu2 } from '@tabler/icons-vue';

const route = useRoute();
const showReveal = ref(false);
const windowWidth = ref(0);
const authStore = useAuthStore();
const sidebarStore = useSidebarStore();
const confirmationModalStore = useConfirmationModalStore();
const loadingStore = useLoadingStore();
const isChatOpen = ref(false);
const chatMessages = ref([]);

watch(
  () => route.params.id,
  (newId, oldId) => {
    if (newId !== oldId) {
      // 1. Clear the chat history array
      chatMessages.value = []; 
      
      // 2. Optional: Close the chat window when navigating to a new job
      isChatOpen.value = false; 
    }
  }
);

const addChatMessage = (message) => {
  chatMessages.value.push(message);
};

const sidebarVisible = computed(
  () => sidebarStore.open || windowWidth.value >= 768
);

let updateWidth;

onMounted(async () => {
  // only play reveal if it's the first time opening the site this session
  const seen = sessionStorage.getItem('revealShown');
  if (!seen) {
    showReveal.value = true;
    sessionStorage.setItem('revealShown', '1');
    setTimeout(() => (showReveal.value = false), 200);
  }

  windowWidth.value = window.innerWidth;
  updateWidth = () => (windowWidth.value = window.innerWidth);
  window.addEventListener('resize', updateWidth);

  // Fetch profile if user is logged in
  if (authStore.isLoggedIn && authStore.user.id) {
    await authStore.fetchProfile(authStore.user.id);
  }
});

onUnmounted(() => {
  if (updateWidth) window.removeEventListener('resize', updateWidth);
});
</script>
<style scoped>
main {
  will-change: margin;
}
</style>
