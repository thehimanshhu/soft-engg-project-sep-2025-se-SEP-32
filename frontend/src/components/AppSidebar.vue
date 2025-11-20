<template>
  <aside
    ref="sidebarRef"
    :class="[
      'flex flex-col select-none h-screen fixed top-0 left-0 z-40',
      collapsed
        ? 'bg-white dark:bg-neutral-900'
        : 'bg-gray-50 dark:bg-neutral-800',
      'text-neutral-800 dark:text-neutral-200',
      'transition-[width] duration-300 ease-in-out',
      collapsed ? 'w-16' : 'w-64',
      sidebarOpen ? 'translate-x-0' : '-translate-x-full md:translate-x-0',
      'border-r border-neutral-200 dark:border-neutral-800',
      collapsed ? 'cursor-e-resize' : 'cursor-default',
      'group',
    ]"
    @click="expandSidebar"
  >
    <div
      v-if="sidebarOpen"
      class="fixed inset-0 bg-black/30 z-30 md:hidden"
      @click="closeSidebar"
    />

    <div class="flex flex-col justify-between flex-1">
      <div
        class="h-[64px] px-2 flex items-center justify-between relative group/header"
        @click.stop
      >
        <router-link
          to="/"
          class="flex items-center gap-3 pl-3"
          @click.prevent="toggleCollapse"
        >
          <svg
            class="w-6 h-6 text-primary shrink-0 overflow-visible"
            viewBox="0 0 1000 1000"
            xmlns="http://www.w3.org/2000/svg"
            fill="none"
          >
            <path
              fill="#2563EB"
              fill-rule="evenodd"
              d="M68.692 334.16c-91.59 91.589-91.59 240.085 0 331.674L334.16 931.302c91.589 91.588 240.085 91.588 331.674-.001l265.468-265.467c91.588-91.59 91.588-240.085-.001-331.674L665.834 68.692c-91.59-91.59-240.085-91.59-331.674 0L68.692 334.16Zm431.302 330.06c90.694 0 164.216-73.522 164.216-164.216s-73.522-164.216-164.216-164.216-164.216 73.522-164.216 164.216S409.3 664.22 499.994 664.22Z"
            />
          </svg>
          <!-- <transition name="fade">
            <span
              v-if="!collapsed"
              class="hidden sm:inline text-2xl font-semibold text-black/90 font-brand leading-none tracking-ultra-tight overflow-visible relative -top-[3px]"
            >
              <span class="font-semibold">gen</span
              ><span class="font-normal text-black/60">hire</span>
            </span>
          </transition> -->
        </router-link>
        <transition name="fade">
          <button
            v-if="!collapsed"
            @click.stop="toggleCollapse"
            :class="[
              'group p-2 hover:bg-neutral-100 dark:hover:bg-neutral-800 rounded-md transition-all duration-200',
              collapsed ? 'cursor-e-resize' : 'cursor-w-resize',
            ]"
          >
            <IconLayoutSidebar
              class="w-5 h-5 text-neutral-400 dark:text-neutral-400"
            />
          </button>
        </transition>
      </div>
      <nav class="flex-1 overflow-y-auto pt-2 px-2">
        <ul :class="['flex flex-col gap-1.5']" @click.stop>
          <li v-for="item in navItems" :key="item.key" class="relative">
            <AppTooltip v-if="collapsed" :text="item.label">
              <router-link
                :to="item.to"
                :class="[
                  'flex items-center rounded-full gap-2.5 px-3 py-2.5 transition-colors font-display text-sm',
                  activeItem === item.key
                    ? 'bg-gray-200 dark:bg-neutral-800 text-neutral-900 dark:text-white'
                    : 'text-neutral-600 dark:text-neutral-400 hover:text-neutral-900 dark:hover:text-white hover:bg-gray-200/60 dark:hover:bg-neutral-800/60',
                ]"
              >
                <component
                  :is="item.icon"
                  class="w-5 h-5 shrink-0 ml-[1.5px]"
                  stroke-width="1.75"
                />
                <span v-if="!collapsed">{{ item.label }}</span>
              </router-link>
            </AppTooltip>
            <router-link
              v-else
              :to="item.to"
              :class="[
                'flex items-center rounded-full gap-2.5 px-3 py-2.5 transition-colors font-display text-sm',
                activeItem === item.key
                  ? 'bg-gray-200 dark:bg-neutral-800 text-neutral-900 dark:text-white'
                  : 'text-neutral-600 dark:text-neutral-400 hover:text-neutral-900 dark:hover:text-white hover:bg-gray-200/60 dark:hover:bg-neutral-800/60',
              ]"
            >
              <component
                :is="item.icon"
                class="w-5 h-5 shrink-0 ml-[1.5px]"
                stroke-width="1.75"
              />
              <span v-if="!collapsed">{{ item.label }}</span>
            </router-link>
          </li>
        </ul>
      </nav>

      <!-- Controls Section -->
      <div class="py-2 px-2 mb-1">
        <ul class="flex flex-col gap-1.5" @click.stop>
          <!-- Notifications -->
          <NotificationBell :collapsed="collapsed" />

          <!-- Support -->
          <!-- TODO: Add support page/modal implementation -->
          <li class="relative">
            <AppTooltip v-if="collapsed" text="Support">
              <button
                :class="[
                  'flex items-center rounded-full gap-2.5 px-3 py-2.5 transition-colors font-display text-sm w-full',
                  'text-neutral-600 dark:text-neutral-400 hover:text-neutral-900 dark:hover:text-white hover:bg-gray-200/60 dark:hover:bg-neutral-800/60',
                ]"
              >
                <IconHeadset
                  class="w-5 h-5 shrink-0 ml-[1.5px]"
                  stroke-width="1.75"
                />
                <span v-if="!collapsed">Support</span>
              </button>
            </AppTooltip>
            <button
              v-if="!collapsed"
              :class="[
                'flex items-center rounded-full gap-2.5 px-3 py-2.5 transition-colors font-display text-sm w-full',
                'text-neutral-600 dark:text-neutral-400 hover:text-neutral-900 dark:hover:text-white hover:bg-gray-200/60 dark:hover:bg-neutral-800/60',
              ]"
            >
              <IconHeadset
                class="w-5 h-5 shrink-0 ml-[1.5px]"
                stroke-width="1.75"
              />
              <span>Support</span>
            </button>
          </li>
        </ul>
      </div>

      <div class="px-2 pb-2" @click.stop>
        <Menu as="div" class="relative" portal>
          <MenuButton
            :class="[
              'flex items-center w-full p-2 hover:bg-neutral-100 rounded-lg dark:hover:bg-neutral-800 transition-colors gap-3 px-2 justify-start',
            ]"
          >
            <div
              class="bg-gray-300 text-gray-700 w-8 h-8 rounded-full flex items-center justify-center text-xs font-display shrink-0"
            >
              {{ authStore.userInitials.charAt(0) }}
            </div>
            <div
              class="flex-1 flex flex-col text-left transition-all duration-200 overflow-hidden relative"
              :class="
                collapsed ? 'opacity-0 max-w-0' : 'opacity-100 max-w-[180px]'
              "
            >
              <span class="text-sm font-medium font-display truncate">
                {{ authStore.user?.name || 'User' }}
              </span>
              <span class="text-xs text-neutral-500">
                {{ authStore.currentRole }}
              </span>
              <IconDots
                class="w-4 h-4 text-neutral-500 absolute right-2 top-1/2 transform -translate-y-1/2"
                stroke-width="1.5"
              />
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
            <MenuItems
              :class="[
                'absolute z-[100] bg-white dark:bg-neutral-900 border border-neutral-200 dark:border-neutral-700 rounded-2xl shadow-lg p-2 w-[200px] space-y-1',
                collapsed
                  ? 'right-0 translate-x-full mr-2 bottom-full mb-2'
                  : 'left-4 bottom-full mb-2',
              ]"
            >
              <MenuItem v-slot="{ active }">
                <router-link
                  to="/profile"
                  :class="[
                    'flex items-center gap-3 px-3 py-2 text-[14px] rounded-xl',
                    active
                      ? 'bg-neutral-100 dark:bg-neutral-800'
                      : 'text-neutral-700 dark:text-neutral-300',
                  ]"
                >
                  <IconUser class="w-4 h-4" />
                  <span class="font-display font-medium">Profile</span>
                </router-link>
              </MenuItem>
              <MenuItem v-slot="{ active }">
                <button
                  @click="openLogoutModal"
                  :class="[
                    'flex items-center w-full gap-3 px-3 py-2 text-[14px] rounded-xl transition-colors',
                    'hover:bg-red-50 dark:hover:bg-red-900/20 hover:text-red-700 dark:hover:text-red-300',
                    active
                      ? 'bg-red-50 text-red-700 dark:bg-red-900/20 dark:text-red-300'
                      : 'text-red-600 dark:text-red-400',
                  ]"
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
</template>

