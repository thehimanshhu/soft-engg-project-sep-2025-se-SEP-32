<template>
  <div class="fixed bottom-4 right-4 z-50 w-full max-w-md md:max-w-none md:w-auto">
    <!-- Toggle Button -->
    <button v-if="showToggle && !isOpen" @click="$emit('toggle-chat')"
      class="absolute bottom-0 right-0 w-14 h-14 bg-blue-600 rounded-full flex items-center justify-center hover:bg-blue-700 transition-colors duration-200 shadow-xl md:w-12 md:h-12">
      <MessageCircleIcon class="w-7 h-7 text-white md:w-6 md:h-6" />
    </button>

    <!-- Chat Window -->
    <transition name="chat-fade" enter-active-class="transition-all duration-300 ease-out"
      enter-from-class="opacity-0 scale-95 translate-y-4" enter-to-class="opacity-100 scale-100 translate-y-0"
      leave-active-class="transition-all duration-200 ease-in" leave-from-class="opacity-100 scale-100 translate-y-0"
      leave-to-class="opacity-0 scale-95 translate-y-4">
      <div v-if="isOpen"
        class="absolute bottom-0 right-0 w-96 sm:w-[28rem] md:w-[32rem] h-[28rem] sm:h-[32rem] md:h-[36rem] bg-white rounded-3xl flex flex-col overflow-hidden shadow-2xl"
        style="transform-origin: bottom right">
        <!-- Header -->
        <div class="bg-gradient-to-r from-blue-600 to-blue-700 p-4 text-white rounded-t-3xl">
          <div class="flex items-center justify-between">
            <div class="flex items-center space-x-3">
              <div class="w-10 h-10 rounded-full bg-white/20 flex items-center justify-center">
                <svg class="w-6 h-6" viewBox="0 0 1000 1000" fill="currentColor">
                  <path fill-rule="evenodd"
                    d="M68.692 334.16c-91.59 91.589-91.59 240.085 0 331.674L334.16 931.302c91.589 91.588 240.085 91.588 331.674-.001l265.468-265.467c91.588-91.59 91.588-240.085-.001-331.674L665.834 68.692c-91.59-91.59-240.085-91.59-331.674 0L68.692 334.16Zm431.302 330.06c90.694 0 164.216-73.522 164.216-164.216s-73.522-164.216-164.216-164.216-164.216 73.522-164.216 164.216S409.3 664.22 499.994 664.22Z" />
                </svg>
              </div>
              <div>
                <h3 class="font-semibold text-lg">AI Agent Tarika</h3>
                <p class="text-xs opacity-90">Online • Ready to help</p>
              </div>
            </div>
            <button @click="$emit('close-chat')"
              class="w-9 h-9 rounded-full hover:bg-white/20 flex items-center justify-center transition-colors">
              <XIcon class="w-5 h-5" />
            </button>
          </div>
        </div>

        <!-- Messages Container -->
        <div ref="chatContainer" class="flex-1 overflow-y-auto px-4 py-3 space-y-4 bg-gray-50">
          <!-- Welcome Message (when empty) -->
          <div v-if="messages.length === 0" class="space-y-6 py-6">
            <div class="text-center">
              <h4 class="text-lg font-medium text-gray-800 mb-1">
                Hi! I'm Tarika
              </h4>
              <p class="text-sm text-gray-600">
                Your AI assistant for hiring, interviews, and Genhire.
              </p>
            </div>

            <!-- <div class="space-y-3">
              <p class="text-xs font-semibold text-gray-500 uppercase tracking-wider px-2">
                Popular Questions
              </p>
              <div class="flex flex-col gap-2">
                <button v-for="(question, index) in popularQuestions" :key="index"
                  @click="sendPopularQuestion(question)"
                  class="text-left px-4 py-2.5 text-sm text-gray-700 bg-white rounded-2xl shadow-sm hover:shadow-md hover:bg-gray-50 transition-all">
                  {{ question }}
                </button>
              </div>
            </div> -->
          </div>

          <!-- Chat Messages -->
          <div v-for="(message, index) in messages" :key="index" class="flex items-start gap-3 animate-fadeIn"
            :class="message.sender === 'user' ? 'justify-end' : 'justify-start'">
            <!-- AI Avatar -->
            <div v-if="message.sender === 'ai'"
              class="w-8 h-8 rounded-full bg-gradient-to-br from-blue-500 to-blue-600 flex-shrink-0 flex items-center justify-center text-white text-xs font-bold">
              T
            </div>

            <!-- Message Bubble -->
            <div class="max-w-xs px-4 py-2.5 rounded-2xl text-sm leading-relaxed" :class="message.sender === 'ai'
              ? 'bg-blue-100 text-blue-900'
              : 'bg-white text-gray-900 shadow-sm'
              ">
              <div class="chat-markdown" v-html="renderMarkdown(message.text)"></div>
            </div>

            <!-- User Avatar -->
            <div v-if="message.sender === 'user'" class="w-8 h-8 rounded-full bg-gray-400 flex-shrink-0"></div>
          </div>

          <!-- Typing Indicator -->
          <div v-if="mockAI ? internalTyping : aiTyping" class="flex items-center gap-3 animate-fadeIn">
            <div
              class="w-8 h-8 rounded-full bg-gradient-to-br from-blue-500 to-blue-600 flex-shrink-0 flex items-center justify-center text-white text-xs font-bold">
              T
            </div>
            <div class="bg-blue-100 px-4 py-2.5 rounded-2xl">
              <div class="flex space-x-1.5">
                <div class="w-2 h-2 bg-blue-600 rounded-full animate-bounce"></div>
                <div class="w-2 h-2 bg-blue-600 rounded-full animate-bounce" style="animation-delay: 0.15s"></div>
                <div class="w-2 h-2 bg-blue-600 rounded-full animate-bounce" style="animation-delay: 0.3s"></div>
              </div>
            </div>
          </div>
        </div>

        <!-- Input Area -->
        <div class="p-4 bg-white border-t border-gray-100">
          <div class="flex gap-2">
            <input v-model="userInput" @keydown.enter="sendMessage" type="text" :placeholder="placeholder"
              class="flex-1 px-4 py-2.5 text-sm bg-gray-100 rounded-full focus:outline-none focus:ring-2 focus:ring-blue-500 focus:bg-white transition-all" />
            <button @click="sendMessage" :disabled="!userInput.trim()"
              class="w-11 h-11 bg-blue-600 rounded-full flex items-center justify-center hover:bg-blue-700 disabled:bg-gray-300 disabled:cursor-not-allowed transition-colors">
              <SendIcon class="w-5 h-5 text-white" />
            </button>
          </div>
        </div>
      </div>
    </transition>
  </div>
