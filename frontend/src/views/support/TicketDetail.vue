<template>
  <div class="ticket-detail">
    <TicketDetail :ticket="ticket" />
    <ReplyForm @reply="handleReply" />
    <AutoClassify :currentPriority="ticket.priority" @update="handleClassify" />
  </div>
</template>

<script>
import TicketDetail from '@/components/common/TicketDetail.vue'
import ReplyForm from '@/components/forms/ReplyForm.vue'
import AutoClassify from '@/components/common/AutoClassify.vue'

export default {
  name: 'SupportTicketDetail',
  components: { TicketDetail, ReplyForm, AutoClassify },
  props: ['id'],
  data() {
    return {
      ticket: {}
    }
  },
  methods: {
    handleReply(/* reply */) {
      // TODO: Send reply
    },
    handleClassify(/* priority */) {
      // TODO: Update priority
    }
  }
}
</script>

<style scoped>
.ticket-detail {
  padding: 20px;
}
</style>
