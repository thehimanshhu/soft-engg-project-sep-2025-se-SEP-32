<template>
  <header
    class="fixed top-0 left-0 right-0 z-10 bg-transparent backdrop-blur-sm"
  >
    <div
      class="flex items-center justify-between h-16 max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 select-none subpixel-antialiased"
    >
      <div class="flex items-center gap-2">
        <button
          @click="$emit('toggle-sidebar')"
          class="md:hidden flex items-center justify-center w-8 h-8 hover:bg-white dark:hover:bg-gray-800 rounded-full transition-all duration-200"
        >
          <IconMenu2
            class="w-5 h-5 text-gray-400 hover:text-gray-700 transition-colors duration-200"
          />
        </button>
        <router-link to="/" class="flex items-center">
          <svg
            class="w-6 h-6 mr-2 overflow-visible"
            viewBox="0 0 1000 1000"
            xmlns="http://www.w3.org/2000/svg"
            fill="none"
          >
            <path
              fill="#2563EB"
              fill-rule="evenodd"
              d="M68.692 334.16c-91.59 91.589-91.59 240.085 0 331.674L334.16 931.302c91.589 91.588 240.085 91.588 331.674-.001l265.468-265.467c91.588-91.59 91.588-240.085-.001-331.674L665.834 68.692c-91.59-91.59-240.085-91.59-331.674 0L68.692 334.16Zm431.302 330.06c90.694 0 164.216-73.522 164.216-164.216s-73.522-164.216-164.216-164.216-164.216 73.522-164.216 164.216S409.3 664.22 499.994 664.22Z"
              clip-rule="evenodd"
            />
          </svg>
          <span
            class="opacity-0 sm:opacity-100 text-2xl text-black/90 font-brand leading-none tracking-ultra-tight overflow-visible relative -top-[3px] transition-opacity duration-300"
            ><span class="font-semibold">gen</span
            ><span class="font-normal text-black/60">hire</span></span
          >
        </router-link>
      </div>
      <div v-if="!authStore.isLoggedIn" class="flex items-center gap-2">
        <router-link
          to="/login"
          class="btn-secondary bg-white/30 h-10 flex items-center font-medium justify-center whitespace-nowrap px-4"
        >
          Sign In
        </router-link>
        <!-- <router-link
          to="/register"
          class="btn-primary group h-10 flex items-center justify-center whitespace-nowrap px-4"
        >
          <span class="flex items-center gap-2 whitespace-nowrap">
            <span>Get Started</span>
            <ArrowRightIcon
              class="w-4 h-4 flex-shrink-0 transition-transform group-hover:translate-x-1"
            />
          </span>
        </router-link> -->
      </div>
      <div v-else class="flex items-center gap-2">
        <Menu as="div" class="relative">
          <MenuButton
            class="flex items-center gap-2 rounded-lg hover:bg-neutral-100 dark:hover:bg-neutral-800 transition-colors m-2 p-2"
          >
            <div
              class="w-8 h-8 rounded-full bg-primary flex items-center justify-center text-sm font-bold text-white"
            >
              {{ authStore.userInitials }}
            </div>
            <IconChevronDown
              class="w-4 h-4 text-neutral-600 dark:text-neutral-400"
            />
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
              class="absolute right-0 mt-2 w-40 bg-white dark:bg-neutral-900 border border-neutral-200 dark:border-neutral-700 rounded-lg shadow-lg py-1.5 z-50 p-2"
            >
              <MenuItem v-slot="{ active }">
                <router-link
                  to="/profile"
                  :class="[
                    'flex items-center gap-3 px-3 py-2 text-sm rounded-md',
                    active
                      ? 'bg-neutral-100 dark:bg-neutral-800'
                      : 'text-neutral-700 dark:text-neutral-300',
                  ]"
                >
                  <IconUser class="w-4 h-4" />
                  <span>Profile</span>
                </router-link>
              </MenuItem>
              <MenuItem v-slot="{ active }">
                <button
                  @click="logout"
                  :class="[
                    'flex items-center w-full gap-3 px-3 py-2 text-sm rounded-md',
                    active
                      ? 'bg-red-50 dark:bg-red-900/20'
                      : 'text-red-600 dark:text-red-400',
                  ]"
                >
                  <IconLogout class="w-4 h-4" />
                  <span>Logout</span>
                </button>
              </MenuItem>
            </MenuItems>
          </transition>
        </Menu>
      </div>
    </div>
  </header>
</template>

<script>
import { useAuthStore } from '../stores/authStore';
import { Menu, MenuButton, MenuItems, MenuItem } from '@headlessui/vue';
import {
  IconUser,
  IconLogout,
  IconChevronDown,
  IconMenu2,
} from '@tabler/icons-vue';

export default {
  name: 'AppHeader',
  components: {
    Menu,
    MenuButton,
    MenuItems,
    MenuItem,
    IconUser,
    IconLogout,
    IconChevronDown,
    IconMenu2,
  },
  emits: ['toggle-sidebar'],

  computed: {
    authStore() {
      return useAuthStore();
    },
  },
  methods: {
    logout() {
      this.authStore.logout();
      this.$router.push('/');
    },
  },
};
</script>

<style scoped></style>
