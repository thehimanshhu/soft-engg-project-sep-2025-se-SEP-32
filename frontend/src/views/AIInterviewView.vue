<template>
  <div
    v-if="!showOnboarding"
    class="bg-white min-h-screen overflow-hidden font-inter-tight font-medium tracking-tight leading-snug flex"
  >
    <!-- INTERVIEW LEFT SIDE -->
    <div class="flex-1">
      <!-- Header -->
      <div class="bg-white sticky top-0 py-2 px-6 flex justify-between items-center z-10">
        <div>
          <h1 class="text-gray-900 text-lg font-bold">Screening Interview</h1>
          <p v-if="job" class="text-gray-500 text-sm">
            {{ job.title }} <span v-if="job.location"> — {{ job.location }}</span>
          </p>
        </div>

        <div class="text-right">
          <p class="text-gray-700 text-sm">{{ formatTime(timer) }}</p>
          <p class="text-green-600 text-xs">Connected</p>
        </div>
      </div>

      <!-- Main Interview UI -->
      <div class="pt-4 pb-10 px-4">
        <div class="relative flex flex-col items-center justify-center h-[78vh] rounded-3xl bg-gray-100 overflow-hidden">

          <!-- AI Avatar -->
          <div class="absolute inset-0 flex items-center justify-center">
            <div
              class="w-56 h-56 rounded-full shadow-lg bg-gradient-to-br from-blue-400 to-blue-600 animate-pulse"
            ></div>
          </div>

          <!-- AI Label -->
          <div class="absolute bottom-8 left-8 bg-white/70 backdrop-blur-md px-4 py-2 rounded-full shadow">
            <p class="text-gray-700 text-sm">AI Interviewer</p>
          </div>

          <!-- YOU Avatar -->
          <div class="absolute bottom-8 right-8 flex flex-col items-center">
            <div class="w-20 h-20 bg-gray-300 rounded-full shadow"></div>
            <span class="text-xs text-gray-600 mt-1">You</span>
          </div>

          <!-- Mic + Replay -->
          <div class="absolute bottom-10 flex gap-6">
            <button
              @click="replayQuestion"
              :disabled="!lastQuestionAudio || isAISpeaking"
              class="w-16 h-16 bg-gray-200 hover:bg-gray-300 text-gray-700 rounded-full flex items-center justify-center shadow transition disabled:opacity-40"
            >
              ⟳
            </button>

            <button
              @click="toggleMic"
              :disabled="isPreparing || isAISpeaking"
              :class="[
                'w-20 h-20 rounded-full flex items-center justify-center shadow transition transform',
                isRecording ? 'bg-red-600 text-white' : 'bg-blue-600 text-white hover:scale-110',
                isAISpeaking ? 'opacity-40 cursor-not-allowed' : ''
              ]"
            >
              <span v-if="!isRecording">🎤</span>
              <span v-else>■</span>
            </button>
          </div>
        </div>
      </div>

      <!-- End Interview -->
      <div class="fixed bottom-6 left-1/2 transform -translate-x-1/2">
        <button
          @click="endInterview"
          class="w-12 h-12 bg-red-600 text-white rounded-full shadow flex items-center justify-center hover:bg-red-700 transition"
        >
          ✖
        </button>
      </div>
    </div>

    <!-- RIGHT SIDE INSTRUCTION PANEL -->
    <div class="w-80 bg-gray-50 border-l border-gray-200 p-6 hidden md:block">
      <h2 class="text-lg font-semibold text-gray-900 mb-4">Instructions</h2>

      <div class="space-y-4 text-gray-700">
        <!-- AI speaking -->
        <div v-if="isAISpeaking">
          <strong>AI is speaking, please listen…</strong>
        </div>

        <!-- Ready to answer -->
        <div v-if="!isAISpeaking && !isRecording">
          🎤 <strong>Tap the mic to start recording.</strong><br />
          Speak your answer clearly.
        </div>

        <!-- Recording -->
        <div v-if="isRecording" class="text-red-600">
          <strong>Recording… speak now.</strong><br />
          Tap again to stop when finished.
        </div>

        <!-- Loading next question -->
        <div v-if="isLoadingNext">
          <strong>Loading next question…</strong>
        </div>
      </div>
    </div>
  </div>

  <!-- Onboarding -->
  <div v-else class="bg-white min-h-screen flex items-start justify-center pt-16">
    <div class="max-w-2xl mx-auto pt-8">
      <h2 class="text-2xl font-bold mb-4">Overview</h2>
      <p class="mb-6 text-gray-700">
        Before your AI-powered screening interview begins, please review the guidelines.
      </p>

      <ul class="text-gray-700 space-y-2 mb-6">
        <li>• Speak clearly</li>
        <li>• Keep your microphone enabled</li>
        <li>• Stay focused during the interview</li>
        <li>• No switching tabs during the interview</li>
      </ul>

      <button
        @click="startInterview"
        class="px-5 py-2 bg-blue-600 text-white rounded-full hover:bg-blue-700 transition"
      >
        Start Interview →
      </button>
    </div>
  </div>
