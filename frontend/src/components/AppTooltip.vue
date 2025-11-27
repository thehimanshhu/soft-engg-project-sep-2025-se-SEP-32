<template>
  <div
    ref="trigger"
    class="relative inline-flex"
    @mouseenter="showTooltip"
    @mouseleave="hideTooltip"
  >
    <slot />
  </div>

  <teleport to="body">
    <transition name="fade">
      <div
        v-if="show"
        :style="tooltipStyle"
        class="fixed bg-neutral-900 text-white text-sm font-medium tracking-wider px-3 py-2 rounded-lg shadow-lg pointer-events-none select-none whitespace-nowrap z-[1000]"
      >
        {{ text }}
      </div>
    </transition>
  </teleport>
</template>

<script>
export default {
  name: 'AppTooltip',
  props: {
    text: String,
  },
  data() {
    return {
      show: false,
      tooltipStyle: {},
    };
  },
  methods: {
    showTooltip() {
      this.show = true;
      this.$nextTick(() => {
        const rect = this.$refs.trigger.getBoundingClientRect();
        this.tooltipStyle = {
          left: rect.right + 8 + 'px',
          top: rect.top + rect.height / 2 - 12 + 'px',
        };
      });
    },
    hideTooltip() {
      this.show = false;
    },
  },
};
</script>

<style scoped>
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.1s ease;
}
.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}
</style>
