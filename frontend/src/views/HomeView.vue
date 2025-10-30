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
          <section class="py-28 md:py-40">
            <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
              <div class="text-center">
                <h1
                  class="text-4xl md:text-6xl font-bold tracking-tight text-gray-900 dark:text-white"
                >
                  Connecting Talent<br class="hidden md:block" />
                  with Opportunity
                </h1>
                <p
                  class="mt-4 font-sans font-normal text-black/50 mx-auto text-lg leading-7 tracking-wide"
                  style="max-width: 652px"
                >
                  Effortlessly connect with top talent or discover your dream
                  job with Genhire, powered by AI and seamless experiences.
                </p>

                <div class="mt-8 flex justify-center gap-4 flex-wrap">
                  <button
                    @click="goToJobs"
                    class="btn-primary rounded-full flex min-w-[84px] max-w-[480px] cursor-pointer items-center justify-center overflow-hidden h-12 px-6 bg-primary text-white text-base font-bold leading-normal tracking-[0.015em] hover:bg-primary/90 transition-colors"
                  >
                    <span class="truncate">Find Your Dream Job</span>
                  </button>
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
