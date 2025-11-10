<template>
  <div
    class="bg-white dark:bg-gray-800 rounded-xl border border-gray-100 dark:border-gray-600 overflow-hidden"
  >
    <table class="w-full border-collapse">
      <thead class="bg-gray-50 border-b border-gray-200 dark:bg-gray-700">
        <tr>
          <th
            v-for="col in columns"
            :key="col"
            class="px-6 py-3 text-left text-xs font-medium text-neutral-500 dark:text-gray-300"
          >
            {{ col }}
          </th>
          <th class="px-6 py-3"><span class="sr-only">Actions</span></th>
        </tr>
      </thead>

      <tbody
        class="bg-white dark:bg-gray-800 divide-y divide-gray-100 dark:divide-gray-700"
      >
        <template v-if="filteredJobs.length === 0">
          <tr class="h-[360px]">
            <td
              colspan="7"
              class="text-center text-neutral-600 dark:text-gray-400 align-middle"
            >
              No jobs found matching your criteria.
            </td>
          </tr>
        </template>

        <template v-else>
          <tr
            v-for="(row, index) in tableRows"
            :key="row.isPlaceholder ? 'placeholder-' + index : row.id"
            :class="
              row.isPlaceholder
                ? 'pointer-events-none'
                : 'hover:bg-gray-50 dark:hover:bg-gray-700 cursor-pointer transition-colors duration-75'
            "
            @click="!row.isPlaceholder && $emit('view-details', row)"
            class="h-[56px]"
          >
            <td
              class="px-6 py-3 text-sm font-medium text-neutral-700 dark:text-white truncate hover:link"
            >
              <span v-if="!row.isPlaceholder">{{ row.title }}</span>
            </td>

            <td
              class="px-6 py-3 text-sm text-neutral-600 dark:text-gray-300 capitalize"
            >
              <span v-if="!row.isPlaceholder">{{ row.jobType }}</span>
            </td>

            <td class="px-6 py-3 text-sm">
              <span
                v-if="!row.isPlaceholder"
                :class="[
                  'inline-flex px-2 py-1 text-xs font-medium rounded-full',
                  row.status === 'open'
                    ? 'bg-green-100 text-green-800 dark:bg-green-900 dark:text-green-200'
                    : 'bg-red-100 text-red-800 dark:bg-red-900 dark:text-red-200',
                ]"
              >
                {{ row.status }}
              </span>
            </td>

            <td class="px-6 py-3 text-sm text-neutral-600 dark:text-gray-300">
              <span v-if="!row.isPlaceholder">{{
                formatDate(row.postDate)
              }}</span>
            </td>

            <td class="px-6 py-3 text-sm text-neutral-600 dark:text-gray-300">
              <span v-if="!row.isPlaceholder">{{ row.location }}</span>
            </td>

            <td class="px-6 py-3 text-sm text-neutral-600 dark:text-gray-300">
              <span v-if="!row.isPlaceholder">{{
                formatSalary(row.salary)
              }}</span>
            </td>

            <td
              class="px-6 py-3 text-right text-sm font-medium w-[64px]"
              @click.stop
            >
              <div v-if="!row.isPlaceholder" class="relative inline-block">
                <Menu as="div" class="relative">
                  <MenuButton
                    class="inline-flex items-center justify-center w-8 h-8 rounded-full hover:bg-gray-100 dark:hover:bg-gray-700 text-neutral-600 dark:text-gray-400 focus:outline-none"
                  >
                    <svg
                      xmlns="http://www.w3.org/2000/svg"
                      class="h-4 w-4"
                      viewBox="0 0 24 24"
                      fill="currentColor"
                    >
                      <circle cx="12" cy="5" r="1.5" />
                      <circle cx="12" cy="12" r="1.5" />
                      <circle cx="12" cy="19" r="1.5" />
                    </svg>
                  </MenuButton>
                  <transition
                    enter-active-class="transition ease-out duration-100"
                    enter-from-class="opacity-0 scale-95"
                    enter-to-class="opacity-100 scale-100"
                    leave-active-class="transition ease-in duration-75"
                    leave-from-class="opacity-100 scale-100"
                    leave-to-class="opacity-0 scale-95"
                  >
                    <MenuItems
                       :class="[
                         'absolute z-[100] bg-white dark:bg-gray-800 border border-gray-200 dark:border-gray-700 rounded-2xl shadow-lg p-2 w-32',
                         index >= paginatedJobs.length - 2
                           ? 'bottom-full right-0 mb-2 origin-bottom-right'
                           : 'top-full right-0 mt-1 origin-top-right',
                       ]"
                     >
                      <MenuItem>
                        <button
                          @click="$emit('edit-job', row)"
                          class="flex w-full items-center gap-2 text-left px-3 py-2 text-sm text-neutral-600 dark:text-gray-400 hover:bg-gray-100 dark:hover:bg-gray-700 rounded-lg"
                        >
                          <IconPencil class="w-4 h-4" /> Edit
                        </button>
                      </MenuItem>
                      <MenuItem>
                        <button
                          @click="$emit('delete-job', row.id)"
                          class="flex w-full items-center gap-2 px-3 py-2 text-sm text-red-600 dark:text-red-400 hover:bg-red-50 dark:hover:bg-red-700 rounded-lg"
                        >
                          <IconTrash class="w-4 h-4" /> Delete
                        </button>
                      </MenuItem>
                    </MenuItems>
                  </transition>
                </Menu>
              </div>
            </td>
          </tr>
        </template>
      </tbody>
    </table>

    <div
      class="flex justify-between items-center px-6 py-3 bg-gray-50 dark:bg-gray-700 border-t border-gray-200 dark:border-gray-700 text-xs text-neutral-500 dark:text-gray-300"
    >
      <div>
        Showing
        <span class="font-medium">{{ startEntry }}</span> –
        <span class="font-medium">{{ endEntry }}</span>
        of
        <span class="font-medium">{{ filteredJobs.length }}</span>
        entries
      </div>
      <div class="flex items-center gap-3">
        <IconChevronLeft
          @click="currentPage > 1 && $emit('prev-page')"
          :class="[
            'w-4 h-4',
            currentPage > 1
              ? 'text-neutral-600 dark:text-gray-300 hover:text-gray-900 dark:hover:text-gray-100 cursor-pointer'
              : 'text-neutral-400 dark:text-neutral-600 cursor-not-allowed',
          ]"
        />
        <span>{{ currentPage }} / {{ totalPages }}</span>
        <IconChevronRight
          @click="currentPage < totalPages && $emit('next-page')"
          :class="[
            'w-4 h-4',
            currentPage < totalPages
              ? 'text-gray-600 dark:text-gray-300 hover:text-gray-900 dark:hover:text-gray-100 cursor-pointer'
              : 'text-gray-400 dark:text-neutral-600 cursor-not-allowed',
          ]"
        />
      </div>
    </div>
  </div>
