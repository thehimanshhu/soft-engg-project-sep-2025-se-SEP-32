<template>
  <div class="placeholder">
    <h3>Applicant List Component</h3>
    <p>This is a placeholder for the ApplicantList component. List applicants with match scores, pagination, and click to view details.</p>
  </div>
</template>

<script>
export default {
  name: 'ApplicantList',
  // Props: applicants (array), filters (object)
  // Emits: selectApplicant (id)
}
</script>

<style scoped>
.placeholder {
  border: 1px dashed #ccc;
  padding: 20px;
  text-align: center;
}
</style>