</template>

<script>
import { renderMarkdown } from '@/utils/markdown'

import { IconSend, IconMessageCircle, IconX } from '@tabler/icons-vue';
import chatbotData from '@/assets/chatbotData.json';

import apiClient from '@/services/api';
export default {
  name: 'ChatBot',
  components: {
    SendIcon: IconSend,
    MessageCircleIcon: IconMessageCircle,
    XIcon: IconX,
  },
  props: {
    isOpen: { type: Boolean, default: false },
    messages: { type: Array, default: () => [] },
    placeholder: { type: String, default: 'Ask Tarika anything...' },
    showToggle: { type: Boolean, default: true },
    mockAI: { type: Boolean, default: false },
    userRole: { type: String, default: 'applicant' },
    jobId: { type: String, default: '' },
  },
  emits: ['toggle-chat', 'send-message', 'close-chat', 'add-message'],
  data() {
    return {
      userInput: '',
      internalTyping: false,
      aiTyping: false,
      sessionId: null,
    };
  },
  computed: {
    popularQuestions() {
      return (chatbotData[this.userRole] || chatbotData.applicant).slice(0, 3);
    },
  },
  watch: {
    messages: {
      handler() {
        this.$nextTick(() => {
          if (this.$refs.chatContainer) {
            this.$refs.chatContainer.scrollTop =
              this.$refs.chatContainer.scrollHeight;
          }
        });
      },
      deep: true,
    },
    isOpen(val) {
      if (val && this.jobId) {
        this.initSession();
      }
    },
    isOpen(val) {
      if (val && this.jobId) {
        this.initSession();
      }
    },
    jobId(newVal, oldVal) {
      if (newVal !== oldVal) {
        this.sessionId = null; // Forget the old session
        // The parent App.vue is responsible for clearing the visual messages array
        if (this.isOpen) {
          this.initSession();
        }
      }
    }

  },
  methods: {
    renderMarkdown,

    async initSession() {
      if (this.sessionId) {
        await this.loadHistory();
        return;
      }

      try {
        const res = await apiClient.get(`/session/${this.jobId}`);   // backend should return existing OR new
        this.sessionId = res.data.session_id;
        await this.loadHistory();  // show history before user even types
      } catch (err) {
        console.error("Session init failed:", err);
      }
    },
    async sendMessage() {
      if (!this.userInput.trim()) return;

      const text = this.userInput.trim();
      this.$emit('add-message', { sender: 'user', text }); // Show immediately
      this.userInput = '';

      try {
        // If first message → create session
        if (!this.sessionId) {
          const res = await apiClient.get(`/session/${this.jobId}`);
          this.sessionId = res.data.session_id;
          console.log("Session created:", this.sessionId);
          await this.loadHistory();
        }
        this.aiTyping = true;
        // Send to backend
        const res = await apiClient.post(`/chat/${this.sessionId}`, { text });
        console.log("AI reply received:", res.data);
        const reply = res.data.text;

        this.$emit('add-message', { sender: 'ai', text: reply });
        this.aiTyping = false;

      } catch (err) {
        console.error("Chat failed", err);
        this.$emit('add-message', { sender: 'ai', text: "❗ Something went wrong. Try again." });
        this.aiTyping = false;
      }
    },
    async loadHistory() {
      try {
        const res = await apiClient.get(`/chat/history/${this.sessionId}`);
        res.data.forEach(msg => {
          this.$emit('add-message', {
            sender: msg.sender === "HR" ? "user" : "ai",
            text: msg.text
          });
        });
      } catch (err) { console.error("History load failed", err); }
    },
    sendPopularQuestion(question) {
      this.$emit('add-message', { sender: 'user', text: question });
      this.$emit('send-message');
      if (this.mockAI) this.simulateAIResponse();
    },
    simulateAIResponse() {
      this.internalTyping = true;
      setTimeout(() => {
        this.internalTyping = false;
        const responses = [
          "Hi! I'm Tarika, your AI hiring assistant. How can I help you today?",
          "That's a great question! Let me break it down for you...",
          "I understand. Here's what I recommend...",
          'Thanks for reaching out! Let me guide you through the process.',
          "You're doing great! Keep going — I'm here to help.",
        ];
        const randomResponse =
          responses[Math.floor(Math.random() * responses.length)];
        this.$emit('add-message', { sender: 'ai', text: randomResponse });
      }, 1200 + Math.random() * 800);
    },
  },
};
</script>

<style scoped>

:deep(.chat-markdown p) {
  margin-bottom: 0.5rem;
}

:deep(.chat-markdown ul) {
  padding-left: 1.25rem;
  list-style: disc;
}

:deep(.chat-markdown code) {
  background: #e5e7eb;
  padding: 2px 6px;
  border-radius: 6px;
  font-size: 0.85em;
}

:deep(.chat-markdown pre) {
  background: #111827;
  color: #e5e7eb;
  padding: 0.75rem;
  border-radius: 0.75rem;
  overflow-x: auto;
}

@keyframes fadeIn {
  from {
    opacity: 0;
    transform: translateY(4px);
  }

  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.animate-fadeIn {
  animation: fadeIn 0.25s ease-out;
}
</style>
