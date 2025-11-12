<template>
  <li class="relative">
    <Menu as="div" class="relative" portal>
      <AppTooltip v-if="collapsed" text="Notifications">
        <MenuButton
          :class="[
            'flex items-center rounded-full gap-2.5 px-3 py-2.5 transition-colors font-display text-sm w-full relative',
            'text-neutral-600 dark:text-neutral-400 hover:text-neutral-900 dark:hover:text-white hover:bg-gray-200/60 dark:hover:bg-neutral-800/60',
          ]"
        >
          <div class="relative shrink-0">
            <IconBell class="w-5 h-5 ml-[1.5px]" stroke-width="1.75" />
            <transition name="fade">
              <div
                v-if="notificationStore.unreadCount > 0"
                class="absolute top-0 right-0 w-2 h-2 bg-red-500 rounded-full"
              />
            </transition>
          </div>
          <span v-if="!collapsed">Notifications</span>
        </MenuButton>
      </AppTooltip>

      <MenuButton
        v-if="!collapsed"
        :class="[
          'flex items-center rounded-full gap-2.5 px-3 py-2.5 transition-colors font-display text-sm w-full relative',
          'text-neutral-600 dark:text-neutral-400 hover:text-neutral-900 dark:hover:text-white hover:bg-gray-200/60 dark:hover:bg-neutral-800/60',
        ]"
      >
        <div class="relative shrink-0">
          <IconBell class="w-5 h-5 ml-[1.5px]" stroke-width="1.75" />
          <transition name="fade">
            <div
              v-if="notificationStore.unreadCount > 0"
              class="absolute top-0 right-0 w-2 h-2 bg-red-500 rounded-full"
            />
          </transition>
        </div>
        <span>Notifications</span>
      </MenuButton>

      <transition
        enter-active-class="transition duration-100 ease-out"
        enter-from-class="scale-95 opacity-0"
        enter-to-class="scale-100 opacity-100"
        leave-active-class="transition duration-75 ease-in"
        leave-from-class="scale-100 opacity-100"
        leave-to-class="scale-95 opacity-0"
      >
        <MenuItems
          :class="[
            'absolute z-[100] bg-white dark:bg-neutral-900 border border-neutral-200 dark:border-neutral-700 rounded-xl shadow-lg w-[360px] overflow-hidden',
            collapsed ? 'right-0 translate-x-full mr-2' : 'left-4',
            'bottom-full mb-2',
          ]"
        >
          <div class="flex flex-col h-full max-h-[500px]">
            <div
              class="px-4 py-3 border-b border-neutral-200 dark:border-neutral-700 flex items-center justify-between"
            >
              <h3 class="text-sm font-semibold text-neutral-900 dark:text-white">
                Notifications
              </h3>
              <button
                v-if="notificationStore.unreadCount > 0"
                @click="notificationStore.markAllAsRead"
                class="text-xs font-medium text-primary hover:text-primary/80 transition-colors"
              >
                Mark all read
              </button>
            </div>

            <div class="flex-1 overflow-y-auto px-3 py-2 space-y-1">
              <div
                v-if="
                  notificationStore.recentNotifications.length === 0
                "
                class="px-4 py-8 text-center"
              >
                <p
                  class="text-sm text-neutral-500 dark:text-neutral-400"
                >
                  No notifications
                </p>
              </div>
              <MenuItem
                v-for="notif in notificationStore.recentNotifications"
                :key="notif.id"
                v-slot="{ active }"
              >
                <button
                  :class="[
                    'flex items-start gap-2.5 px-3 py-1.5 w-full transition-all text-left rounded-lg',
                    active || !notif.read
                      ? 'bg-blue-50 dark:bg-blue-950/20'
                      : 'hover:bg-neutral-100 dark:hover:bg-neutral-800',
                  ]"
                  @click="markAsReadAndNavigate(notif)"
                >
                  <div class="flex-1 min-w-0 py-0.5">
                    <p
                      class="text-xs font-medium text-neutral-900 dark:text-white leading-snug"
                    >
                      {{ notif.title }}
                    </p>
                    <p
                      class="text-xs text-neutral-600 dark:text-neutral-400 mt-1"
                    >
                      {{ notif.message }}
                    </p>
                    <p
                      class="text-xs text-neutral-500 dark:text-neutral-500 mt-1"
                    >
                      {{ formatTime(notif.timestamp) }}
                    </p>
                  </div>
                </button>
              </MenuItem>
            </div>

            <div
              class="p-3 border-t border-neutral-200 dark:border-neutral-700"
            >
              <router-link
                to="/notifications"
                class="flex items-center justify-center gap-2 w-full px-4 py-2 text-sm font-medium text-primary hover:text-primary/80 transition-colors"
              >
                View all notifications
                <IconArrowRight class="w-4 h-4" stroke-width="1.75" />
              </router-link>
            </div>
          </div>
        </MenuItems>
      </transition>
    </Menu>
  </li>
</template>

<script>
import { useNotificationStore } from '../stores/notificationStore';
import { Menu, MenuButton, MenuItems, MenuItem } from '@headlessui/vue';
import {
  IconBell,
  IconArrowRight,
} from '@tabler/icons-vue';
import AppTooltip from './AppTooltip.vue';

export default {
  name: 'NotificationBell',
  components: {
    Menu,
    MenuButton,
    MenuItems,
    MenuItem,
    IconBell,
    IconArrowRight,
    AppTooltip,
  },
  props: {
    collapsed: {
      type: Boolean,
      default: false,
    },
  },
  computed: {
    notificationStore: () => useNotificationStore(),
  },
  methods: {
    formatTime(timestamp) {
      const date = new Date(timestamp);
      const now = new Date();
      const diffMs = now - date;
      const diffMins = Math.floor(diffMs / 60000);
      const diffHours = Math.floor(diffMins / 60);
      const diffDays = Math.floor(diffHours / 24);

      if (diffMins < 1) return 'just now';
      if (diffMins < 60) return `${diffMins}m ago`;
      if (diffHours < 24) return `${diffHours}h ago`;
      if (diffDays < 7) return `${diffDays}d ago`;

      return date.toLocaleDateString('en-US', {
        month: 'short',
        day: 'numeric',
      });
    },
    markAsReadAndNavigate(notif) {
      this.notificationStore.markAsRead(notif.id);
      if (notif.actionUrl) {
        this.$router.push(notif.actionUrl);
      }
    },
  },
};
</script>

<style scoped>
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.2s;
}
.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}
</style>
