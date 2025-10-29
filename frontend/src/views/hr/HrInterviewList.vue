<template>
  <div class="interviews">
    <h2>Interviews for Job {{ $route.params.id }}</h2>
    <RosterCalendar :interviews="interviews" @reschedule="handleReschedule" />
    <InterviewForm @submit="handleSchedule" />
    <ConflictChecker :schedule="proposedSchedule" />
  </div>
</template>

<script>
import RosterCalendar from '@/components/ui/RosterCalendar.vue'
import InterviewForm from '@/components/forms/InterviewForm.vue'
import ConflictChecker from '@/components/common/ConflictChecker.vue'

export default {
  name: 'HrInterviewList',
  components: { RosterCalendar, InterviewForm, ConflictChecker },
  props: ['id'],
  data() {
    return {
      interviews: [],
      proposedSchedule: {}
    }
  },
  methods: {
    handleReschedule(/* data */) {
      // TODO: Update schedule
    },
    handleSchedule(data) {
      this.proposedSchedule = data
      // TODO: Check conflicts and save
    }
  }
}
</script>

<style scoped>
.interviews {
  padding: 20px;
}
</style>