</template>

<script>
import apiClient from "../services/api";
import { toast } from "vue-sonner";

export default {
  name: "InterviewView",

  data() {
    return {
      showOnboarding: true,
      sessionId: null,
      testResultId: null,
      job: null,

      timer: 0,
      timerInterval: null,

      isPreparing: false,
      isAISpeaking: false,
      isLoadingNext: false,

      mediaRecorder: null,
      recordedChunks: [],
      isRecording: false,
      lastQuestionAudio: null,
    };
  },

  mounted() {
    this.testResultId = this.$route.params.testResultId;
  },

  methods: {
    formatTime(seconds) {
      return `${String(Math.floor(seconds / 60)).padStart(2, "0")}:${String(
        seconds % 60
      ).padStart(2, "0")}`;
    },

    startTimer() {
      this.timerInterval = setInterval(() => this.timer++, 1000);
    },

    stopTimer() {
      clearInterval(this.timerInterval);
    },

    // -------------------------------
    // START INTERVIEW
    // -------------------------------
    async startInterview() {
      try {
        this.showOnboarding = false;
        this.isPreparing = true;

        const res = await apiClient.post("/start_session", {
          test_result_id: this.testResultId,
        });

        this.sessionId = res.data.session_id;

        await this.fetchNextQuestion();
        this.startTimer();
      } catch (e) {
        console.error(e);
        toast.error("Unable to start session");
      } finally {
        this.isPreparing = false;
      }
    },

    // -------------------------------
    // FETCH QUESTION AUDIO
    // -------------------------------
    async fetchNextQuestion() {
      this.isAISpeaking = true;
      this.isLoadingNext = false;

      try {
        const resp = await apiClient.get(`/get_question/${this.sessionId}`, {
          responseType: "blob",
        });

        const url = URL.createObjectURL(resp.data);
        this.lastQuestionAudio = url;

        await new Audio(url).play();

      } catch (e) {
        console.error(e);
        toast.error("Error loading question");
      } finally {
        this.isAISpeaking = false;
      }
    },

    replayQuestion() {
      if (this.lastQuestionAudio) new Audio(this.lastQuestionAudio).play();
    },

    // -------------------------------
    // RECORDING
    // -------------------------------
    async toggleMic() {
      if (this.isAISpeaking) return;

      if (this.isRecording) this.stopRecording();
      else await this.startRecording();
    },

    async startRecording() {
      this.recordedChunks = [];
      this.isRecording = true;

      let stream = await navigator.mediaDevices.getUserMedia({ audio: true });

      this.mediaRecorder = new MediaRecorder(stream);

      this.mediaRecorder.ondataavailable = (e) => {
        if (e.data.size > 0) this.recordedChunks.push(e.data);
      };

      this.mediaRecorder.onstop = async () => {
        const blob = new Blob(this.recordedChunks, { type: "audio/webm" });

        if (blob.size < 400) {
          toast.error("No audio detected.");
          return;
        }

        this.isLoadingNext = true;

        await this.submitAudio(blob);
        stream.getTracks().forEach((t) => t.stop());
      };

      this.mediaRecorder.start(300);
    },

    stopRecording() {
      if (this.mediaRecorder && this.mediaRecorder.state !== "inactive") {
        this.isRecording = false;
        this.mediaRecorder.stop();
      }
    },

    // -------------------------------
    // SUBMIT AUDIO
    // -------------------------------
    async submitAudio(blob) {
      const f = new FormData();
      f.append("file", blob, "answer.webm");

      try {
        const response = await apiClient.post(
          `/submit_audio/${this.sessionId}`,
          f,
          { headers: { "Content-Type": "multipart/form-data" } }
        );

        if (response.data.next_question) {
          await this.fetchNextQuestion();
        } else {
          this.endInterview();
        }

      } catch (e) {
        console.error(e);
        toast.error("Error submitting answer");
      } finally {
        this.isLoadingNext = false;
      }
    },

    endInterview() {
      this.stopTimer();
      this.$router.push("/home");
    },
  },
};
</script>

<style scoped></style>
