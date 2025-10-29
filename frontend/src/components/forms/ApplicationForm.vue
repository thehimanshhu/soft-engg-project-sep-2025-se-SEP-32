<template>
  <div class="placeholder">
    <h3>Application Form Component</h3>
    <p>This is a placeholder for the ApplicationForm component. Add auto-filled form fields from parsed resume, with manual edit capability.</p>
  </div>
</template>

<script>
export default {
  name: 'ApplicationForm',
  // Props: parsedData (object from resume)
  // Data: form (object)
  // Methods: submitApplication
}
</script>

<style scoped>
.placeholder {
  border: 1px dashed #ccc;
  padding: 20px;
  text-align: center;
}
</style>
