<template>
  <div class="flex items-center justify-center min-h-screen">
    <div class="loader-icon w-10 h-10 opacity-30">
      <img src="/favicon.svg" alt="Loading" />
    </div>
  </div>
</template>

<script>
export default {
  name: 'LoadingSpinner',
  props: {
    message: {
      type: String,
      default: 'Loading...',
    },
  },
};
</script>

<style scoped>
.loader-icon {
  animation: smooth-spin 2s cubic-bezier(0.4, 0.1, 0.6, 0.9) infinite;
}

@keyframes smooth-spin {
  0% {
    transform: rotate(0deg);
  }
  100% {
    transform: rotate(360deg);
  }
}

img {
  filter: grayscale(100%);
}
</style>
