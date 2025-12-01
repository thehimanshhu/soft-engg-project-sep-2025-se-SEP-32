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
  </div>
</template>

<script>
// import { Search } from 'lucide-vue-next';

export default {
  components: {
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
  },
};
</script>
