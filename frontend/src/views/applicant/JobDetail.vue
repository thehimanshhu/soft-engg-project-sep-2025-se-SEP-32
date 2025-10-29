<template>
  <div class="job-detail">
    <h2>Job Details</h2>
    <p>Job ID: {{ $route.params.id }}</p>
    <!-- TODO: Fetch and display job details -->
    <router-link :to="`/apply/${$route.params.id}`">Apply Now</router-link>
  </div>
</template>

<script>
export default {
  name: 'JobDetail',
  props: ['id']
}
</script>

<style scoped>
.job-detail {
  padding: 20px;
}
</style>
