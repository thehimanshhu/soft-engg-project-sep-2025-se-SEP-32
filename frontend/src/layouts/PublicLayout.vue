<template>
  <div class="public-layout">
    <header>
      <nav>
        <router-link to="/">Home</router-link>
        <router-link to="/jobs">Jobs</router-link>
      </nav>
    </header>
    <main>
      <router-view />
    </main>
    <footer>
      <!-- Footer content -->
    </footer>
  </div>
</template>

<script>
export default {
  name: 'PublicLayout'
}
</script>

<style scoped>
.public-layout {
  min-height: 100vh;
}
header {
  background: #fff;
  padding: 10px;
}
</style>
