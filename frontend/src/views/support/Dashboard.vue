<template>
  <div class="support-dashboard">
    <h2>Support Dashboard</h2>
    <TicketList :tickets="tickets" @select="handleSelect" />
    <TicketDetail v-if="selectedTicket" :ticket="selectedTicket" />
    <ReplyForm v-if="selectedTicket" @reply="handleReply" />
    <AutoClassify v-if="selectedTicket" :currentPriority="selectedTicket.priority" @update="handleClassify" />
  </div>
</template>

<script>
import TicketList from '@/components/common/TicketList.vue'
import TicketDetail from '@/components/common/TicketDetail.vue'
import ReplyForm from '@/components/forms/ReplyForm.vue'
import AutoClassify from '@/components/common/AutoClassify.vue'

export default {
  name: 'SupportDashboard',
  components: { TicketList, TicketDetail, ReplyForm, AutoClassify },
  data() {
    return {
      tickets: [],
      selectedTicket: null
    }
  },
  methods: {
    handleSelect(ticket) {
      this.selectedTicket = ticket
    },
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
.support-dashboard {
  padding: 20px;
}
</style>
