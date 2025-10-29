<template>
  <div class="apply">
    <h2>Apply for Job</h2>
    <ResumeUploader @parsed="handleParsed" />
    <ApplicationForm :parsedData="parsedData" @submit="handleSubmit" />
    <ParserResults :results="parseResults" :errors="parseErrors" />
  </div>
</template>

<script>
import ResumeUploader from '@/components/forms/ResumeUploader.vue'
import ApplicationForm from '@/components/forms/ApplicationForm.vue'
import ParserResults from '@/components/common/ParserResults.vue'

export default {
  name: 'ApplyForm',
  components: { ResumeUploader, ApplicationForm, ParserResults },
  props: ['id'],
  data() {
    return {
      parsedData: {},
      parseResults: {},
      parseErrors: []
    }
  },
  methods: {
    handleParsed(data) {
      this.parsedData = data
      // TODO: Update parseResults
    },
    handleSubmit(/* formData */) {
      // TODO: Submit application
    }
  }
}
</script>

<style scoped>
.apply {
  padding: 20px;
}
</style>
