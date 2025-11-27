<template>
  <div class="mb-6 flex flex-col sm:flex-row gap-4">
    <div class="flex-1">
      <div class="relative">
        <input
          v-model="searchQuery"
          type="text"
          placeholder="Search jobs by title, location, or job type..."
          class="input pl-4"
        />
        <!-- <Search
          class="absolute left-3 top-1/2 transform -translate-y-1/2 w-4 h-4 text-gray-600"
        /> -->
      </div>
    </div>
    <div v-if="isHR" class="sm:w-40 relative">
      <Listbox v-model="statusFilter">
        <ListboxButton
          class="input flex items-center justify-between rounded-full focus:bg-gray-100 text-neutral-700 dark:focus:bg-gray-800 transition-colors duration-150"
        >
          {{
            statusFilter === 'all'
              ? 'All'
              : statusFilter.charAt(0).toUpperCase() + statusFilter.slice(1)
          }}
          <svg
            class="w-4 h-4 text-gray-500 dark:text-gray-400"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
          >
            <path
              stroke-linecap="round"
              stroke-linejoin="round"
              stroke-width="2"
              d="M19 9l-7 7-7-7"
            ></path>
          </svg>
        </ListboxButton>
        <Transition
          enter="transition ease-out duration-100"
          enter-from="transform opacity-0 scale-95"
          enter-to="transform opacity-100 scale-100"
          leave="transition ease-in duration-75"
          leave-from="transform opacity-100 scale-100"
          leave-to="transform opacity-0 scale-95"
        >
          <ListboxOptions
            class="absolute z-[100] bg-white dark:bg-neutral-900 border border-neutral-200 dark:border-neutral-700 rounded-2xl shadow-lg p-2 w-full space-y-1"
          >
            <ListboxOption
              value="all"
              class="cursor-pointer flex items-center gap-3 px-3 py-2 text-[14px] rounded-xl font-display text-neutral-700 dark:text-neutral-300 hover:bg-neutral-100 dark:hover:bg-neutral-800 transition-colors duration-150"
            >
              All
            </ListboxOption>
            <ListboxOption
              value="open"
              class="cursor-pointer flex items-center gap-3 px-3 py-2 text-[14px] rounded-xl font-display text-neutral-700 dark:text-neutral-300 hover:bg-neutral-100 dark:hover:bg-neutral-800 transition-colors duration-150"
            >
              Open
            </ListboxOption>
            <ListboxOption
              v-if="isHR"
              value="closed"
              class="cursor-pointer flex items-center gap-3 px-3 py-2 text-[14px] rounded-xl font-display text-neutral-700 dark:text-neutral-300 hover:bg-neutral-100 dark:hover:bg-neutral-800 transition-colors duration-150"
            >
              Closed
            </ListboxOption>
          </ListboxOptions>
        </Transition>
      </Listbox>
    </div>
  </div>
</template>

<script>
import {
  Listbox,
  ListboxButton,
  ListboxOptions,
  ListboxOption,
} from '@headlessui/vue';
// import { Search } from 'lucide-vue-next';

export default {
  components: {
    Listbox,
    ListboxButton,
    ListboxOptions,
    ListboxOption,
    // Search,
  },
  name: 'JobSearchFilter',
  props: {
    isHR: {
      type: Boolean,
      default: false,
    },
  },
  computed: {
    searchQuery: {
      get() {
        return this.$parent.searchQuery;
      },
      set(value) {
        this.$parent.searchQuery = value;
      },
    },
    statusFilter: {
      get() {
        return this.$parent.statusFilter;
      },
      set(value) {
        this.$parent.statusFilter = value;
      },
    },
  },
};
</script>
