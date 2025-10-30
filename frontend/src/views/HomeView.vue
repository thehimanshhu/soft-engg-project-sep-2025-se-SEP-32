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
                  Connecting Talent with Opportunity
                </h1>
                <p class="mt-4 max-w-2xl mx-auto text-lg md:text-xl">
                  Our platform is designed to help you find the perfect job or
                  the ideal candidate. Join us to discover your next career move
                  or hire top-tier talent.
                </p>
                <div class="mt-8 flex justify-center gap-4 flex-wrap">
                  <button
                    @click="goToJobs"
                    class="flex min-w-[84px] max-w-[480px] cursor-pointer items-center justify-center overflow-hidden rounded-lg h-12 px-6 bg-primary text-white text-base font-bold leading-normal tracking-[0.015em] hover:bg-primary/90 transition-colors"
                  >
                    <span class="truncate">Find Your Dream Job</span>
                  </button>
                  <!-- <button
                    class="flex min-w-[84px] max-w-[480px] cursor-pointer items-center justify-center overflow-hidden rounded-lg h-12 px-6 bg-accent dark:bg-gray-800 text-gray-800 dark:text-white hover:bg-gray-200 dark:hover:bg-gray-700 text-base font-bold leading-normal tracking-[0.015em] transition-colors"
                  >
                    <span class="truncate">Find Top Talent</span>
                  </button> -->
                </div>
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
  name: 'HomeView',
  components: {
    AppHeader,
  },
  methods: {
    goToJobs() {
      this.$router.push('/jobs');
    },
  },
};
</script>
