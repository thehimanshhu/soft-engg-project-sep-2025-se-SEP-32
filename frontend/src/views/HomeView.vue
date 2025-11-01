<template>
  <div
    class="relative overflow-x-hidden bg-[radial-gradient(ellipse_at_top,_var(--tw-gradient-stops))] from-sky-100 to-white dark:bg-background-dark font-display text-[#6c757d]"
  >
    <div
      aria-hidden="true"
      class="absolute left-0 top-1/4 h-96 w-96 bg-blue-100 rounded-full opacity-50 filter blur-3xl animate-blob"
    ></div>
    <div
      aria-hidden="true"
      class="absolute right-0 bottom-1/4 h-96 w-96 bg-indigo-200 rounded-full opacity-50 filter blur-3xl animate-blob animation-delay-4000"
    ></div>
    <div
      class="relative flex h-auto min-h-screen w-full flex-col group/design-root overflow-x-hidden"
    >
      <div class="layout-container flex h-full grow flex-col">
        <AppHeader />
        <main class="flex-1 flex">
          <section class="w-full flex flex-col justify-center items-center">
            <div
              class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-16 -translate-y-16"
            >
              <div class="text-center">
                <a
                  href="https://github.com/22f3002094/soft-engg-project-sep-2025-se-SEP-32"
                  target="_blank"
                  rel="noopener"
                  class="group mb-8 inline-flex items-center justify-center px-4 py-1 bg-white/60 backdrop-blur-sm rounded-full text-sm font-medium text-gray-800 border border-gray-900/10 hover:border-gray-900/20 hover:bg-white/80 transition-all shadow-[0_4px_6px_rgb(37,99,235,0.08)]"
                >
                  <svg
                    class="w-4 h-4 mr-2 overflow-visible"
                    fill="currentColor"
                    viewBox="0 0 24 24"
                    aria-hidden="true"
                  >
                    <path
                      fill-rule="evenodd"
                      d="M12 2.25c-5.385 0-9.75 4.365-9.75 9.75 0 4.305 2.792 7.95 6.656 9.238.48.09.654-.207.654-.46 0-.226-.009-1.006-.014-1.884-2.712.585-3.282-1.234-3.282-1.234-.435-1.107-1.062-1.402-1.062-1.402-.869-.593.065-.582.065-.582.96.068 1.465 1.003 1.465 1.003.854 1.464 2.238 1.04 2.784.795.087-.618.334-1.04.608-1.278-2.12-.24-4.347-1.06-4.347-4.71 0-1.04.37-1.883.98-2.548-.098-.242-.424-1.204.093-2.51 0 0 .8-.255 2.625.98A9.29 9.29 0 0112 6.815c.81.004 1.62.11 2.392.325 1.822-1.234 2.623-.98 2.623-.98.518 1.306.192 2.268.094 2.51.61.665.98 1.508.98 2.548 0 3.66-2.23 4.46-4.356 4.7.344.295.65.88.65 1.77 0 1.278-.012 2.31-.012 2.622 0 .255.17.55.66.458C18.957 20.01 21.75 16.36 21.75 12 21.75 6.615 17.385 2.25 12 2.25z"
                      clip-rule="evenodd"
                    />
                  </svg>

                  Star us on GitHub
                </a>
                <h1
                  class="text-4xl md:text-6xl font-bold tracking-tight text-gray-900 dark:text-white"
                >
                  Connecting Talent<br class="hidden md:block" />
                  with Opportunity
                </h1>
                <p
                  class="mt-4 font-sans font-light text-black/50 mx-auto text-lg leading-7 tracking-wide"
                  style="max-width: 652px"
                >
                  Effortlessly connect with top talent or discover your dream
                  job with Genhire, powered by AI and seamless experiences.
                </p>

                <div class="mt-8 flex justify-center gap-4 flex-wrap">
                  <button
                    @click="goToJobs"
                    class="btn-primary group flex min-w-[84px] max-w-[480px] cursor-pointer items-center justify-center overflow-hidden h-12 px-6 bg-primary text-white text-base leading-normal tracking-[0.015em] transition-colors"
                  >
                    <span class="flex items-center gap-2 whitespace-nowrap">
                      <span class="truncate">Find Your Dream Job</span>
                      <ArrowRightIcon
                        class="w-4 h-4 flex-shrink-0 transition-transform group-hover:translate-x-1"
                      />
                    </span>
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
import { ArrowRightIcon } from '@heroicons/vue/24/outline';

export default {
  name: 'HomeView',
  components: {
    AppHeader,
    ArrowRightIcon,
  },
  methods: {
    goToJobs() {
      this.$router.push('/jobs');
    },
  },
};
</script>
