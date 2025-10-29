<template>
  <div class="interview-invites">
    <h2>Send Interview Invites</h2>
    <InviteForm @submit="handleInvite" />
    <CalendarIntegration :eventData="eventData" />
    <EmailPreview :emailContent="emailContent" />
    <NotificationStatus :status="sendStatus" />
  </div>
</template>

<script>
import InviteForm from '@/components/forms/InviteForm.vue'
import CalendarIntegration from '@/components/common/CalendarIntegration.vue'
import EmailPreview from '@/components/common/EmailPreview.vue'
import NotificationStatus from '@/components/common/NotificationStatus.vue'

export default {
  name: 'InterviewInvites',
  components: { InviteForm, CalendarIntegration, EmailPreview, NotificationStatus },
  data() {
    return {
      eventData: {},
      emailContent: '',
      sendStatus: {}
    }
  },
  methods: {
    handleInvite(data) {
      this.eventData = data.event
      this.emailContent = data.email
      // TODO: Send invite
    }
  }
}
</script>

<style scoped>
.interview-invites {
  padding: 20px;
}
</style>
