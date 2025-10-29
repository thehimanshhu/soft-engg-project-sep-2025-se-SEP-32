<template>
  <div class="create-job">
    <h2>Create Job</h2>
    <JobForm @submit="handleSubmit" />
    <JDGenerator :inputs="jobInputs" @generate="handleGenerate" />
    <PreviewJD :jd="generatedJD" />
  </div>
</template>

<script>
import JobForm from '@/components/forms/JobForm.vue'
import JDGenerator from '@/components/common/JDGenerator.vue'
import PreviewJD from '@/components/common/PreviewJD.vue'

export default {
  name: 'CreateJob',
  components: { JobForm, JDGenerator, PreviewJD },
  data() {
    return {
      jobInputs: {},
      generatedJD: {}
    }
  },
  methods: {
    handleSubmit(formData) {
      this.jobInputs = formData
      // TODO: Save job
    },
    handleGenerate(jd) {
      this.generatedJD = jd
    }
  }
}
</script>

<style scoped>
.create-job {
  padding: 20px;
}
</style>
