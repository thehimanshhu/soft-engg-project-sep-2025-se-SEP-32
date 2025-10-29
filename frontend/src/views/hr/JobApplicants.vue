<template>
  <div class="job-applicants">
    <h2>Applicants for Job {{ $route.params.id }}</h2>
    <FilterBar @filter="handleFilter" />
    <ApplicantList :applicants="filteredApplicants" :filters="filters" @select="handleSelect" />
    <MatchDetails v-if="selectedApplicant" :matches="matches" :applicant="selectedApplicant" />
  </div>
</template>

<script>
import FilterBar from '@/components/forms/FilterBar.vue'
import ApplicantList from '@/components/common/ApplicantList.vue'
import MatchDetails from '@/components/common/MatchDetails.vue'

export default {
  name: 'JobApplicants',
  components: { FilterBar, ApplicantList, MatchDetails },
  props: ['id'],
  data() {
    return {
      applicants: [],
      filters: {},
      filteredApplicants: [],
      selectedApplicant: null,
      matches: []
    }
  },
  methods: {
    handleFilter(filters) {
      this.filters = filters
      // TODO: Filter applicants
    },
    handleSelect(applicant) {
      this.selectedApplicant = applicant
      // TODO: Load matches
    }
  }
}
</script>

<style scoped>
.job-applicants {
  padding: 20px;
}
</style>
