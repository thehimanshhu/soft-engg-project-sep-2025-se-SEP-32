<template>
  <div
    class="bg-background-light dark:bg-background-dark font-display text-[#6c757d]"
  >
    <div
      class="relative flex h-auto min-h-screen w-full flex-col group/design-root overflow-x-hidden"
    >
      <div class="layout-container flex h-full grow flex-col">
        <AppHeader />
        <main class="flex-1">
          <section class="py-20 md:py-32">
            <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
              <div class="text-center">
                <h1
                  class="text-4xl md:text-6xl font-black tracking-tight text-gray-900 dark:text-white"
                >
                  Find Your Dream Job
                </h1>
                <p class="mt-4 max-w-2xl mx-auto text-lg md:text-xl">
                  Browse through our latest job openings and apply to positions
                  that match your skills and interests.
                </p>
              </div>
            </div>
          </section>
        </main>
      </div>
    </div>
  </div>
</template>

<script>
import AppHeader from '../components/AppHeader.vue';

export default {
  name: 'JobsView',
  components: {
    AppHeader,
  },
};
</script>
