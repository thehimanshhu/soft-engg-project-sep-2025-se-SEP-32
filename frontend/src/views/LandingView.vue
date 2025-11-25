<template>
  <div
    class="relative w-full min-h-screen overflow-x-hidden bg-white text-zinc-900 font-sans selection:bg-zinc-100 selection:text-zinc-900">



    <svg width="0" height="0" class="absolute">
      <defs>
        <linearGradient id="play-gradient" x1="0%" y1="0%" x2="100%" y2="100%">
          <stop offset="0%" style="stop-color:#27272a" />
          <stop offset="100%" style="stop-color:#71717a" />
        </linearGradient>
      </defs>
    </svg>

    <div class="relative flex flex-col pt-32">

      <section class="max-w-7xl mx-auto px-4 sm:px-6 w-full flex flex-col items-center text-center z-10">

        <div class="animate-stagger-1 opacity-0 translate-y-[30px]">
          <a href="https://github.com/22f3002094/soft-engg-project-sep-2025-se-SEP-32" target="_blank"
            class="group inline-flex items-center justify-center px-3 py-1 border border-zinc-200 rounded-xl bg-white hover:border-zinc-300 hover:shadow-sm transition-all">
            <div class="relative w-2 h-2 mr-2">
              <span class="absolute inset-0 w-2 h-2 rounded-full bg-blue-600"></span>
              <span class="absolute inset-0 w-2 h-2 rounded-full bg-blue-600 animate-ripple-1"></span>
              <span class="absolute inset-0 w-2 h-2 rounded-full bg-blue-600 animate-ripple-2"></span>
            </div>
            <span class="text-xs font-mono text-zinc-500 group-hover:text-zinc-900 tracking-wide">v0.1.0 <span
                class="text-zinc-300 px-1">|</span></span>
            <IconBrandGithub class="w-4 h-4 text-zinc-500 group-hover:text-zinc-900" stroke-width="1.5" />
          </a>
        </div>
        <h1
          class="mt-8 text-5xl sm:text-6xl md:text-7xl font-bold tracking-tight text-transparent bg-clip-text bg-gradient-to-b from-zinc-900 via-zinc-800 to-zinc-500 animate-stagger-2 opacity-0 translate-y-[30px] leading-tight overflow-visible">
          Connecting Talent<br />
          <span class="bg-gradient-to-b from-zinc-500 to-zinc-800 bg-clip-text text-transparent">
            with
            <span
              class="relative inline-block text-transparent bg-clip-text bg-gradient-to-b from-zinc-500 to-zinc-800 pb-2">
              Opportunity.
              <span class="underline-scribble"></span>
            </span>
          </span>
        </h1>
        <div class="mt-8 max-w-2xl animate-stagger-3 opacity-0 translate-y-[30px] px-4">
          <p class="text-lg md:text-xl text-zinc-500 font-light leading-relaxed">
            Experience the future of recruitment. No endless scrolling, just
            <span class="text-zinc-900 font-medium">high-precision matches</span> designed for modern teams.
          </p>
        </div>

        <div
          class="mt-10 animate-stagger-4 opacity-0 translate-y-[30px] flex flex-col sm:flex-row gap-4 w-full sm:w-auto">
          <button @click="goToJobs"
            class="btn-primary h-11 px-8 flex items-center justify-center gap-2 w-full sm:w-auto max-w-xs sm:max-w-none mx-auto sm:mx-0"
            aria-label="Explore jobs">
            <span>Explore Jobs</span>
            <IconArrowRight class="w-4 h-4 opacity-90" stroke-width="2" />
          </button>
        </div>

        <div class="mt-24 w-full max-w-6xl animate-scale-in opacity-0 scale-90 px-4 perspective-1000">
          <div
            class="relative w-full aspect-[16/10] bg-white rounded-xl border border-zinc-200 shadow-2xl overflow-hidden group"
            style="box-shadow: 0 25px 50px -12px rgb(37 99 235 / 0.15), 0 0 80px rgb(37 99 235 / 0.15);">
            <div
              class="absolute top-0 left-0 right-0 h-10 border-b border-zinc-100 bg-zinc-50/50 flex items-center px-4 gap-2 z-20">
              <div class="flex gap-2">
                <div v-for="i in 3" :key="i" class="w-3 h-3 rounded-full bg-zinc-200"></div>
              </div>
            </div>
            <div class="absolute inset-0 top-10 p-6 flex gap-6 opacity-60">
              <div class="w-64 h-full border-r border-dashed border-zinc-200 pr-4 hidden md:flex flex-col gap-3">
                <div class="h-8 w-full bg-zinc-100 rounded"></div>
                <div class="h-4 w-1/2 bg-zinc-50 rounded mt-4"></div>
                <div class="h-4 w-3/4 bg-zinc-50 rounded"></div>
                <div class="h-4 w-2/3 bg-zinc-50 rounded"></div>
              </div>
              <div class="flex-1 flex flex-col gap-4">
                <div class="flex justify-between">
                  <div class="h-8 w-1/3 bg-zinc-100 rounded"></div>
                  <div class="h-8 w-24 bg-zinc-100 rounded"></div>
                </div>
                <div class="grid grid-cols-3 gap-4 h-full">
                  <div
                    class="col-span-2 h-full bg-zinc-50 rounded border border-zinc-100 relative overflow-hidden p-4 space-y-3">
                    <div class="h-2 w-full bg-zinc-200/50 rounded"></div>
                    <div class="h-2 w-5/6 bg-zinc-200/50 rounded"></div>
                    <div class="h-2 w-4/6 bg-zinc-200/50 rounded"></div>
                  </div>
                  <div class="col-span-1 h-full bg-zinc-50 rounded border border-zinc-100"></div>
                </div>
              </div>
            </div>
            <div class="absolute inset-0 flex items-center justify-center z-30">
              <div class="group/play relative cursor-pointer" @click="showVideoModal = true">
                <div
                  class="relative w-24 h-24 rounded-full bg-white/80 backdrop-blur-sm border-2 border-blue-200 ring-4 ring-blue-100 flex items-center justify-center group-hover/play:scale-105 transition-all duration-300">
                  <svg class="w-10 h-10 ml-1" viewBox="0 0 24 24" fill="none">
                    <path d="M5 3L19 12L5 21V3Z" fill="url(#play-gradient)" stroke="url(#play-gradient)"
                      stroke-width="1.5" stroke-linejoin="round" />
                  </svg>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      <section class="w-full mt-24 border-y border-zinc-100 bg-zinc-50/50 py-12 overflow-hidden">
        <div class="max-w-7xl mx-auto px-4 sm:px-6 flex flex-col items-center">
          <p class="text-xs sm:text-sm font-mono text-zinc-400 mb-8 uppercase tracking-widest">Trusted by Industry
            Leaders</p>
          <div class="flex flex-wrap justify-center gap-8 md:gap-20 opacity-30 grayscale">
            <div class="h-6 w-32 bg-zinc-900 rounded"></div>
            <div class="h-6 w-6 bg-zinc-900 rounded-full"></div>
            <div class="h-6 w-24 bg-zinc-900 rounded"></div>
            <div class="h-6 w-6 bg-zinc-900 rotate-45 rounded"></div>
            <div class="h-6 w-28 bg-zinc-900 rounded"></div>
          </div>
        </div>
      </section>

      <section class="max-w-7xl mx-auto px-4 sm:px-6 w-full mt-20 lg:mt-24">
        <div class="mb-12 flex flex-col items-center reveal-on-scroll">
          <h2
            class="text-2xl sm:text-3xl font-bold tracking-tight text-transparent bg-clip-text bg-gradient-to-b from-zinc-900 via-zinc-800 to-zinc-500 mb-4">
            Features</h2>
        </div>

        <div class="grid grid-cols-1 md:grid-cols-3 gap-6 auto-rows-[minmax(240px,auto)]">

          <div
            class="reveal-on-scroll md:col-span-2 relative overflow-hidden p-6 sm:p-8 bg-zinc-50 rounded-2xl border border-zinc-200 flex flex-col justify-between hover:border-zinc-300 transition-colors group cursor-pointer">
            <div class="relative z-10">
              <h3 class="text-base sm:text-lg font-semibold text-zinc-900 tracking-tight">Intelligent Filtering</h3>
              <p class="text-zinc-500 mt-2 text-xs sm:text-sm max-w-sm tracking-tight">Narrow down your search
                effortlessly.</p>
            </div>
            <div class="mt-auto pt-4 w-64 space-y-3 opacity-60 group-hover:opacity-100 transition-opacity">
              <div class="w-full h-1 bg-zinc-200 rounded relative">
                <div
                  class="absolute left-[70%] top-1/2 -translate-y-1/2 w-3 h-3 bg-zinc-400 rounded-full border-2 border-white">
                </div>
              </div>
              <div class="w-full h-1 bg-zinc-200 rounded relative">
                <div
                  class="absolute left-[30%] top-1/2 -translate-y-1/2 w-3 h-3 bg-zinc-800 rounded-full border-2 border-white">
                </div>
              </div>
              <div class="w-full h-1 bg-zinc-200 rounded relative">
                <div
                  class="absolute left-[50%] top-1/2 -translate-y-1/2 w-3 h-3 bg-zinc-400 rounded-full border-2 border-white">
                </div>
              </div>
            </div>
          </div>

          <div
            class="reveal-on-scroll md:col-span-1 md:row-span-2 relative overflow-hidden p-6 sm:p-8 bg-zinc-50 rounded-2xl border border-zinc-200 flex flex-col justify-between group hover:border-zinc-300 transition-colors cursor-pointer">
            <div>
              <h3 class="text-base sm:text-lg font-semibold text-zinc-900 tracking-tight">Analytics</h3>
              <p class="text-zinc-500 mt-2 text-xs sm:text-sm tracking-tight">Visualize your pipeline velocity.</p>
            </div>
            <div
              class="flex items-end justify-between gap-1 h-32 mt-4 px-2 opacity-60 group-hover:opacity-100 transition-opacity">
              <div class="w-full bg-zinc-300 rounded-t-sm h-[30%]"></div>
              <div class="w-full bg-zinc-300 rounded-t-sm h-[50%]"></div>
              <div class="w-full bg-zinc-300 rounded-t-sm h-[40%]"></div>
              <div class="w-full bg-zinc-300 rounded-t-sm h-[70%]"></div>
              <div class="w-full bg-zinc-300 rounded-t-sm h-[50%]"></div>
              <div class="w-full bg-zinc-300 rounded-t-sm h-[85%]"></div>
              <div class="w-full bg-zinc-300 rounded-t-sm h-[60%]"></div>
            </div>
          </div>

          <div
            class="reveal-on-scroll relative overflow-hidden p-6 sm:p-8 bg-zinc-50 rounded-2xl border border-zinc-200 hover:border-zinc-300 transition-colors group flex flex-col justify-between cursor-pointer">
            <div>
              <h3 class="text-base sm:text-lg font-semibold text-zinc-900 tracking-tight">Secure Vault</h3>
              <p class="text-zinc-500 mt-2 text-xs sm:text-sm tracking-tight">Encrypted data protection.</p>
            </div>
            <div class="mt-8 flex justify-start opacity-50 group-hover:opacity-80 transition-opacity">
              <IconLockFilled class="w-12 h-12 text-zinc-400" />
            </div>
          </div>

          <div
            class="reveal-on-scroll relative overflow-hidden p-6 sm:p-8 bg-zinc-50 rounded-2xl border border-zinc-200 hover:border-zinc-300 transition-colors group flex flex-col justify-between cursor-pointer">
            <div>
              <h3 class="text-base sm:text-lg font-semibold text-zinc-900 tracking-tight">Team Sync</h3>
              <p class="text-zinc-500 mt-2 text-xs sm:text-sm tracking-tight">Collaborative hiring decisions.</p>
            </div>
            <div class="mt-auto flex -space-x-3 opacity-60 group-hover:opacity-100 transition-opacity pt-4">
              <div class="w-8 h-8 rounded-full bg-zinc-300 border-2 border-white"></div>
              <div class="w-8 h-8 rounded-full bg-zinc-400 border-2 border-white"></div>
              <div class="w-8 h-8 rounded-full bg-zinc-800 border-2 border-white"></div>
              <div
                class="w-8 h-8 rounded-full bg-white border-2 border-zinc-200 flex items-center justify-center text-[10px] text-zinc-500 font-mono">
                +4</div>
            </div>
          </div>

        </div>
      </section>


      <section class="max-w-3xl mx-auto px-4 sm:px-6 w-full mt-20 lg:mt-32">
        <h2 class="text-xs sm:text-sm font-mono text-zinc-400 mb-6 uppercase tracking-widest">F.A.Q</h2>
        <div class="doc-accordion space-y-0 border-t border-zinc-200">
          <Disclosure as="div" v-for="(item, index) in faqItems" :key="index" v-slot="{ open }"
            class="accordion-item reveal-on-scroll border-b border-zinc-200">
            <DisclosureButton
              class="disclosure-button w-full py-6 flex items-baseline justify-between text-left focus:outline-none px-2 group">
              <div class="flex gap-4 pr-4">
                <span class="accordion-label font-mono text-xs text-zinc-400 pt-1">0{{ index + 1 }}</span>
                <span class="text-lg text-zinc-700 group-hover:text-zinc-900 transition-colors">{{ item.q }}</span>
              </div>
              <svg class="w-5 h-5 text-zinc-400 flex-shrink-0 transition-transform duration-300"
                :class="{ 'rotate-45': open }" fill="none" stroke="currentColor" viewBox="0 0 24 24" stroke-width="2">
                <path stroke-linecap="round" stroke-linejoin="round" d="M12 4v16m8-8H4"></path>
              </svg>
            </DisclosureButton>
            <DisclosurePanel class="disclosure-panel pb-8 pl-10 pr-4 text-zinc-500 leading-relaxed">
              {{ item.a }}
            </DisclosurePanel>
          </Disclosure>
        </div>
      </section>

      <section class="reveal-on-scroll w-full mt-20 py-20 border-t border-zinc-200 text-center">
        <div class="max-w-2xl mx-auto px-4 sm:px-6">
          <h2
            class="text-2xl sm:text-3xl font-bold tracking-tight text-transparent bg-clip-text bg-gradient-to-b from-zinc-900 via-zinc-800 to-zinc-500 mb-4">
            Ready to get started?</h2>
          <p class="text-sm sm:text-base text-zinc-500 mb-8">Join thousands of companies hiring better, faster, and
            smarter.</p>
          <div class="flex flex-col sm:flex-row justify-center items-center gap-4">
            <button @click="goToJobs"
              class="btn-primary h-11 px-8 flex items-center justify-center gap-2 w-full sm:w-auto max-w-xs sm:max-w-none mx-auto sm:mx-0"
              aria-label="Find your dream job">
              <span>Start for free</span>
              <IconArrowRight class="w-4 h-4 opacity-90" stroke-width="2" />
            </button>
          </div>
        </div>
      </section>

      <footer class="w-full bg-zinc-100 border-t border-zinc-200 mt-20 lg:mt-40">
        <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-10 py-12 lg:py-16">

          <div class="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-4 sm:gap-6 md:gap-10 mb-12 md:mb-16">

            <div class="md:col-span-3 lg:col-span-2 lg:pr-8">
              <router-link to="/" class="flex items-center mb-6">
                <img src="/favicon.svg" alt="Logo" class="w-4 h-4 mr-1" />
                <span class="text-xl font-display font-semibold leading-tight tracking-ultra-tight overflow-visible relative -top-[3px] text-transparent bg-clip-text bg-gradient-to-b from-zinc-900 via-zinc-800 to-zinc-500"><span
                    >gen</span><span>hire</span></span>
              </router-link>
              <p class="text-zinc-500 text-sm leading-relaxed mb-6 max-w-xs">
                The recruiting platform for teams that care about craft, culture, and code quality.
              </p>

              <div
                class="flex items-center gap-2 text-xs font-display text-zinc-500 border border-zinc-200 rounded-lg px-3 py-2 w-fit">
                <span class="relative flex h-2 w-2">
                  <span
                    class="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75"></span>
                  <span class="relative inline-flex rounded-full h-2 w-2 bg-emerald-500"></span>
                </span>
                All systems normal
              </div>
            </div>

            <div>
              <h3 class="text-xs font-semibold text-zinc-900 uppercase tracking-wider mb-4">Product</h3>
              <ul class="space-y-3 text-sm text-zinc-500">
                <li><a href="#" class="hover:text-zinc-900 transition-colors">Features</a></li>
                <li><a href="#" class="hover:text-zinc-900 transition-colors">Changelog</a></li>
                <li><a href="#" class="hover:text-zinc-900 transition-colors">Integrations</a></li>
                <li><a href="#" class="hover:text-zinc-900 transition-colors">Pricing</a></li>
              </ul>
            </div>

            <div>
              <h3 class="text-xs font-semibold text-zinc-900 uppercase tracking-wider mb-4">Company</h3>
              <ul class="space-y-3 text-sm text-zinc-500">
                <li><a href="#" class="hover:text-zinc-900 transition-colors">About</a></li>
                <li><a href="#" class="hover:text-zinc-900 transition-colors">Careers</a></li>
                <li><a href="#" class="hover:text-zinc-900 transition-colors">Blog</a></li>
                <li><a href="#" class="hover:text-zinc-900 transition-colors">Contact</a></li>
              </ul>
            </div>

            <div>
              <h3 class="text-xs font-semibold text-zinc-900 uppercase tracking-wider mb-4">Resources</h3>
              <ul class="space-y-3 text-sm text-zinc-500">
                <li><a href="#" class="hover:text-zinc-900 transition-colors">Documentation</a></li>
                <li><a href="#" class="hover:text-zinc-900 transition-colors">API Reference</a></li>
                <li><a href="#" class="hover:text-zinc-900 transition-colors">Community</a></li>
                <li><a href="#" class="hover:text-zinc-900 transition-colors">Help Center</a></li>
              </ul>
            </div>

            <div>
              <h3 class="text-xs font-semibold text-zinc-900 uppercase tracking-wider mb-4">Legal</h3>
              <ul class="space-y-3 text-sm text-zinc-500">
                <li><a href="#" class="hover:text-zinc-900 transition-colors">Privacy Policy</a></li>
                <li><a href="#" class="hover:text-zinc-900 transition-colors">Terms of Service</a></li>
                <li><a href="https://github.com/22f3002094/soft-engg-project-sep-2025-se-SEP-32" target="_blank"
                    class="hover:text-zinc-900 transition-colors flex items-center gap-2">
                    GitHub
                    <svg width="10" height="10" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"
                      stroke-linecap="round" stroke-linejoin="round">
                      <line x1="7" y1="17" x2="17" y2="7"></line>
                      <polyline points="7 7 17 7 17 17"></polyline>
                    </svg>
                  </a></li>
              </ul>
            </div>
          </div>

          <div class="border-t border-zinc-100 pt-8 flex flex-col md:flex-row items-center justify-between gap-4">
            <p class="text-xs text-zinc-400">© 2025 Genhire. All rights reserved.</p>

            <div class="flex items-center gap-6">
              <a href="#" class="w-5 h-5 bg-zinc-200 rounded-sm hover:bg-zinc-800 transition-colors"></a>
              <a href="#" class="w-5 h-5 bg-zinc-200 rounded-full hover:bg-zinc-800 transition-colors"></a>
            </div>
          </div>
        </div>
      </footer>

    </div>

    <!-- Video Modal -->
    <TransitionRoot appear :show="showVideoModal" as="template">
      <Dialog as="div" @close="showVideoModal = false" class="relative z-50">
        <TransitionChild as="template" enter="ease-out duration-300" enter-from="opacity-0" enter-to="opacity-100"
          leave="ease-in duration-200" leave-from="opacity-100" leave-to="opacity-0">
          <div class="fixed inset-0 bg-black/50 backdrop-blur-sm" />
        </TransitionChild>

        <div class="fixed inset-0 overflow-y-auto">
          <div class="flex min-h-full items-center justify-center p-4">
            <TransitionChild as="template" enter="ease-out duration-300" enter-from="opacity-0 scale-95"
              enter-to="opacity-100 scale-100" leave="ease-in duration-200" leave-from="opacity-100 scale-100"
              leave-to="opacity-0 scale-95">
              <DialogPanel class="relative w-full max-w-4xl bg-black rounded-xl overflow-hidden">
                <button @click="showVideoModal = false"
                  class="absolute top-4 right-4 z-10 p-2 rounded-full bg-white backdrop-blur-sm text-black transition-all duration-200"
                  aria-label="Close modal">
                  <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24" stroke-width="2">
                    <path stroke-linecap="round" stroke-linejoin="round" d="M6 18L18 6M6 6l12 12"></path>
                  </svg>
                </button>
                <div class="aspect-video bg-black">
                  <iframe width="100%" height="100%"
                    src="https://www.youtube.com/embed/J---aiyznGQ?autoplay=1&controls=1&modestbranding=1&rel=0&showinfo=0&iv_load_policy=3"
                    title="Video player" frameborder="0"
                    allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share"
                    allowfullscreen>
                  </iframe>
                </div>
              </DialogPanel>
            </TransitionChild>
          </div>
        </div>
      </Dialog>
    </TransitionRoot>
  </div>
