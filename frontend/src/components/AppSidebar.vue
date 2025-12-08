<template>
  <!-- Desktop Sidebar -->
  <aside
    ref="sidebarRef"
    :class="[
      'hidden md:flex flex-col select-none h-screen fixed top-0 left-0 z-40 bg-white dark:bg-neutral-900',
      'text-neutral-800 dark:text-neutral-200',
      'transition-[width] duration-300 ease-in-out',
      collapsed ? 'w-16' : 'w-64',
      'border-r border-neutral-200 dark:border-neutral-800',
      collapsed ? 'cursor-e-resize' : 'cursor-default',
      'group',
    ]"
    @click.prevent="() => expandSidebar()"
  >
    <div class="flex flex-col justify-between flex-1">
      <div
        class="h-[64px] px-2 flex items-center justify-between relative group/header"
        @click.stop
      >
        <div v-if="!collapsed" class="absolute bottom-0 left-3 right-3 border-b border-dashed border-neutral-200 dark:border-neutral-800"></div>
        <router-link
           to="/"
           class="flex items-center gap-3 pl-3"
           @click.prevent="toggleCollapse"
         >
           <img src="/favicon.svg" alt="GenHire" class="w-6 h-6 shrink-0" />
           <transition name="fade">
             <span
               v-if="!collapsed"
               class="text-xl font-display font-semibold leading-tight tracking-ultra-tight overflow-visible relative -top-[3px] text-transparent bg-clip-text bg-gradient-to-b from-zinc-900 via-zinc-800 to-zinc-500"
             >
               <span>gen</span><span>hire</span>
             </span>
           </transition>
         </router-link>
        <button
          v-if="!collapsed"
          @click.stop="toggleCollapse"
          :class="[
            'p-2 hover:bg-neutral-100 dark:hover:bg-neutral-800 rounded-md transition-all duration-200 flex items-center justify-center',
            'cursor-w-resize',
          ]"
        >
          <IconLayoutSidebar
            class="w-5 h-5 text-neutral-400 dark:text-neutral-400"
          />
        </button>
      </div>
      <nav class="flex-1 overflow-y-auto pt-2 px-2">
        <ul :class="['flex flex-col gap-1.5']" @click.stop>
          <li v-for="item in navItems" :key="item.key" class="relative">
            <AppTooltip v-if="collapsed" :text="item.label">
              <router-link :to="item.to" :class="getNavItemClasses(item.key)">
                <component
                  :is="item.icon"
                  :class="getNavItemIconClasses(item.key)"
                  stroke-width="1.75"
                />
              </router-link>
            </AppTooltip>
            <router-link
              v-else
              :to="item.to"
              :class="getNavItemClasses(item.key)"
            >
              <component
                :is="item.icon"
                :class="getNavItemIconClasses(item.key)"
                stroke-width="1.75"
              />
              <span>{{ item.label }}</span>
            </router-link>
          </li>
        </ul>
      </nav>

      <!-- Controls Section -->
      <div class="py-2 px-2 mb-1 relative">
        <div v-if="!collapsed" class="absolute top-0 left-3 right-3 border-t border-dashed border-neutral-200 dark:border-neutral-800"></div>
        <ul class="flex flex-col gap-1.5" @click.stop>
          <!-- Notifications -->
          <!-- <NotificationBell :collapsed="collapsed" /> -->

          <!-- Support -->
          <!-- TODO: Add support page/modal implementation -->
          <li class="relative">
            <AppTooltip v-if="collapsed" text="Support">
              <router-link
                to="/contact-support"
                :class="[navItemClasses, 'w-full']"
              >
                <IconHeadset :class="inactiveIconClasses" />
              </router-link>
            </AppTooltip>
            <router-link
              v-else
              to="/contact-support"
              :class="[navItemClasses, 'w-full']"
            >
              <IconHeadset :class="inactiveIconClasses" />
              <span>Support</span>
            </router-link>
          </li>
        </ul>
      </div>

      <div class="px-2 pb-2 pt-2 pointer-events-auto relative" @click.stop>
        <div v-if="!collapsed" class="absolute top-0 left-3 right-3 border-t border-dashed border-neutral-200 dark:border-neutral-800"></div>
         <Menu as="div" class="relative pointer-events-auto" portal>
           <MenuButton :class="['flex items-center w-full p-2 hover:bg-neutral-100 dark:hover:bg-neutral-800 rounded-lg transition-colors gap-3 justify-start']">
              <Avatar size="sm" variant="muted" />
             <div
               class="flex-1 flex flex-col text-left transition-all duration-200 overflow-hidden relative"
               :class="
                 collapsed ? 'opacity-0 max-w-0' : 'opacity-100 max-w-[120px]'
               "
             >
               <span class="text-sm font-medium font-display truncate">
                 {{ authStore.user?.name || 'User' }}
               </span>
               <span class="text-xs text-neutral-500">
                 {{ authStore.currentRole?.toUpperCase() || 'USER' }}
               </span>
             </div>
           </MenuButton>

          <transition
            enter-active-class="transition duration-100 ease-out"
            enter-from-class="scale-95 opacity-0"
            enter-to-class="scale-100 opacity-100"
            leave-active-class="transition duration-75 ease-in"
            leave-from-class="scale-100 opacity-100"
            leave-to-class="scale-95 opacity-0"
          >
            <MenuItems :class="[...menuItemsClasses, 'shadow-2xl']" style="box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.25)">
              <!-- User Details Section -->
              <div class="px-3 py-2 border-b border-neutral-200 dark:border-neutral-700">
                <div class="text-sm font-display font-medium text-neutral-900 dark:text-white">
                  {{ authStore.user?.name || 'User' }}
                </div>
                <div class="text-xs text-neutral-500 dark:text-neutral-400">
                  {{ authStore.user?.email || 'user@example.com' }}
                </div>
              </div>

              <MenuItem v-if="!authStore.isHR" v-slot="{ active }">
                <router-link
                  to="/profile"
                  :class="getMenuItemClasses(active, false)"
                >
                  <IconUser class="w-4 h-4" />
                  <span class="font-display font-medium">Profile</span>
                </router-link>
              </MenuItem>
              <MenuItem v-slot="{ active }">
                <button
                  @click="openLogoutModal"
                  :class="getMenuItemClasses(active, true)"
                >
                  <IconLogout class="w-4 h-4" />
                  <span class="font-display font-medium">Logout</span>
                </button>
              </MenuItem>
            </MenuItems>
          </transition>
        </Menu>
      </div>
    </div>
  </aside>

  <!-- Mobile Navigation Sheet (using reka-ui Dialog) -->
  <DialogRoot :open="sidebarOpen" @update:open="$emit('update:sidebar-open', $event)">
    <DialogPortal>
      <DialogOverlay class="fixed inset-0 z-30 bg-black/60 backdrop-blur-sm md:hidden" />
      <DialogContent
        class="fixed inset-y-0 left-0 z-40 w-64 bg-white dark:bg-neutral-900 border-r border-neutral-200 dark:border-neutral-800 p-0 shadow-2xl animate-slide-in-left"
        @click.stop
      >
        <div class="flex flex-col h-full justify-between">
          <!-- Header with Close Button -->
          <div class="h-[64px] px-2 flex items-center justify-between relative">
            <div class="absolute bottom-0 left-3 right-3 border-b border-dashed border-neutral-200 dark:border-neutral-800"></div>
            <router-link
              to="/"
              class="flex items-center gap-3 pl-3"
              @click="$emit('update:sidebar-open', false)"
            >
              <img src="/favicon.svg" alt="GenHire" class="w-6 h-6 shrink-0" />
              <span class="text-xl font-display font-semibold leading-tight tracking-ultra-tight overflow-visible relative -top-[3px] text-transparent bg-clip-text bg-gradient-to-b from-zinc-900 via-zinc-800 to-zinc-500">
                <span>gen</span><span>hire</span>
              </span>
            </router-link>
            <DialogClose asChild>
              <button class="p-2 bg-neutral-100 dark:bg-neutral-800 hover:bg-neutral-200 dark:hover:bg-neutral-700 rounded-full transition-colors">
                <IconX class="w-5 h-5 text-neutral-800 dark:text-neutral-200" />
              </button>
            </DialogClose>
          </div>

          <!-- Navigation Menu -->
          <nav class="flex-1 overflow-y-auto px-2 py-3">
            <ul class="flex flex-col gap-1.5">
              <li v-for="item in navItems" :key="item.key">
                <router-link
                  :to="item.to"
                  :class="getNavItemClasses(item.key)"
                  @click="$emit('update:sidebar-open', false)"
                >
                  <component
                    :is="item.icon"
                    :class="getNavItemIconClasses(item.key)"
                    stroke-width="1.75"
                  />
                  <span>{{ item.label }}</span>
                </router-link>
              </li>
            </ul>
          </nav>

          <!-- Support Section -->
          <div class="py-2 px-2 relative">
            <div class="absolute top-0 left-3 right-3 border-t border-dashed border-neutral-200 dark:border-neutral-800"></div>
            <ul class="flex flex-col gap-1.5">
              <li>
                <router-link
                  to="/contact-support"
                  :class="[navItemClasses, 'w-full']"
                  @click="$emit('update:sidebar-open', false)"
                >
                  <IconHeadset :class="inactiveIconClasses" />
                  <span>Support</span>
                </router-link>
              </li>
            </ul>
          </div>

          <!-- User Menu -->
          <div class="px-2 pb-2 pt-2 relative" @click.stop>
            <div class="absolute top-0 left-3 right-3 border-t border-dashed border-neutral-200 dark:border-neutral-800"></div>
            <Menu as="div" class="relative">
              <MenuButton :class="['flex items-center w-full p-2 hover:bg-neutral-100 dark:hover:bg-neutral-800 rounded-lg transition-colors gap-3 justify-start']">
                <Avatar size="sm" variant="muted" />
                <div class="flex-1 flex flex-col text-left overflow-hidden">
                  <span class="text-sm font-medium font-display truncate">
                    {{ authStore.user?.name || 'User' }}
                  </span>
                  <span class="text-xs text-neutral-500">
                    {{ authStore.currentRole?.toUpperCase() || 'USER' }}
                  </span>
                </div>
              </MenuButton>

              <transition
                enter-active-class="transition duration-100 ease-out"
                enter-from-class="scale-95 opacity-0"
                enter-to-class="scale-100 opacity-100"
                leave-active-class="transition duration-75 ease-in"
                leave-from-class="scale-100 opacity-100"
                leave-to-class="scale-95 opacity-0"
              >
                <MenuItems class="absolute z-[9999] bg-white dark:bg-neutral-900 border border-neutral-200 dark:border-neutral-700 rounded-2xl shadow-2xl p-2 w-[180px] space-y-1 bottom-full mb-2 left-0" style="box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.25)">
                  <!-- User Details Section -->
                  <div class="px-3 py-2 border-b border-neutral-200 dark:border-neutral-700">
                    <div class="text-sm font-display font-medium text-neutral-900 dark:text-white">
                      {{ authStore.user?.name || 'User' }}
                    </div>
                    <div class="text-xs text-neutral-500 dark:text-neutral-400">
                      {{ authStore.user?.email || 'user@example.com' }}
                    </div>
                  </div>

                  <MenuItem v-if="!authStore.isHR" v-slot="{ active }">
                    <router-link
                      to="/profile"
                      :class="getMenuItemClasses(active, false)"
                      @click="$emit('update:sidebar-open', false)"
                    >
                      <IconUser class="w-4 h-4" />
                      <span class="font-display font-medium">Profile</span>
                    </router-link>
                  </MenuItem>
                  <MenuItem v-slot="{ active }">
                    <button
                      @click="openLogoutModal"
                      :class="getMenuItemClasses(active, true)"
                    >
                      <IconLogout class="w-4 h-4" />
                      <span class="font-display font-medium">Logout</span>
                    </button>
                  </MenuItem>
                </MenuItems>
              </transition>
            </Menu>
          </div>
        </div>
      </DialogContent>
    </DialogPortal>
  </DialogRoot>
