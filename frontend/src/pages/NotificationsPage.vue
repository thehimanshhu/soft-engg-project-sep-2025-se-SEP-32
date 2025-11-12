<template>
  <div class="bg-background-light dark:bg-background-dark min-h-screen">
    <div class="max-w-3xl mx-auto px-4 sm:px-6 lg:px-8 pt-6 pb-12">
      <!-- Header Section -->
      <div class="mb-8">
        <h1 class="heading-1 mb-2">Notifications</h1>
      </div>

      <!-- Filters -->
      <div
        class="flex items-center gap-2 mb-8 pb-4 border-b border-gray-200 dark:border-gray-700"
      >
        <button
          v-for="filter in filters"
          :key="filter"
          @click="activeFilter = filter"
          :class="[
            'px-4 py-2 rounded-full text-sm font-medium transition-all duration-200',
            activeFilter === filter
              ? 'bg-primary text-white shadow-sm'
              : 'bg-gray-100 dark:bg-gray-800 text-gray-700 dark:text-gray-300 hover:bg-gray-200 dark:hover:bg-gray-700',
          ]"
        >
          {{ filter }}
          <span
            v-if="filter === 'Unread' && notificationStore.unreadCount > 0"
            class="ml-1 px-1.5 py-0.5 text-xs bg-gray-200 dark:bg-gray-700 text-gray-800 dark:text-gray-200 rounded-full font-mono"
          >
            {{
              notificationStore.unreadCount > 99
                ? '99+'
                : notificationStore.unreadCount
            }}
          </span>
        </button>
        <button
          v-if="notificationStore.unreadCount > 0"
          @click="notificationStore.markAllAsRead"
          class="ml-auto text-sm font-medium text-primary hover:text-blue-700 dark:hover:text-blue-300 transition-colors"
        >
          Mark all as read
        </button>
      </div>

      <!-- Empty State -->
      <div v-if="filteredNotifications.length === 0" class="text-center py-16">
        <IconMailbox
          class="w-16 h-16 text-gray-300 dark:text-gray-700 mx-auto mb-4"
        />
        <h3 class="text-lg font-semibold text-gray-900 dark:text-white mb-2">
          {{
            activeFilter === 'Unread' ? 'All caught up' : 'No notifications yet'
          }}
        </h3>
        <p class="text-gray-600 dark:text-gray-400">
          {{
            activeFilter === 'Unread'
              ? 'You have no unread notifications'
              : 'When you get notifications, they will appear here'
          }}
        </p>
      </div>

      <!-- Notifications Timeline -->
      <div v-else class="space-y-0">
        <!-- Group by date -->
        <div v-for="(group, dateKey) in groupedNotifications" :key="dateKey">
          <!-- Date Header -->
          <div
            class="sticky top-0 z-10 bg-gradient-to-b from-background-light from-50% to-transparent dark:from-background-dark mb-3 py-2"
          >
            <h3
              class="text-xs font-semibold text-gray-500 dark:text-gray-400 uppercase tracking-wider"
            >
              {{ dateKey }}
            </h3>
          </div>

          <!-- Notifications in this group -->
          <div class="space-y-0">
            <button
              v-for="(notif, index) in group"
              :key="notif.id"
              @click="handleNotificationClick(notif)"
              :class="[
                'w-full text-left px-4 py-2.5 transition-all duration-200 flex items-start gap-3',
                'group hover:bg-gray-50/50 dark:hover:bg-gray-800/30',
                // Add divider except for last item in group
                index < group.length - 1
                  ? 'border-b border-gray-100 dark:border-gray-800'
                  : '',
              ]"
            >
              <!-- Avatar Circle -->
              <div class="shrink-0 mt-0.5">
                <div
                  :class="[
                    'w-2.5 h-2.5 rounded-full',
                    notif.read ? 'bg-gray-300 dark:bg-gray-600' : 'bg-primary',
                  ]"
                />
              </div>

              <!-- Content -->
              <div class="flex-1 min-w-0">
                <h3
                  :class="[
                    'font-medium leading-snug mb-0.5',
                    notif.read
                      ? 'text-sm text-gray-700 dark:text-gray-300'
                      : 'text-sm text-gray-900 dark:text-white',
                  ]"
                >
                  {{ notif.title }}
                </h3>

                <p
                  :class="[
                    'text-xs line-clamp-2 mb-1',
                    notif.read
                      ? 'text-gray-500 dark:text-gray-500'
                      : 'text-gray-600 dark:text-gray-400',
                  ]"
                >
                  {{ notif.message }}
                </p>

                <time class="text-xs text-gray-400 dark:text-gray-600">
                  {{ formatTime(notif.timestamp) }}
                </time>
              </div>

              <!-- Delete Button -->
              <div
                @click.stop="deleteNotification(notif.id)"
                class="opacity-0 group-hover:opacity-100 text-gray-300 hover:text-red-600 dark:hover:text-red-400 transition-all shrink-0 mt-0.5 cursor-pointer"
              >
                <IconX class="w-3.5 h-3.5" stroke-width="2.5" />
              </div>
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { useNotificationStore } from '../stores/notificationStore';
import { computed, ref } from 'vue';
import { toast } from 'vue-sonner';
import { IconMailbox, IconX } from '@tabler/icons-vue';