</template>

<script setup>
import { onMounted, ref } from 'vue';
import { useRouter } from 'vue-router';
import { Disclosure, DisclosureButton, DisclosurePanel, Dialog, DialogPanel, TransitionRoot, TransitionChild } from '@headlessui/vue';
import { IconLockFilled, IconArrowRight, IconBrandGithub } from '@tabler/icons-vue';

const router = useRouter();
const showVideoModal = ref(false);

const faqItems = [
  { q: "How does the matching algorithm work?", a: "We analyze over 50 data points per candidate profile, focusing on project history, code quality, and soft skills rather than just resume keywords. This ensures a higher relevance for every match." },
  { q: "Is it free for job seekers?", a: "Yes. Creating a profile, browsing jobs, and applying is completely free for all candidates. We monetize through employer subscriptions only." },
  { q: "Can I integrate with my existing ATS?", a: "We support direct integration with Greenhouse, Lever, and Ashby. Custom Webhooks are available for Enterprise plans to connect with any proprietary system." },
  { q: "What is the verification process?", a: "Every candidate passes a manual review of their portfolio and a brief code challenge before going live on the platform. We verify identity and work history." }
];

const goToJobs = () => {
  router.push('/explore');
};

const setupScrollAnimation = () => {
  if (!window.IntersectionObserver) return;
  const observer = new IntersectionObserver((entries) => {
    entries.forEach((entry) => {
      if (entry.isIntersecting) {
        entry.target.classList.add('is-visible');
        observer.unobserve(entry.target);
      }
    });
  }, { threshold: 0.1, rootMargin: "0px 0px -50px 0px" });

  document.querySelectorAll('.reveal-on-scroll').forEach((el) => observer.observe(el));
};

