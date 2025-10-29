<template>
  <div class="hr-jobs">
    <h2>My Jobs</h2>
    <router-link to="/app/hr/jobs/create">Create New Job</router-link>
    <!-- TODO: List jobs with links to applicants/interviews -->
  </div>
</template>

<script>
export default {
  name: 'HrJobList'
}
</script>

<style scoped>
.hr-jobs {
  padding: 20px;
}
</style>