</template>

<script>
import { h } from 'vue';
import { useAuthStore } from '../stores/authStore';
import { useConfirmationModalStore } from '../stores/confirmationModalStore';
import { Menu, MenuButton, MenuItems, MenuItem } from '@headlessui/vue';
import {
  DialogRoot,
  DialogPortal,
  DialogOverlay,
  DialogContent,
  DialogClose,
} from 'reka-ui';
import {
  IconUser,
  IconLogout,
  IconLayoutSidebar,
  IconLayoutDashboard,
  IconBriefcase,
  IconSettings,
  IconDots,
  IconSearch,
  IconHeadset,
  IconX,
} from '@tabler/icons-vue';
import AppTooltip from './AppTooltip.vue';
import NotificationBell from './NotificationBell.vue';
import Avatar from './Avatar.vue';

const IconHome = {
  props: { strokeWidth: [Number, String], class: String },
  render() {
    return h('svg', {
      xmlns: 'http://www.w3.org/2000/svg',
      viewBox: '0 0 24 24',
      fill: 'none',
      stroke: 'currentColor',
      'stroke-width': this.strokeWidth ? parseFloat(this.strokeWidth) : 2,
      'stroke-linecap': 'round',
      'stroke-linejoin': 'round',
      class: this.class,
    }, [
      h('path', { d: 'M15 21v-8a1 1 0 0 0-1-1h-4a1 1 0 0 0-1 1v8' }),
      h('path', { d: 'M3 10a2 2 0 0 1 .709-1.528l7-6a2 2 0 0 1 2.582 0l7 6A2 2 0 0 1 21 10v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z' }),
    ]);
  },
};