onMounted(() => {
  requestAnimationFrame(() => setupScrollAnimation());
});
</script>

<style scoped>
.reveal-on-scroll {
  opacity: 0;
  transform: translateY(30px);
  transition: opacity 0.7s cubic-bezier(0.34, 1.56, 0.64, 1), transform 0.7s cubic-bezier(0.34, 1.56, 0.64, 1);
  will-change: opacity, transform;
}

.reveal-on-scroll.is-visible {
  opacity: 1;
  transform: translateY(0);
}

.perspective-1000 {
  perspective: 1000px;
}

.btn-primary {
  @apply bg-blue-600 text-white rounded-full font-medium text-sm;

  position: relative;
  box-shadow:
    0 1px 2px rgba(0, 0, 0, 0.1),
    inset 0 1px 1px rgba(255, 255, 255, 0.25);

  transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1);
}

.btn-primary:hover {
  @apply bg-blue-500;
  transform: translateY(-1px);
  box-shadow:
    0 4px 12px rgb(37 99 235 / 0.3),
    inset 0 1px 1px rgba(255, 255, 255, 0.3);
}

.btn-primary:active {
  transform: translateY(-1px) scale(0.98);
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

@keyframes ripple-1 {
  0% {
    transform: scale(1);
    opacity: 1;
  }

  100% {
    transform: scale(1.5);
    opacity: 0;
  }
}

@keyframes ripple-2 {
  0% {
    transform: scale(1);
    opacity: 1;
  }

  100% {
    transform: scale(2);
    opacity: 0;
  }
}

.animate-ripple-1 {
  animation: ripple-1 2s cubic-bezier(0.4, 0, 0.6, 1) infinite;
}

.animate-ripple-2 {
  animation: ripple-2 2s cubic-bezier(0.4, 0, 0.6, 1) infinite 0.5s;
}

.underline-scribble {
  position: absolute;
  left: 0;
  right: 0;
  bottom: -6px;
  height: 12px;
  z-index: -1;
  @apply bg-primary;
  -webkit-mask-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 200 9' preserveAspectRatio='none'%3E%3Cpath d='M2.00025 6.99997C25.3336 9.66664 77.0003 10.5 198 1.49998' stroke='black' stroke-width='3' fill='none' stroke-linecap='round'/%3E%3C/svg%3E");
  mask-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 200 9' preserveAspectRatio='none'%3E%3Cpath d='M2.00025 6.99997C25.3336 9.66664 77.0003 10.5 198 1.49998' stroke='black' stroke-width='3' fill='none' stroke-linecap='round'/%3E%3C/svg%3E");
  -webkit-mask-size: 100% 100%;
  mask-size: 100% 100%;
  -webkit-mask-repeat: no-repeat;
  mask-repeat: no-repeat;
}
</style>