<script>
import { useAuthStore } from '../stores/authStore';
import { useConfirmationModalStore } from '../stores/confirmationModalStore';
import { Menu, MenuButton, MenuItems, MenuItem } from '@headlessui/vue';
import {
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
} from '@tabler/icons-vue';
import AppTooltip from './AppTooltip.vue';
import NotificationBell from './NotificationBell.vue';

export default {
  name: 'AppSidebar',
  components: {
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
    Menu,
    MenuButton,
    MenuItems,
    MenuItem,
    AppTooltip,
    NotificationBell,
  },
  props: {
    sidebarOpen: Boolean,
    collapsed: Boolean,
  },

  emits: ['update:collapsed', 'update:sidebarOpen'],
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
    toggleCollapse() {
      const newCollapsed = !this.collapsed;
      this.$emit('update:collapsed', newCollapsed);
    },
    expandSidebar() {
      if (this.collapsed) {
        this.$emit('update:collapsed', false);
      }
    },
    closeSidebar() {
      this.$emit('update:sidebarOpen', false);
    },
    handleKeydown(e) {
      if ((e.ctrlKey || e.metaKey) && e.key === 'b') {
        e.preventDefault();
        this.toggleCollapse();
      }
      if (e.key === 'Escape' && this.sidebarOpen) this.closeSidebar();
    },
    handleClickOutside(e) {
      if (this.collapsed || this.sidebarOpen) return;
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
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.2s;
}
.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}
</style>
