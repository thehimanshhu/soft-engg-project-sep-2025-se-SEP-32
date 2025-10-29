<template>
  <div class="placeholder">
    <h3>Ticket List Component</h3>
    <p>This is a placeholder for the TicketList component. List support tickets with priority, status, and click to view.</p>
  </div>
</template>

<script>
export default {
  name: 'TicketList',
  // Props: tickets (array)
  // Emits: selectTicket (id)
}
</script>

<style scoped>
.placeholder {
  border: 1px dashed #ccc;
  padding: 20px;
  text-align: center;
}
</style>