export default {
  name: 'NotificationsPage',
  components: {
    IconMailbox,
    IconX,
  },
  setup() {
    const notificationStore = useNotificationStore();
    const activeFilter = ref('All');
    const filters = ['All', 'Unread'];

    const filteredNotifications = computed(() => {
      if (activeFilter.value === 'Unread') {
        return notificationStore.filteredNotifications.filter((n) => !n.read);
      }
      return notificationStore.filteredNotifications;
    });

    const groupedNotifications = computed(() => {
      const grouped = {};
      const now = new Date();

      filteredNotifications.value.forEach((notif) => {
        const date = new Date(notif.timestamp);
        let dateKey = '';

        // Calculate days difference
        const diffTime = now - date;
        const diffDays = Math.floor(diffTime / (1000 * 60 * 60 * 24));

        if (diffDays === 0) {
          dateKey = 'Today';
        } else if (diffDays === 1) {
          dateKey = 'Yesterday';
        } else if (diffDays <= 7) {
          dateKey = 'This Week';
        } else if (diffDays <= 30) {
          dateKey = 'This Month';
        } else {
          dateKey = 'Earlier';
        }

        if (!grouped[dateKey]) {
          grouped[dateKey] = [];
        }
        grouped[dateKey].push(notif);
      });

      // Sort groups in correct order
      const order = [
        'Today',
        'Yesterday',
        'This Week',
        'This Month',
        'Earlier',
      ];
      const sorted = {};
      order.forEach((key) => {
        if (grouped[key]) {
          sorted[key] = grouped[key];
        }
      });

      return sorted;
    });

    const formatTime = (timestamp) => {
      const date = new Date(timestamp);
      const now = new Date();
      const diffMs = now - date;
      const diffMins = Math.floor(diffMs / 60000);
      const diffHours = Math.floor(diffMs / 3600000);
      const diffDays = Math.floor(diffMs / 86400000);

      if (diffMins < 1) return 'just now';
      if (diffMins < 60) return `${diffMins}m ago`;
      if (diffHours < 24) return `${diffHours}h ago`;
      if (diffDays < 7) return `${diffDays}d ago`;

      return date.toLocaleDateString('en-US', {
        month: 'short',
        day: 'numeric',
      });
    };

    const handleNotificationClick = (notif) => {
      if (!notif.read) {
        notificationStore.markAsRead(notif.id);
      }
      if (notif.actionUrl) {
        this.$router.push(notif.actionUrl);
      }
    };

    const deleteNotification = (notifId) => {
      notificationStore.deleteNotification(notifId);
      toast.success('Notification deleted');
    };

    return {
      notificationStore,
      activeFilter,
      filters,
      filteredNotifications,
      groupedNotifications,
      formatTime,
      handleNotificationClick,
      deleteNotification,
    };
  },
};
</script>
