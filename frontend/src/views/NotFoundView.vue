<template>
  <div
    class="bg-background-light dark:bg-background-dark font-display text-[#6c757d] min-h-screen flex items-center justify-center px-4 sm:px-6 lg:px-8"
  >
    <div class="max-w-md w-full space-y-8 text-center">
      <div>
        <div class="flex justify-center">
          <svg
            class="w-16 h-16 text-gray-400"
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            stroke-width="1"
          >
            <path
              stroke-linecap="round"
              stroke-linejoin="round"
              d="M9.172 16.172a4 4 0 015.656 0M9 12h6m-6-4h6m2 5.291A7.962 7.962 0 0112 15c-2.34 0-4.466-.94-6.001-2.46M12 7v8"
            />
          </svg>
        </div>
        <h1
          class="mt-6 text-6xl font-bold text-gray-900 dark:text-white font-display leading-extra-tight tracking-extra-tight"
        >
          404
        </h1>
        <h2 class="mt-4 heading-2">
          Page Not Found
        </h2>
        <p class="mt-4 text-body">
          Sorry, the page you are looking for doesn't exist or has been moved.
        </p>
      </div>

      <div>
        <router-link
          to="/"
          class="btn-primary flex min-w-[84px] max-w-[480px] cursor-pointer items-center justify-center overflow-hidden h-12 px-6 text-base font-bold leading-normal tracking-[0.015em]"
        >
          <span class="truncate">Go Home</span>
        </router-link>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'NotFoundView',
};
</script>
