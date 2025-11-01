<template>
  <div
    v-if="showReveal"
    class="fixed inset-0 bg-black z-[9999] animate-reveal"
  ></div>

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
</template>

<script setup>
import { ref, onMounted } from 'vue';

const showReveal = ref(false);

onMounted(() => {
  // only play reveal if it's the first time opening the site this session
  const seen = sessionStorage.getItem('revealShown');
  if (!seen) {
    showReveal.value = true;
    sessionStorage.setItem('revealShown', '1');
    setTimeout(() => (showReveal.value = false), 200);
  }
});
</script>
