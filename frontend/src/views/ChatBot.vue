<template>
  <!-- Dim background (click to close) -->
  <div class="fixed inset-0 bg-black/20 z-40" @click.self="$emit('close')"></div>

  <!-- Chatbot popup -->
  <div
    class="fixed bottom-20 right-8 w-96 bg-white rounded-2xl shadow-2xl flex flex-col overflow-hidden z-50 border border-gray-200"
  >
    <!-- Header -->
    <div
      class="bg-blue-600 text-white font-semibold px-4 py-3 flex justify-between items-center"
    >
      <span>AI Agent - Tarika</span>
      <button @click="$emit('close')" class="hover:text-gray-200 text-xl leading-none">✖</button>
    </div>

    <!-- Chat body -->
    <div
      ref="chatContainer"
      class="flex-1 p-4 space-y-3 overflow-y-auto max-h-96 scroll-smooth"
    >
      <div
        v-for="(msg, index) in messages"
        :key="index"
        :class="msg.sender === 'user' ? 'text-right' : 'text-left'"
      >
        <div
          :class="[
            'inline-block px-3 py-2 rounded-lg text-sm whitespace-pre-line break-words',
            msg.sender === 'user'
              ? 'bg-blue-100 text-gray-800'
              : 'bg-gray-100 text-gray-800'
          ]"
        >
          <span
            v-if="msg.sender === 'bot' && msg.label"
            class="block font-semibold text-blue-800 mb-1"
          >
            {{ msg.label }}
          </span>
          {{ msg.text }}
        </div>
      </div>
    </div>

    <!-- Input -->
    <div class="border-t px-3 py-2 flex items-center gap-2 bg-gray-50">
      <input
        v-model="userInput"
        @keyup.enter="sendMessage"
        type="text"
        placeholder="Type your message..."
        class="flex-1 border rounded-lg px-3 py-2 text-sm outline-none focus:ring-2 focus:ring-blue-400"
      />
      <button
        @click="sendMessage"
        class="bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700 transition"
      >
        Send
      </button>
    </div>
  </div>
</template>

<script setup>
import { ref, nextTick } from "vue";

const messages = ref([
  {
    sender: "user",
    text: "Send a rejection email to all disqualified candidates whose matching score is below 85%.",
  },
  {
    sender: "bot",
    label: "Tarika:",
    text: `Here's a draft of the email:\n\nDear Candidate,\n\nThank you for applying to the Senior Data Analyst position. After careful review, we've decided not to move forward at this time.\nWe wish you the best in your job search.\n\nDo you need any adjustments before sending it?`,
  },
  {
    sender: "user",
    text: "No, send it to all applicable candidates.",
  },
  {
    sender: "bot",
    label: "Tarika:",
    text: "Email has been sent to all 5 candidates.",
  },
]);

const userInput = ref("");
const chatContainer = ref(null);

const sendMessage = async () => {
  if (!userInput.value.trim()) return;
  messages.value.push({ sender: "user", text: userInput.value.trim() });

  await nextTick();
  scrollToBottom();

  setTimeout(async () => {
    messages.value.push({
      sender: "bot",
      label: "Tarika:",
      text: "Got it! Executing your command...",
    });
    await nextTick();
    scrollToBottom();
  }, 800);

  userInput.value = "";
};

const scrollToBottom = () => {
  const el = chatContainer.value;
  if (el) el.scrollTop = el.scrollHeight;
};
</script>

<style scoped>
/* Optional: make scrollbar look cleaner */
::-webkit-scrollbar {
  width: 6px;
}
::-webkit-scrollbar-thumb {
  background-color: #cbd5e1;
  border-radius: 3px;
}
::-webkit-scrollbar-thumb:hover {
  background-color: #94a3b8;
}
</style>
