<script setup>
import { IconUser } from '@tabler/icons-vue'

defineProps({
  size: {
    type: String,
    default: 'md', // sm, md, lg
  },
  variant: {
    type: String,
    default: 'default', // default, muted
  },
})

const sizeClasses = {
  sm: 'w-8 h-8',
  md: 'w-10 h-10',
  lg: 'w-12 h-12',
}

const iconSizes = {
  sm: 4,
  md: 5,
  lg: 6,
}

const bgClasses = {
  default: 'bg-blue-500 text-white',
  muted: 'bg-gray-300 dark:bg-gray-600 text-gray-700 dark:text-gray-300',
}
</script>

<template>
  <div
    :class="[
      'rounded-full flex items-center justify-center flex-shrink-0',
      bgClasses[variant],
      sizeClasses[size],
    ]"
  >
    <IconUser :class="`w-${iconSizes[size]} h-${iconSizes[size]}`" :stroke-width="2" />
  </div>
</template>
