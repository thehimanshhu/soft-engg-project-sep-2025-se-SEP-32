<template>
  <div class="fixed bottom-4 right-4 z-50">
    <button
      v-if="showToggle && !isOpen"
      @click="$emit('toggle-chat')"
      class="absolute bottom-0 right-0 w-12 h-12 bg-blue-500 rounded-full flex items-center justify-center hover:bg-blue-600 transition-colors duration-150 shadow-lg"
    >
      <MessageCircleIcon class="w-6 h-6 text-white" />
    </button>

    <transition
      name="chat-fade"
      enter-active-class="transition-all duration-150 ease-out"
      enter-from-class="opacity-0 translate-y-2"
      enter-to-class="opacity-100 translate-y-0"
      leave-active-class="transition-all duration-100 ease-in"
      leave-from-class="opacity-100 translate-y-0"
      leave-to-class="opacity-0 translate-y-2"
    >
      <div
        v-if="isOpen"
        class="absolute bottom-0 right-0 w-96 h-[50rem] bg-white border border-gray-200 rounded-3xl flex flex-col overflow-hidden z-50"
        style="transform-origin: bottom right"
      >
        <div class="p-4 flex justify-end">
          <button
            @click="$emit('close-chat')"
            class="w-8 h-8 rounded-full hover:bg-gray-100 flex items-center justify-center transition-colors flex-shrink-0"
          >
            <XIcon class="w-4 h-4 text-gray-600" />
          </button>
        </div>

        <div
          ref="chatContainer"
          class="flex-1 overflow-y-auto px-4 py-2 space-y-3"
        >
          <div
            v-if="messages.length === 0"
            class="min-h-full flex flex-col justify-evenly space-y-6"
          >
            <svg
              class="w-6 h-6 text-primary flex-shrink-0 self-center"
              viewBox="0 0 1000 1000"
              xmlns="http://www.w3.org/2000/svg"
              fill="none"
            >
              <path
                fill="currentColor"
                fill-rule="evenodd"
                d="M68.692 334.16c-91.59 91.589-91.59 240.085 0 331.674L334.16 931.302c91.589 91.588 240.085 91.588 331.674-.001l265.468-265.467c91.588-91.59 91.588-240.085-.001-331.674L665.834 68.692c-91.59-91.59-240.085-91.59-331.674 0L68.692 334.16Zm431.302 330.06c90.694 0 164.216-73.522 164.216-164.216s-73.522-164.216-164.216-164.216-164.216 73.522-164.216 164.216S409.3 664.22 499.994 664.22Z"
              />
            </svg>
            <div class="space-y-6">
              <div class="flex items-start gap-3 justify-start">
                <div class="max-w-xs py-3 text-gray-800">
                  Hi!<br />
                  I’m an AI assistant here to help with interviews, hiring, or
                  using Genhire.
                </div>
              </div>

              <div class="space-y-3">
                <p class="text-xs text-gray-500 uppercase tracking-wide">
                  Popular questions
                </p>
                <div class="flex flex-col gap-3">
                  <button
                    v-for="(question, index) in popularQuestions"
                    :key="index"
                    @click="sendPopularQuestion(question)"
                    class="text-left px-3 py-2 hover:bg-gray-200 rounded-2xl transition-colors text-sm text-gray-700 bg-gray-100"
                  >
                    {{ question }}
                  </button>
                </div>
              </div>
            </div>
          </div>

          <div
            v-for="(message, index) in messages"
            :key="index"
            class="flex items-start gap-3"
            :class="message.sender === 'user' ? 'justify-end' : 'justify-start'"
            style="animation: fadeIn 0.2s ease-out"
          >
            <div
              v-if="message.sender === 'ai'"
              class="w-8 h-8 rounded-full bg-blue-400 flex-shrink-0"
            ></div>
            <div
              class="max-w-xs py-3 px-3 rounded-2xl"
              :class="
                message.sender === 'ai'
                  ? 'bg-blue-50 text-blue-900'
                  : 'bg-white text-gray-900'
              "
            >
              {{ message.text }}
            </div>
            <div
              v-if="message.sender === 'user'"
              class="w-8 h-8 rounded-full bg-gray-300 flex-shrink-0"
            ></div>
          </div>

          <div
            v-if="mockAI ? internalTyping : aiTyping"
            class="flex items-start justify-start gap-3"
            style="animation: fadeIn 0.2s ease-out"
          >
            <div class="w-8 h-8 rounded-full bg-blue-100 flex-shrink-0"></div>
            <div class="bg-blue-50 py-3 px-4 rounded-2xl">
              <div class="flex space-x-1">
                <div
                  class="w-2 h-2 bg-blue-100 rounded-full animate-bounce"
                ></div>
                <div
                  class="w-2 h-2 bg-blue-100 rounded-full animate-bounce"
                  style="animation-delay: 0.1s"
                ></div>
                <div
                  class="w-2 h-2 bg-blue-100 rounded-full animate-bounce"
                  style="animation-delay: 0.2s"
                ></div>
              </div>
            </div>
          </div>
        </div>

        <div class="p-4 bg-white rounded-b-3xl">
          <div class="flex gap-3">
            <input
              v-model="userInput"
              @keydown.enter="sendMessage"
              type="text"
              placeholder="How do I get started?"
              class="flex-1 transition-colors duration-150 rounded-full px-4 py-2 focus:outline-none focus:border-none input hover:bg-gray-100"
            />
            <button
              @click="sendMessage"
              :disabled="!userInput.trim()"
              class="w-10 h-10 bg-blue-500 rounded-full flex items-center justify-center hover:bg-blue-600 disabled:bg-gray-300 disabled:cursor-not-allowed transition-colors duration-150"
            >
              <SendIcon class="w-4 h-4 text-white" />
            </button>
          </div>
        </div>
      </div>
    </transition>
  </div>
