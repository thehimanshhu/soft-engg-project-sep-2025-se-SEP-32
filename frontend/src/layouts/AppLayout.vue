<template>
  <div class="app-layout">
    <header>
      <nav>
        <!-- Navigation based on role -->
        <router-link to="/app/dashboard">Dashboard</router-link>
        <!-- Other links -->
        <button @click="logout">Logout</button>
      </nav>
    </header>
    <main>
      <router-view />
    </main>
  </div>
</template>

<script>
export default {
  name: 'AppLayout',
  methods: {
    logout() {
      // Call auth store logout
    }
  }
}
</script>

<style scoped>
.app-layout {
  min-height: 100vh;
}
header {
  background: #f0f0f0;
  padding: 10px;
}
</style>