</template>

<script>
import { Menu, MenuButton, MenuItems, MenuItem } from '@headlessui/vue';
import { IconPencil, IconTrash, IconChevronRight, IconChevronLeft } from '@tabler/icons-vue';
import { formatSalary, formatDate } from '@/utils/formatters';

export default {
  name: 'JobTable',
  components: {
    Menu,
    MenuButton,
    MenuItems,
    MenuItem,
    IconPencil,
    IconTrash,
    IconChevronRight,
    IconChevronLeft,
  },
  props: {
    filteredJobs: { type: Array, required: true },
    currentPage: { type: Number, required: true },
    itemsPerPage: { type: Number, default: 7 },
  },
  emits: ['view-details', 'edit-job', 'delete-job', 'prev-page', 'next-page'],
  computed: {
    columns() {
      return ['Title', 'Job Type', 'Status', 'Post Date', 'Location', 'Salary'];
    },
    paginatedJobs() {
      const start = (this.currentPage - 1) * this.itemsPerPage;
      return this.filteredJobs.slice(start, start + this.itemsPerPage);
    },
    totalPages() {
      return Math.ceil(this.filteredJobs.length / this.itemsPerPage) || 1;
    },
    tableRows() {
      const rows = [...this.paginatedJobs];
      while (rows.length < this.itemsPerPage)
        rows.push({ isPlaceholder: true });
      return rows;
    },
    startEntry() {
      return this.filteredJobs.length === 0
        ? 0
        : (this.currentPage - 1) * this.itemsPerPage + 1;
    },
    endEntry() {
      return Math.min(
        this.currentPage * this.itemsPerPage,
        this.filteredJobs.length
      );
    },
  },
  methods: {
    formatSalary,
    formatDate,
  },
};
</script>
