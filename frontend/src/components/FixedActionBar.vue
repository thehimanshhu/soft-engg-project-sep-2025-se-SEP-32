<template>
  <div
    class="fixed bottom-0 left-0 right-0 w-full flex justify-center pointer-events-auto py-8 bg-gradient-to-t from-background-light via-background-light/80 to-transparent dark:from-background-dark dark:via-background-dark/80 dark:to-transparent z-30"
  >
    <div class="flex gap-3">
      <slot></slot>
    </div>
  </div>
</template>

<script>
export default {
  name: 'FixedActionBar',
};
</script>