</template>

<script>
import { Send, MessageCircle, X } from 'lucide-vue-next';
import chatbotData from '@/assets/chatbotData.json';

export default {
  name: 'ChatBot',
  components: {
    SendIcon: Send,
    MessageCircleIcon: MessageCircle,
    XIcon: X,
  },
  props: {
    isOpen: {
      type: Boolean,
      default: false,
    },
    messages: {
      type: Array,
      default: () => [],
    },
    aiTyping: {
      type: Boolean,
      default: false,
    },
    placeholder: {
      type: String,
      default: 'How do I get started',
    },
    showToggle: {
      type: Boolean,
      default: true,
    },
    mockAI: {
      type: Boolean,
      default: false,
    },
    userRole: {
      type: String,
      default: 'applicant',
    },
  },
  emits: ['toggle-chat', 'send-message', 'close-chat', 'add-message'],
  data() {
    return {
      userInput: '',
      internalTyping: false,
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
  },
  methods: {
    sendMessage() {
      if (!this.userInput.trim()) return;
      const message = this.userInput.trim();
      this.$emit('add-message', { sender: 'user', text: message });
      this.userInput = '';
      this.$emit('send-message');
      if (this.mockAI) {
        this.simulateAIResponse();
      }
    },
    sendPopularQuestion(question) {
      this.$emit('add-message', { sender: 'user', text: question });
      this.$emit('send-message');
      if (this.mockAI) {
        this.simulateAIResponse();
      }
    },
    simulateAIResponse() {
      this.internalTyping = true;
      setTimeout(() => {
        this.internalTyping = false;
        const responses = [
          'Thank you for your message! How can I help you today?',
          "That's interesting. Can you tell me more?",
          'I understand. Let me think about that.',
          "Great question! Here's what I think...",
          'Thanks for sharing that with me.',
          "I'm here to assist with any questions you have about job applications.",
          'Could you please provide more details?',
          'That sounds like a great opportunity!',
          'I can help you with information about our hiring process.',
          'Feel free to ask me anything related to careers and jobs.',
          'How else can I support you today?',
          'Thanks for reaching out!',
        ];
        const randomResponse =
          responses[Math.floor(Math.random() * responses.length)];
        this.$emit('add-message', { sender: 'ai', text: randomResponse });
      }, 1500 + Math.random() * 1000);
    },
  },
};
</script>

<style scoped>
@keyframes fadeIn {
  from {
    opacity: 0;
  }
  to {
    opacity: 1;
  }
}
</style>