export default {
  name: 'AppSidebar',
  components: {
    DialogRoot,
    DialogPortal,
    DialogOverlay,
    DialogContent,
    DialogClose,
    IconUser,
    IconLogout,
    IconLayoutSidebar,
    IconLayoutDashboard,
    IconBriefcase,
    IconSettings,
    IconDots,
    IconSearch,
    IconHome,
    IconHeadset,
    IconX,
    Menu,
    MenuButton,
    MenuItems,
    MenuItem,
    AppTooltip,
    NotificationBell,
    Avatar,
  },
  props: {
    sidebarOpen: Boolean,
    collapsed: Boolean,
  },

  emits: ['update:collapsed', 'update:sidebar-open'],
  computed: {
    authStore: () => useAuthStore(),
    confirmationModalStore: () => useConfirmationModalStore(),
    activeItem() {
      const route = this.$route.name;
      if (route === 'Dashboard') return 'dashboard';
      if (route === 'Jobs') return 'jobs';
      if (route === 'Explore') return 'explore';
      if (route === 'Home') return 'home';
      if (route === 'Profile') return 'profile';
      if (route === 'SupportDashboard') return 'support-dashboard';
      if (route === 'HRDashboard') return 'hr-dashboard';
      return '';
    },
    navItemClasses() {
      return 'flex items-center rounded-full gap-2.5 px-3 py-2.5 transition-colors font-display text-sm text-neutral-500 dark:text-neutral-400 hover:text-neutral-900 dark:hover:text-white hover:bg-gray-200/60 dark:hover:bg-neutral-800/60';
    },
    navItemActiveClasses() {
      return 'bg-gray-200 dark:bg-neutral-800 text-neutral-900 dark:text-white font-medium';
    },
    inactiveIconClasses() {
      return 'w-5 h-5 shrink-0 ml-[1.5px] text-neutral-500 dark:text-neutral-400';
    },
    activeIconClasses() {
      return 'w-5 h-5 shrink-0 ml-[1.5px] text-neutral-900 dark:text-white';
    },
    menuButtonClasses() {
      return 'flex items-center w-full p-2 hover:bg-neutral-100 dark:hover:bg-neutral-800 rounded-lg transition-colors gap-3 px-2 justify-start';
    },
    menuItemsClasses() {
      return [
        'absolute z-[9999] bg-white dark:bg-neutral-900 border border-neutral-200 dark:border-neutral-700 rounded-2xl shadow-lg p-2 w-[200px] space-y-1 pointer-events-auto',
        this.collapsed
          ? 'right-0 translate-x-full mr-2 bottom-full mb-2'
          : 'left-4 bottom-full mb-2',
      ];
    },
    navItems() {
      const a = this.authStore;
      const items = [];
      if (a.isLoggedIn && !a.isSupport && !a.isHR) {
        items.push({
          key: 'explore',
          label: 'Explore',
          to: '/explore',
          icon: IconSearch,
        });
        items.push({
          key: 'home',
          label: 'Home',
          to: '/home',
          icon: IconHome,
        });
      }
      if (a.isHR) {
        items.push({
          key: 'hr-dashboard',
          label: 'Dashboard',
          to: '/hr-dashboard',
          icon: IconLayoutDashboard,
        });
        items.push({
          key: 'jobs',
          label: 'Jobs',
          to: '/jobs',
          icon: IconBriefcase,
        });
      }
      if (a.isSupport)
        items.push({
          key: 'support-dashboard',
          label: 'Support',
          to: '/support-dashboard',
          icon: IconSettings,
        });
      return items;
    },
  },
  mounted() {
    document.addEventListener('keydown', this.handleKeydown);
    document.addEventListener('click', this.handleClickOutside);
  },
  beforeUnmount() {
    document.removeEventListener('keydown', this.handleKeydown);
    document.removeEventListener('click', this.handleClickOutside);
  },
  methods: {
    getNavItemClasses(itemKey) {
      return [
        this.navItemClasses,
        this.activeItem === itemKey ? this.navItemActiveClasses : '',
      ];
    },
    getNavItemIconClasses(itemKey) {
      return this.activeItem === itemKey
        ? this.activeIconClasses
        : this.inactiveIconClasses;
    },
    getMenuItemClasses(active, isLogout) {
      const baseClasses = 'flex items-center gap-3 px-3 py-2 text-[14px] rounded-xl';
      if (isLogout) {
        return [
          baseClasses,
          'w-full transition-colors',
          'hover:bg-red-50 dark:hover:bg-red-900/20 hover:text-red-700 dark:hover:text-red-300',
          active
            ? 'bg-red-50 text-red-700 dark:bg-red-900/20 dark:text-red-300'
            : 'text-red-600 dark:text-red-400',
        ];
      }
      return [
        baseClasses,
        active ? 'bg-neutral-100 dark:bg-neutral-800' : 'text-neutral-700 dark:text-neutral-300',
      ];
    },
    toggleCollapse() {
      const newCollapsed = !this.collapsed;
      this.$emit('update:collapsed', newCollapsed);
    },
    expandSidebar() {
      if (this.collapsed) {
        this.$emit('update:collapsed', false);
      }
    },
    handleKeydown(e) {
      if ((e.ctrlKey || e.metaKey) && e.key === 'b') {
        e.preventDefault();
        this.toggleCollapse();
      }
      if (e.key === 'Escape' && this.sidebarOpen) this.$emit('update:sidebar-open', false);
    },
    handleClickOutside(e) {
      if (this.collapsed) return;
      if (this.$refs.sidebarRef && !this.$refs.sidebarRef.contains(e.target))
        this.$emit('update:collapsed', true);
    },
    openLogoutModal() {
      this.confirmationModalStore.open({
        title: 'Confirm logout?',
        description:
          'You will be logged out of your account. You can log back in anytime.',
        confirmLabel: 'Logout',
        cancelLabel: 'Cancel',
        isDestructive: true,
        onConfirm: () => this.executeLogout(),
        onCancel: () => {},
      });
    },
    executeLogout() {
      this.authStore.logout();
      this.$router.push('/');
    },
  },
};
</script>

<style scoped>
@keyframes slide-in-left {
  from {
    transform: translateX(-100%);
    opacity: 0;
  }
  to {
    transform: translateX(0);
    opacity: 1;
  }
}

.animate-slide-in-left {
  animation: slide-in-left 0.35s cubic-bezier(0.32, 0.72, 0.3, 1);
}
</style>
