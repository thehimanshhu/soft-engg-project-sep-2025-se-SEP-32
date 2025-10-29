<template>
  <div class="placeholder">
    <h3>Roster Calendar Component</h3>
    <p>This is a placeholder for the RosterCalendar component. Display interview schedule in calendar view with drag-drop rescheduling.</p>
  </div>
</template>

<script>
export default {
  name: 'RosterCalendar',
  // Props: interviews (array)
  // Emits: reschedule (interviewId, newTime)
}
</script>

<style scoped>
.placeholder {
  border: 1px dashed #ccc;
  padding: 20px;
  text-align: center;
}
</style>
