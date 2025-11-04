<template>
  <div
    class="bg-white min-h-screen overflow-hidden font-inter-tight font-medium tracking-tight leading-snug"
  >
    <div
      class="bg-white sticky top-0 py-2 px-6 flex justify-between items-center"
    >
      <div>
        <h1 class="text-gray-900 text-lg font-bold">Screening Interview</h1>
        <p v-if="job" class="text-gray-500 text-sm">
          {{ job.title }} at {{ job.location }}
        </p>
      </div>
      <div class="text-right">
        <p class="text-gray-700 text-sm">{{ formatTime(timer) }}</p>
        <p class="text-green-600 text-xs">Connected</p>
      </div>
    </div>

    <div class="pt-2 pb-10">
      <div class="flex p-4" :class="isChatOpen ? 'gap-4' : 'gap-0'">
        <div
          class="relative flex flex-col items-center justify-center h-[80vh] rounded-3xl bg-gray-100 overflow-hidden"
          :style="{
            width: isChatOpen ? '80%' : '100%',
            transition: 'width 0.3s ease',
          }"
        >
          <div
            class="absolute bottom-8 left-8 bg-white/70 backdrop-blur-md px-4 py-2 rounded-full"
          >
            <p class="text-gray-700 text-sm">AI Interviewer</p>
          </div>

          <div class="absolute bottom-6 right-6 flex flex-col items-center">
            <div
              class="w-20 h-20 bg-gray-300 rounded-full flex items-center justify-center"
            ></div>
            <span class="text-xs text-gray-600 mt-1">You</span>
          </div>
        </div>
        <transition name="slide">
          <div
            v-show="isChatOpen"
            class="relative flex flex-col h-[80vh] bg-gray-100 rounded-3xl"
            :style="{
              width: isChatOpen ? '20%' : '0%',
              transition: 'width 0.3s ease',
            }"
          >
            <div
              ref="chatContainer"
              class="flex-1 overflow-y-auto p-4 space-y-3"
            >
              <div
                v-for="(message, index) in messages"
                :key="index"
                class="flex items-center gap-3"
                :class="
                  message.sender === 'ai' ? 'justify-end' : 'justify-start'
                "
                style="animation: fadeIn 0.2s ease-out"
              >
                <div
                  v-if="message.sender === 'user'"
                  class="w-8 h-8 rounded-full bg-gray-300 flex-shrink-0"
                ></div>
                <div
                  class="max-w-xs py-3 px-4 rounded-2xl"
                  :class="
                    message.sender === 'ai'
                      ? 'bg-blue-50 text-blue-900'
                      : 'bg-white text-gray-900'
                  "
                >
                  {{ message.text }}
                </div>
                <div
                  v-if="message.sender === 'ai'"
                  class="w-8 h-8 rounded-full bg-blue-400 flex-shrink-0"
                ></div>
              </div>
              <div
                v-if="aiTyping"
                class="flex items-center justify-end gap-3"
                style="animation: fadeIn 0.2s ease-out"
              >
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
                <div
                  class="w-8 h-8 rounded-full bg-blue-100 flex-shrink-0"
                ></div>
              </div>
            </div>
            <div class="p-4 bg-gray-100 rounded-b-3xl">
              <div class="flex gap-3">
                <input
                  v-model="userInput"
                  @keydown.enter="sendMessage"
                  type="text"
                  placeholder="Type your answer..."
                  class="flex-1 transition-colors duration-150 input bg-white rounded-full px-4 py-2 hover:bg-white focus:outline-none focus:border-none"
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
    </div>

    <div
      class="fixed bottom-8 left-1/2 transform -translate-x-1/2 bg-white/70 backdrop-blur-md px-4 py-3 rounded-full flex items-center justify-around gap-4"
    >
      <button
        @click="toggleMic"
        class="w-12 h-12 rounded-full hover:scale-110 transition-transform duration-150 flex items-center justify-center"
        :class="micOn ? 'bg-gray-100 text-gray-700' : 'bg-red-100 text-red-600'"
      >
        <MicIcon v-if="micOn" class="w-6 h-6" />
        <MicOffIcon v-else class="w-6 h-6" />
      </button>
      <button
        @click="toggleCamera"
        class="w-12 h-12 rounded-full hover:scale-110 transition-transform duration-150 flex items-center justify-center"
        :class="
          cameraOn ? 'bg-gray-100 text-gray-700' : 'bg-red-100 text-red-600'
        "
      >
        <VideoIcon v-if="cameraOn" class="w-6 h-6" />
        <VideoOffIcon v-else class="w-6 h-6" />
      </button>
      <button
        @click="toggleChat"
        class="w-12 h-12 rounded-full hover:scale-110 transition-transform duration-150 flex items-center justify-center bg-gray-100 text-gray-700"
      >
        <ChatIcon class="w-6 h-6" />
      </button>
      <button
        @click="endInterview"
        class="w-12 h-12 rounded-full hover:scale-110 transition-all duration-150 flex items-center justify-center bg-red-600 text-white"
      >
        <PhoneOffIcon class="w-6 h-6" />
      </button>
    </div>
  </div>
