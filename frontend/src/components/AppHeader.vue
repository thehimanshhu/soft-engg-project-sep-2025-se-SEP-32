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
      </div>
      <nav class="hidden md:flex items-center gap-8">
        <router-link
          class="text-sm font-medium leading-normal hover:text-primary dark:hover:text-primary"
          to="/jobs"
          >Jobs</router-link
        >
        <router-link
          class="text-sm font-medium leading-normal hover:text-primary dark:hover:text-primary"
          to="/dashboard"
          >Dashboard</router-link
        >
      </nav>
      <div class="flex items-center gap-2">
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
    </div>
  </header>
</template>

<script>
export default {
  name: 'AppHeader',
};
</script>
