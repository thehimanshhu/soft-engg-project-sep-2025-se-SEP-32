<template>
  <div class="home">
    <h1>Welcome to GenHire</h1>
    <p>AI-powered HR automation platform.</p>
    <router-link to="/jobs">Browse Jobs</router-link>
  </div>
</template>

<script>
export default {
  name: 'HomePage'
}
</script>

<style scoped>
.home {
  text-align: center;
  padding: 50px;
}
</style>