</template>

<script>
import {
  Mic,
  MicOff,
  Video,
  VideoOff,
  Send,
  PhoneOff,
  MessageCircle,
} from 'lucide-vue-next';
import { useApplicationStore } from '../stores/applicationStore';
import jobsData from '@/assets/jobs.json';

export default {
  name: 'InterviewView',
  components: {
    MicIcon: Mic,
    MicOffIcon: MicOff,
    VideoIcon: Video,
    VideoOffIcon: VideoOff,
    SendIcon: Send,
    PhoneOffIcon: PhoneOff,
    ChatIcon: MessageCircle,
  },
  data() {
    return {
      job: null,
      messages: [],
      userInput: '',
      aiTyping: false,
      micOn: true,
      cameraOn: true,
      currentQuestionIndex: 0,
      timer: 0,
      timerInterval: null,
      isChatOpen: true,
      questions: [
        'Tell me about yourself and your background.',
        'What interests you about this position?',
        "Can you describe a challenging project you've worked on?",
        'What are your strengths and weaknesses?',
        'Where do you see yourself in 5 years?',
        'Do you have any questions for us?',
      ],
    };
  },
  mounted() {
    const jobId = parseInt(this.$route.params.jobId);
    this.job = jobsData.find((job) => job.id === jobId);
    if (!this.job) {
      this.$router.push('/explore');
      return;
    }
    this.startInterview();
    this.startTimer();
    this.addDummyMessages();
  },
  methods: {
    startInterview() {
      setTimeout(() => {
        this.addMessage(
          'ai',
          "Hello! I'm your AI interviewer. Let's begin with some questions. Please introduce yourself."
        );
        this.currentQuestionIndex = 0;
      }, 1000);
    },
    addMessage(sender, text) {
      this.messages.push({ sender, text });
      this.$nextTick(() => {
        if (this.$refs.chatContainer) {
          this.$refs.chatContainer.scrollTop =
            this.$refs.chatContainer.scrollHeight;
        }
      });
    },
    sendMessage() {
      if (!this.userInput.trim()) return;
      this.addMessage('user', this.userInput);
      this.userInput = '';

      // Simulate AI processing
      this.aiTyping = true;
      setTimeout(() => {
        this.aiTyping = false;
        this.currentQuestionIndex++;
        if (this.currentQuestionIndex < this.questions.length) {
          this.addMessage(
            'ai',
            `Thank you for your response. ${
              this.questions[this.currentQuestionIndex]
            }`
          );
        } else {
          this.addMessage(
            'ai',
            "Thank you for completing the interview. We'll review your responses and get back to you soon."
          );
          setTimeout(() => {
            this.endInterview();
          }, 2000);
        }
      }, 2000);
    },
    toggleMic() {
      this.micOn = !this.micOn;
    },
    toggleCamera() {
      this.cameraOn = !this.cameraOn;
    },
    endInterview() {
      const appStore = useApplicationStore();
      const application = appStore.applications.find(
        (app) => app.job.id === this.job.id
      );
      if (application) {
        appStore.completeInterview(application.id, 'Accepted'); // Dummy result
        this.$router.push(`/interview/results/${application.id}`);
      } else {
        this.$router.push('/explore');
      }
    },
    startTimer() {
      this.timerInterval = setInterval(() => {
        this.timer++;
      }, 1000);
    },
    formatTime(seconds) {
      const mins = Math.floor(seconds / 60);
      const secs = seconds % 60;
      return `${mins.toString().padStart(2, '0')}:${secs
        .toString()
        .padStart(2, '0')}`;
    },
    toggleChat() {
      this.isChatOpen = !this.isChatOpen;
    },
    addDummyMessages() {
      const dummyMessages = [
        { sender: 'ai', text: "Hello! I'm your AI interviewer. Let's begin." },
        { sender: 'user', text: 'Hi, nice to meet you.' },
        { sender: 'ai', text: 'Great! Tell me about your background.' },
        { sender: 'user', text: 'I have experience in software development.' },
        {
          sender: 'ai',
          text: 'That sounds interesting. What projects have you worked on?',
        },
      ];
      let index = 0;
      const interval = setInterval(() => {
        if (index < dummyMessages.length) {
          this.messages.push(dummyMessages[index]);
          index++;
        } else {
          clearInterval(interval);
        }
      }, 2000);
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

.slide-enter-active,
.slide-leave-active {
  transition: transform 0.3s ease, width 0.3s ease, opacity 0.3s ease;
}

.slide-enter-from {
  transform: translateX(100%);
  opacity: 0;
  width: 0%;
}

.slide-enter-to {
  transform: translateX(0);
  opacity: 1;
  width: 20%;
}

.slide-leave-from {
  transform: translateX(0);
  opacity: 1;
  width: 20%;
}

.slide-leave-to {
  transform: translateX(100%);
  opacity: 0;
  width: 0%;
}
</style>
