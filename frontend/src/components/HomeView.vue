<template>
  <div class="bg-background-light dark:bg-background-dark font-display text-[#6c757d]">
    <div class="relative flex h-auto min-h-screen w-full flex-col group/design-root overflow-x-hidden">
      <div class="layout-container flex h-full grow flex-col">
        <header
          class="sticky top-0 z-10 bg-background-light/80 dark:bg-background-dark/80 backdrop-blur-sm border-b border-gray-200 dark:border-gray-800 px-4 sm:px-10">
          <div class="flex items-center justify-between h-16 max-w-7xl mx-auto">
            <div class="flex items-center gap-4">
              <span class="material-symbols-outlined text-primary text-3xl">work</span>
              <h2 class="text-xl font-bold leading-tight tracking-[-0.015em] text-gray-800 dark:text-white">GenHire
              </h2>
            </div>
            <nav class="hidden md:flex items-center gap-8">
              <a class="text-sm font-medium leading-normal hover:text-primary dark:hover:text-primary" href="#">For
                Applicants</a>
              <a class="text-sm font-medium leading-normal hover:text-primary dark:hover:text-primary" href="#">For
                Recruiters</a>
              
            </nav>
            <div class="flex items-center gap-2">
              <button
                class="flex min-w-[84px] max-w-[480px] cursor-pointer items-center justify-center overflow-hidden rounded-lg h-10 px-4 bg-transparent text-primary border border-primary hover:bg-primary/10 text-sm font-bold leading-normal tracking-[0.015em] transition-colors">
                <span class="truncate">Log In</span>
              </button>
              <button
                class="flex min-w-[84px] max-w-[480px] cursor-pointer items-center justify-center overflow-hidden rounded-lg h-10 px-4 bg-primary text-white text-sm font-bold leading-normal tracking-[0.015em] hover:bg-primary/90 transition-colors">
                <span class="truncate">Sign Up</span>
              </button>
            </div>
          </div>
        </header>
        <main class="flex-1">
          <section class="py-20 md:py-32">
            <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
              <div class="text-center">
                <h1 class="text-4xl md:text-6xl font-black tracking-tight text-gray-900 dark:text-white">Connecting
                  Talent with Opportunity</h1>
                <p class="mt-4 max-w-2xl mx-auto text-lg md:text-xl">Our platform is designed to help you find the
                  perfect job or the ideal candidate. Join us to discover your next career move or hire top-tier talent.
                </p>
                <div class="mt-8 flex justify-center gap-4 flex-wrap">
                  <button
                    class="flex min-w-[84px] max-w-[480px] cursor-pointer items-center justify-center overflow-hidden rounded-lg h-12 px-6 bg-primary text-white text-base font-bold leading-normal tracking-[0.015em] hover:bg-primary/90 transition-colors">
                    <span class="truncate">Find Your Dream Job</span>
                  </button>
                  <button
                    class="flex min-w-[84px] max-w-[480px] cursor-pointer items-center justify-center overflow-hidden rounded-lg h-12 px-6 bg-accent dark:bg-gray-800 text-gray-800 dark:text-white hover:bg-gray-200 dark:hover:bg-gray-700 text-base font-bold leading-normal tracking-[0.015em] transition-colors">
                    <span class="truncate">Find Top Talent</span>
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
export default {
  name: 'HelloWorld',
  props: {
    msg: String
  }
}
</script>
