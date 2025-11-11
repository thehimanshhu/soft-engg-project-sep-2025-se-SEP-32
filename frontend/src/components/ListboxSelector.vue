<template>
  <div>
    <label
      v-if="showLabel"
      class="block text-sm font-semibold text-gray-700 dark:text-gray-300 mb-2"
    >
      {{ label }}
    </label>
    <Listbox v-model="selectedValue">
      <div class="relative">
        <ListboxButton :class="inputClass">
          <span
            :class="[
              'block truncate text-left',
              selectedValue ? 'text-gray-900 dark:text-white' : 'text-gray-400',
            ]"
          >
            {{ selectedValue || placeholder }}
          </span>
          <span
            class="pointer-events-none absolute inset-y-0 right-0 flex items-center pr-2"
          >
            <svg
              class="h-5 w-5 text-gray-400"
              viewBox="0 0 20 20"
              fill="currentColor"
              aria-hidden="true"
            >
              <path
                fill-rule="evenodd"
                d="M5.23 7.21a.75.75 0 011.06.02L10 11.168l3.71-3.938a.75.75 0 111.08 1.04l-4.25 4.5a.75.75 0 01-1.08 0l-4.25-4.5a.75.75 0 01.02-1.06z"
                clip-rule="evenodd"
              />
            </svg>
          </span>
        </ListboxButton>

        <transition
        leave-active-class="transition ease-in duration-100"
        leave-from-class="opacity-100"
        leave-to-class="opacity-0"
        >
        <ListboxOptions
        class="absolute z-[100] bg-white dark:bg-neutral-900 border border-neutral-200 dark:border-neutral-700 rounded-2xl shadow-lg p-2 w-full space-y-1 mt-2 max-h-72 overflow-y-auto"
        >
        <!-- Grouped options with headers -->
        <template v-if="groupedOptions.length > 0">
        <template v-for="(group, groupIndex) in groupedOptions" :key="group.label">
          <div
            v-if="groupIndex > 0"
            class="my-1 border-t border-neutral-200 dark:border-neutral-700"
          ></div>
            <div
            class="px-3 py-2 text-xs font-semibold text-gray-500 dark:text-gray-400 uppercase tracking-wide"
        >
        {{ group.label }}
        </div>
        <ListboxOption
        v-for="option in group.options"
          :key="option"
            v-slot="{ active, selected }"
          :value="option"
          as="template"
        >
        <li
        :class="[
          'flex items-center px-3 py-2 text-[14px] rounded-xl cursor-pointer transition-colors',
          active
              ? 'bg-neutral-100 dark:bg-neutral-800'
            : 'text-neutral-700 dark:text-neutral-300',
        ]"
        >
        <span class="flex-1">{{ option }}</span>
        <span v-if="selected" class="text-primary">
            <svg
                class="h-4 w-4"
                  viewBox="0 0 20 20"
                    fill="currentColor"
                      aria-hidden="true"
                      >
                         <path
                           fill-rule="evenodd"
                           d="M16.704 4.153a.75.75 0 01.143 1.052l-8 10.5a.75.75 0 01-1.127.075l-4.5-4.5a.75.75 0 011.06-1.06l4.037 4.037 7.566-9.881a.75.75 0 011.052-.143z"
                           clip-rule="evenodd"
                         />
                       </svg>
                     </span>
                   </li>
                 </ListboxOption>
               </template>
             </template>
             <!-- Flat options (fallback) -->
             <template v-else>
               <ListboxOption
                 v-for="option in sortedFlatOptions"
                 :key="option"
                 v-slot="{ active, selected }"
                 :value="option"
                 as="template"
               >
                 <li
                   :class="[
                     'flex items-center px-3 py-2 text-[14px] rounded-xl cursor-pointer transition-colors',
                     active
                       ? 'bg-neutral-100 dark:bg-neutral-800'
                       : 'text-neutral-700 dark:text-neutral-300',
                   ]"
                 >
                   <span class="flex-1">{{ option }}</span>
                   <span v-if="selected" class="text-primary">
                     <svg
                       class="h-4 w-4"
                       viewBox="0 0 20 20"
                       fill="currentColor"
                       aria-hidden="true"
                     >
                       <path
                         fill-rule="evenodd"
                         d="M16.704 4.153a.75.75 0 01.143 1.052l-8 10.5a.75.75 0 01-1.127.075l-4.5-4.5a.75.75 0 011.06-1.06l4.037 4.037 7.566-9.881a.75.75 0 011.052-.143z"
                         clip-rule="evenodd"
                       />
                     </svg>
                   </span>
                 </li>
               </ListboxOption>
             </template>
           </ListboxOptions>
         </transition>
      </div>
    </Listbox>
  </div>
</template>

<script>
import {
  Listbox,
  ListboxButton,
  ListboxOptions,
  ListboxOption,
} from '@headlessui/vue';

export default {
  name: 'ListboxSelector',
  components: {
    Listbox,
    ListboxButton,
    ListboxOptions,
    ListboxOption,
  },
  props: {
    modelValue: {
      type: String,
      default: '',
    },
    label: {
      type: String,
      default: '',
    },
    placeholder: {
      type: String,
      default: 'Select an option',
    },
    options: {
      type: Array,
      default: () => [],
    },
    groupedOptions: {
      type: Array,
      default: () => [],
    },
    showLabel: {
      type: Boolean,
      default: true,
    },
    inputClass: {
      type: String,
      default: 'input w-full',
    },
  },
  computed: {
    selectedValue: {
      get() {
        return this.modelValue;
      },
      set(value) {
        this.$emit('update:modelValue', value);
      },
    },
    sortedFlatOptions() {
      return [...this.options].sort();
    },
  },
};
</script>
