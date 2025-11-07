<template>
  <div class="bg-background-light dark:bg-background-dark min-h-screen">
    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pt-6 pb-12">
      <!-- HR View -->
      <template v-if="authStore.isHR">
        <!-- Back Button -->
        <button
          @click="goBack"
          class="btn-secondary mb-6 flex items-center text-sm"
        >
          <svg
            class="w-4 h-4 mr-2"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
          >
            <path
              stroke-linecap="round"
              stroke-linejoin="round"
              stroke-width="2"
              d="M15 19l-7-7 7-7"
            ></path>
          </svg>
          Back to Jobs
        </button>

        <!-- Job Header -->
        <div class="mb-8">
          <h1 class="text-3xl font-bold text-gray-900 dark:text-white mb-2">
            {{ job.title }}
          </h1>
          <div class="flex flex-wrap gap-2 text-sm">
            <span
              class="px-3 py-1 rounded-full bg-gray-100 dark:bg-gray-800 text-gray-700 dark:text-gray-300"
            >
              Level: {{ job.level || 'Senior' }}
            </span>
            <span
              v-for="skill in job.requiredSkills"
              :key="skill"
              class="px-3 py-1 rounded-full bg-primary/10 text-primary dark:bg-primary/20"
            >
              {{ skill }}
            </span>
          </div>
        </div>

        <!-- TABS -->
        <TabGroup as="div">
          <TabList
            class="relative flex mb-8 dark:border-border-dark/50 space-x-8 border-b-[1px] w-full"
          >
            <!-- JD TAB -->
            <Tab v-slot="{ selected }" as="template">
              <button
                class="relative inline-flex items-center justify-center pb-4 text-md font-medium focus:outline-none"
                :class="
                  selected
                    ? 'text-gray-800 dark:text-blue-400 border-b-2 border-blue-600 dark:border-blue-400'
                    : 'text-gray-500 dark:text-gray-400 border-b-2 border-transparent'
                "
              >
                <IconFileText class="w-5 h-5 mr-2" :stroke-width="1.5" />
                JD
              </button>
            </Tab>

            <!-- Candidates -->
            <Tab v-slot="{ selected }" as="template">
              <button
                class="relative inline-flex items-center justify-center pb-4 text-md font-medium focus:outline-none"
                :class="
                  selected
                    ? 'text-gray-800 dark:text-blue-400 border-b-2 border-blue-600 dark:border-blue-400'
                    : 'text-gray-500 dark:text-gray-400 border-b-2 border-transparent'
                "
              >
                <IconUsers class="w-5 h-5 mr-2" :stroke-width="1.5" />
                Candidates
                <span
                  v-if="candidates.length > 0"
                  class="ml-1 px-1.5 py-0.5 text-xs bg-gray-200 dark:bg-gray-700 text-gray-800 dark:text-gray-200 rounded-full"
                  >{{ candidates.length }}</span
                >
              </button>
            </Tab>

            <!-- AI Screening -->
            <Tab v-slot="{ selected }" as="template">
              <button
                class="relative inline-flex items-center justify-center pb-4 text-md font-medium focus:outline-none"
                :class="
                  selected
                    ? 'text-gray-800 dark:text-blue-400 border-b-2 border-blue-600 dark:border-blue-400'
                    : 'text-gray-500 dark:text-gray-400 border-b-2 border-transparent'
                "
              >
                <IconBrain class="w-5 h-5 mr-2" :stroke-width="1.5" />
                AI Screening
              </button>
            </Tab>

            <!-- Interviews -->
            <Tab v-slot="{ selected }" as="template">
              <button
                class="relative inline-flex items-center justify-center pb-4 text-md font-medium focus:outline-none"
                :class="
                  selected
                    ? 'text-gray-800 dark:text-blue-400 border-b-2 border-blue-600 dark:border-blue-400'
                    : 'text-gray-500 dark:text-gray-400 border-b-2 border-transparent'
                "
              >
                <IconVideo class="w-5 h-5 mr-2" :stroke-width="1.5" />
                Interviews
                <span
                  v-if="interviews.length > 0"
                  class="ml-1 px-1.5 py-0.5 text-xs bg-gray-200 dark:bg-gray-700 text-gray-800 dark:text-gray-200 rounded-full"
                  >{{ interviews.length }}</span
                >
              </button>
            </Tab>
          </TabList>

          <TabPanels>
            <!-- JD PANEL -->
            <TabPanel>
              <div
                class="bg-white dark:bg-gray-800 rounded-xl shadow-sm border border-gray-200 dark:border-gray-700 p-8"
              >
                <div class="flex items-center justify-between mb-6">
                  <h2
                    class="text-2xl font-semibold text-gray-900 dark:text-white"
                  >
                    Job Description
                  </h2>
                  <button
                    @click="copyDescription"
                    class="btn-secondary text-sm flex items-center space-x-1 relative z-10"
                  >
                    <IconClipboard :size="16" />
                    <span>Copy</span>
                  </button>
                </div>
                <pre
                  class="whitespace-pre-wrap font-sans text-gray-700 dark:text-gray-300 leading-relaxed"
                  >{{ jobDescription }}</pre
                >
              </div>
            </TabPanel>

            <!-- CANDIDATES PANEL -->
            <TabPanel>
              <div
                class="bg-white dark:bg-gray-800 rounded-lg shadow overflow-hidden"
              >
                <table class="w-full">
                  <thead class="bg-gray-50 dark:bg-gray-700">
                    <tr>
                      <th
                        class="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-300 uppercase tracking-wider"
                      >
                        <input type="checkbox" class="rounded" />
                      </th>
                      <th
                        class="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-300 uppercase tracking-wider"
                      >
                        Candidate Name
                      </th>
                      <th
                        class="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-300 uppercase tracking-wider"
                      >
                        Match %
                      </th>
                      <th
                        class="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-300 uppercase tracking-wider"
                      >
                        Email
                      </th>
                      <th
                        class="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-300 uppercase tracking-wider"
                      >
                        Experience
                      </th>
                      <th
                        class="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-300 uppercase tracking-wider"
                      >
                        Location
                      </th>
                      <th
                        class="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-300 uppercase tracking-wider"
                      >
                        Applied Date
                      </th>
                      <th
                        class="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-300 uppercase tracking-wider"
                      >
                        Skills
                      </th>
                      <th
                        class="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-300 uppercase tracking-wider"
                      >
                        Action
                      </th>
                    </tr>
                  </thead>
                  <tbody class="divide-y divide-gray-200 dark:divide-gray-700">
                    <tr
                      v-for="candidate in candidates"
                      :key="candidate.id"
                      class="hover:bg-gray-50 dark:hover:bg-gray-700"
                    >
                      <td class="px-6 py-4 whitespace-nowrap">
                        <input type="checkbox" class="rounded" />
                      </td>
                      <td class="px-6 py-4 whitespace-nowrap">
                        <div class="flex items-center">
                          <div
                            class="w-8 h-8 rounded-full bg-gray-300 dark:bg-gray-600 mr-3"
                          ></div>
                          <div>
                            <div
                              class="text-sm font-medium text-gray-900 dark:text-white"
                            >
                              {{ candidate.name }}
                            </div>
                            <a
                              :href="candidate.linkedin"
                              target="_blank"
                              class="text-xs text-primary hover:underline"
                              >linkedin.com/in/{{ candidate.id }}</a
                            >
                          </div>
                        </div>
                      </td>
                      <td class="px-6 py-4 whitespace-nowrap">
                        <span
                          class="text-sm font-medium"
                          :class="
                            candidate.match >= 90
                              ? 'text-emerald-600'
                              : 'text-amber-600'
                          "
                        >
                          {{ candidate.match }}%
                        </span>
                      </td>
                      <td
                        class="px-6 py-4 whitespace-nowrap text-sm text-gray-600 dark:text-gray-300"
                      >
                        {{ candidate.email }}
                      </td>
                      <td
                        class="px-6 py-4 whitespace-nowrap text-sm text-gray-600 dark:text-gray-300"
                      >
                        {{ candidate.experience }} years
                      </td>
                      <td
                        class="px-6 py-4 whitespace-nowrap text-sm text-gray-600 dark:text-gray-300"
                      >
                        {{ candidate.location }}
                      </td>
                      <td
                        class="px-6 py-4 whitespace-nowrap text-sm text-gray-600 dark:text-gray-300"
                      >
                        {{ formatDate(candidate.appliedDate) }}
                      </td>
                      <td class="px-6 py-4 whitespace-nowrap">
                        <div class="flex flex-wrap gap-1">
                          <span
                            v-for="skill in candidate.skills"
                            :key="skill"
                            class="px-2 py-0.5 text-xs rounded-full bg-primary/10 text-primary"
                          >
                            {{ skill }}
                          </span>
                        </div>
                      </td>
                      <td class="px-6 py-4 whitespace-nowrap">
                        <button
                          @click="openCandidateModal(candidate)"
                          class="text-sm text-primary hover:underline"
                        >
                          View
                        </button>
                      </td>
                    </tr>
                  </tbody>
                </table>
              </div>
            </TabPanel>

            <!-- AI SCREENING PANEL -->
            <TabPanel>
              <div class="space-y-8">
                <!-- AI Interview Summaries -->
                <div>
                  <h2
                    class="text-xl font-semibold text-gray-900 dark:text-white mb-4"
                  >
                    AI Interview Summaries
                  </h2>
                  <div class="space-y-4">
                    <div
                      v-for="summary in aiSummaries"
                      :key="summary.id"
                      class="bg-white dark:bg-gray-800 rounded-lg shadow-sm border border-gray-200 dark:border-gray-700 p-5"
                    >
                      <div class="flex items-start justify-between mb-2">
                        <h3 class="font-medium text-gray-900 dark:text-white">
                          {{ summary.name }} —
                          <span
                            :class="
                              summary.match >= 90
                                ? 'text-emerald-600'
                                : 'text-amber-600'
                            "
                            >{{ summary.match }}% Match</span
                          >
                        </h3>
                        <button
                          @click="openAISummaryModal(summary)"
                          class="text-primary hover:underline text-sm"
                        >
                          Details
                        </button>
                      </div>
                      <p class="text-sm text-gray-700 dark:text-gray-300 mb-1">
                        <strong>Strengths:</strong> {{ summary.strengths }}
                      </p>
                      <p class="text-sm text-gray-700 dark:text-gray-300">
                        <strong>AI Feedback:</strong> {{ summary.feedback }}
                      </p>
                    </div>
                  </div>
                </div>

                <!-- Schedule AI Interview -->
                <div
                  class="bg-white dark:bg-gray-800 rounded-lg shadow-sm border border-gray-200 dark:border-gray-700 p-6"
                >
                  <h2
                    class="text-xl font-semibold text-gray-900 dark:text-white mb-4"
                  >
                    Schedule AI Interview
                  </h2>
                  <div class="grid grid-cols-1 md:grid-cols-4 gap-4 items-end">
                    <div>
                      <label
                        class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1"
                        >Filter by AI Match Score (%)</label
                      >
                      <input
                        v-model.number="aiFilter.score"
                        type="number"
                        min="0"
                        max="100"
                        class="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:ring-primary focus:border-primary"
                      />
                    </div>
                    <div>
                      <label
                        class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1"
                        >Select Date</label
                      >
                      <input
                        v-model="aiFilter.date"
                        type="date"
                        class="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:ring-primary focus:border-primary"
                      />
                    </div>
                    <div>
                      <label
                        class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1"
                        >Select Time</label
                      >
                      <input
                        v-model="aiFilter.time"
                        type="time"
                        class="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:ring-primary focus:border-primary"
                      />
                    </div>
                    <div>
                      <button
                        @click="scheduleAIInterview"
                        class="w-full px-4 py-2 bg-primary text-white rounded-lg hover:bg-primary/90 transition-colors font-medium"
                      >
                        Schedule Interview
                      </button>
                    </div>
                  </div>
                </div>
              </div>
            </TabPanel>

            <!-- INTERVIEWS PANEL -->
            <TabPanel>
              <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                <div
                  v-for="interview in interviews"
                  :key="interview.id"
                  class="bg-white dark:bg-gray-800 rounded-xl shadow-sm border border-gray-200 dark:border-gray-700 p-5"
                >
                  <h3 class="font-semibold text-gray-900 dark:text-white mb-1">
                    {{ interview.name }}
                  </h3>
                  <p class="text-sm text-gray-600 dark:text-gray-400">
                    Date: {{ formatDate(interview.date) }}
                  </p>
                  <p class="text-sm text-gray-600 dark:text-gray-400">
                    Time: {{ interview.time }}
                  </p>
                  <p
                    class="text-sm font-medium mt-2"
                    :class="
                      interview.status === 'Done'
                        ? 'text-emerald-600'
                        : 'text-amber-600'
                    "
                  >
                    Status: {{ interview.status }}
                  </p>
                  <div class="flex gap-2 mt-4">
                    <button
                      class="flex-1 px-3 py-1.5 text-sm border border-gray-300 dark:border-gray-600 rounded-lg text-gray-700 dark:text-gray-300 hover:bg-gray-50 dark:hover:bg-gray-700 transition-colors"
                    >
                      Join Meet
                    </button>
                    <button
                      @click="openInterviewModal(interview)"
                      class="flex-1 px-3 py-1.5 text-sm border border-gray-300 dark:border-gray-600 rounded-lg text-gray-700 dark:text-gray-300 hover:bg-gray-50 dark:hover:bg-gray-700 transition-colors"
                    >
                      View
                    </button>
                  </div>
                </div>
              </div>
            </TabPanel>
          </TabPanels>
        </TabGroup>

        <!-- CANDIDATE MODAL -->
        <div
          v-if="showCandidateModal"
          class="fixed inset-0 bg-black bg-opacity-50 z-50 flex items-center justify-center p-4"
        >
          <div
            class="bg-white dark:bg-gray-800 rounded-xl shadow-2xl max-w-4xl w-full max-h-[90vh] overflow-y-auto"
          >
            <div
              class="sticky top-0 bg-white dark:bg-gray-800 p-6 border-b border-gray-200 dark:border-gray-700 flex items-center justify-between"
            >
              <div class="flex items-center space-x-4">
                <button
                  @click="closeCandidateModal"
                  class="flex items-center text-gray-600 dark:text-gray-400 hover:text-gray-800 dark:hover:text-gray-200 transition-colors"
                >
                  <svg
                    class="w-5 h-5 mr-1"
                    fill="none"
                    stroke="currentColor"
                    viewBox="0 0 24 24"
                  >
                    <path
                      stroke-linecap="round"
                      stroke-linejoin="round"
                      stroke-width="2"
                      d="M15 19l-7-7 7-7"
                    ></path>
                  </svg>
                  <span class="text-sm">Back</span>
                </button>
                <div>
                  <h2
                    class="text-xl font-semibold text-gray-900 dark:text-white"
                  >
                    {{ selectedCandidate.name }}
                  </h2>
                  <p class="text-sm text-gray-600 dark:text-gray-400">
                    Match Score:
                    <span class="text-primary font-medium"
                      >{{ selectedCandidate.match }}%</span
                    >
                  </p>
                </div>
              </div>
              <button
                @click="closeCandidateModal"
                class="text-gray-400 hover:text-gray-600 dark:text-gray-400 dark:hover:text-gray-200"
              >
                <IconX :size="24" />
              </button>
            </div>
            <div class="p-6">
              <!-- Resume Section -->
              <div class="mb-6">
                <h4 class="font-medium text-gray-900 dark:text-white mb-2">
                  Resume
                </h4>
                <div
                  class="bg-gray-50 dark:bg-gray-900 rounded-lg p-4 border border-gray-200 dark:border-gray-700"
                >
                  <p class="text-sm text-gray-700 dark:text-gray-300 mb-2">
                    Resume:
                  </p>
                  <ul
                    class="text-sm text-gray-600 dark:text-gray-400 space-y-1"
                  >
                    <li>
                      • Senior Data Analyst with 8+ years experience in data
                      visualization and analytics.
                    </li>
                    <li>
                      • Proficient in Python, SQL, Tableau; led 15+ projects at
                      Fortune 500 companies.
                    </li>
                    <li>
                      • Expertise in machine learning models and A/B testing;
                      reduced costs by 25%.
                    </li>
                    <li>
                      • Strong stakeholder communication; presented to C-suite
                      executives.
                    </li>
                    <li>
                      • Education: MS in Data Science, Stanford University
                      (2020).
                    </li>
                  </ul>
                </div>
              </div>

              <!-- Match Score Detail -->
              <div>
                <h4 class="font-medium text-gray-900 dark:text-white mb-2">
                  Match Score Detail
                </h4>
                <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div class="bg-blue-50 dark:bg-blue-900/20 rounded-lg p-4">
                    <h5
                      class="font-semibold text-blue-900 dark:text-blue-300 mb-2"
                    >
                      Overall: {{ selectedCandidate.match }}%
                    </h5>
                    <div class="space-y-2">
                      <div class="flex justify-between text-sm">
                        <span>Technical Skills</span>
                        <span>95%</span>
                      </div>
                      <div class="flex justify-between text-sm">
                        <span>Experience Match</span>
                        <span>90%</span>
                      </div>
                      <div class="flex justify-between text-sm">
                        <span>Location Fit</span>
                        <span>85%</span>
                      </div>
                    </div>
                  </div>
                  <div class="bg-green-50 dark:bg-green-900/20 rounded-lg p-4">
                    <h5
                      class="font-semibold text-green-900 dark:text-green-300 mb-2"
                    >
                      Key Strengths
                    </h5>
                    <ul
                      class="text-sm text-green-700 dark:text-green-300 space-y-1"
                    >
                      <li>• Python & SQL expertise matches 100%</li>
                      <li>• 8 years experience exceeds requirement</li>
                      <li>• Data visualization skills perfect fit</li>
                    </ul>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- AI SUMMARY MODAL -->
        <div
          v-if="showAISummaryModal"
          class="fixed inset-0 bg-black bg-opacity-50 z-50 flex items-center justify-center p-4"
        >
          <div
            class="bg-white dark:bg-gray-800 rounded-xl shadow-2xl max-w-4xl w-full max-h-[90vh] overflow-y-auto"
          >
            <div
              class="sticky top-0 bg-white dark:bg-gray-800 p-6 border-b border-gray-200 dark:border-gray-700 flex items-center justify-between"
            >
              <div class="flex items-center space-x-4">
                <button
                  @click="closeAISummaryModal"
                  class="flex items-center text-gray-600 dark:text-gray-400 hover:text-gray-800 dark:hover:text-gray-200 transition-colors"
                >
                  <svg
                    class="w-5 h-5 mr-1"
                    fill="none"
                    stroke="currentColor"
                    viewBox="0 0 24 24"
                  >
                    <path
                      stroke-linecap="round"
                      stroke-linejoin="round"
                      stroke-width="2"
                      d="M15 19l-7-7 7-7"
                    ></path>
                  </svg>
                  <span class="text-sm">Back</span>
                </button>
                <div>
                  <h2
                    class="text-xl font-semibold text-gray-900 dark:text-white"
                  >
                    {{ selectedSummary.name }} - AI Interview Summary
                  </h2>
                  <p class="text-sm text-gray-600 dark:text-gray-400">
                    Match Score:
                    <span class="text-primary font-medium"
                      >{{ selectedSummary.match }}%</span
                    >
                  </p>
                </div>
              </div>
              <button
                @click="closeAISummaryModal"
                class="text-gray-400 hover:text-gray-600 dark:text-gray-400 dark:hover:text-gray-200"
              >
                <IconX :size="24" />
              </button>
            </div>
            <div class="p-6">
              <!-- Conversation -->
              <div class="mb-6">
                <h4 class="font-medium text-gray-900 dark:text-white mb-2">
                  Conversation Transcript
                </h4>
                <div
                  class="bg-gray-50 dark:bg-gray-900 rounded-lg p-4 border border-gray-200 dark:border-gray-700"
                >
                  <div class="space-y-3">
                    <div class="flex justify-start">
                      <div
                        class="bg-white dark:bg-gray-800 rounded-lg p-3 max-w-xs"
                      >
                        <p class="text-sm text-gray-700 dark:text-gray-300">
                          AI: Tell me about your experience with Python data
                          analysis.
                        </p>
                      </div>
                    </div>
                    <div class="flex justify-end">
                      <div
                        class="bg-primary text-white rounded-lg p-3 max-w-xs"
                      >
                        <p class="text-sm">
                          {{ selectedSummary.name }}: I've used Python for 6
                          years, primarily Pandas and NumPy for ETL and
                          visualization.
                        </p>
                      </div>
                    </div>
                    <div class="flex justify-start">
                      <div
                        class="bg-white dark:bg-gray-800 rounded-lg p-3 max-w-xs"
                      >
                        <p class="text-sm text-gray-700 dark:text-gray-300">
                          AI: How would you handle missing data in a dataset?
                        </p>
                      </div>
                    </div>
                    <div class="flex justify-end">
                      <div
                        class="bg-primary text-white rounded-lg p-3 max-w-xs"
                      >
                        <p class="text-sm">
                          {{ selectedSummary.name }}: I'd use imputation
                          techniques like mean/median for numerical, mode for
                          categorical, or advanced methods like KNN.
                        </p>
                      </div>
                    </div>
                  </div>
                </div>
              </div>

              <!-- Skills Breakdown -->
              <div class="mb-6">
                <h4 class="font-medium text-gray-900 dark:text-white mb-2">
                  Skills Breakdown
                </h4>
                <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
                  <div>
                    <h5
                      class="font-semibold text-gray-900 dark:text-white mb-3"
                    >
                      Soft Skills
                    </h5>
                    <div class="space-y-2">
                      <div class="flex justify-between text-sm">
                        <span>Communication</span>
                        <span>90%</span>
                      </div>
                      <div class="flex justify-between text-sm">
                        <span>Problem Solving</span>
                        <span>85%</span>
                      </div>
                      <div class="flex justify-between text-sm">
                        <span>Teamwork</span>
                        <span>80%</span>
                      </div>
                    </div>
                  </div>
                  <div>
                    <h5
                      class="font-semibold text-gray-900 dark:text-white mb-3"
                    >
                      Technical Skills
                    </h5>
                    <div class="space-y-2">
                      <div class="flex justify-between text-sm">
                        <span>Python</span>
                        <span>95%</span>
                      </div>
                      <div class="flex justify-between text-sm">
                        <span>SQL</span>
                        <span>90%</span>
                      </div>
                      <div class="flex justify-between text-sm">
                        <span>Data Visualization</span>
                        <span>85%</span>
                      </div>
                    </div>
                  </div>
                </div>
              </div>

              <!-- AI Feedback -->
              <div>
                <h4 class="font-medium text-gray-900 dark:text-white mb-2">
                  Detailed AI Feedback
                </h4>
                <p class="text-sm text-gray-700 dark:text-gray-300">
                  {{ selectedSummary.feedback }}
                </p>
              </div>
            </div>
          </div>
        </div>

        <!-- INTERVIEW DETAIL MODAL -->
        <div
          v-if="showInterviewModal"
          class="fixed inset-0 bg-black bg-opacity-50 z-50 flex items-center justify-center p-4"
        >
          <div
            class="bg-white dark:bg-gray-800 rounded-xl shadow-2xl max-w-6xl w-full max-h-[90vh] overflow-y-auto"
          >
            <div
              class="relative border-b border-gray-200 dark:border-gray-700 flex items-center justify-between"
            >
              <div class="flex items-center space-x-4">
                <button
                  @click="closeInterviewModal"
                  class="flex items-center text-gray-600 dark:text-gray-400 hover:text-gray-800 dark:hover:text-gray-200 transition-colors"
                >
                  <svg
                    class="w-5 h-5 mr-1"
                    fill="none"
                    stroke="currentColor"
                    viewBox="0 0 24 24"
                  >
                    <path
                      stroke-linecap="round"
                      stroke-linejoin="round"
                      stroke-width="2"
                      d="M15 19l-7-7 7-7"
                    ></path>
                  </svg>
                  <span class="text-sm">Back</span>
                </button>
                <div>
                  <h2
                    class="text-xl font-semibold text-gray-900 dark:text-white"
                  >
                    {{ selectedInterview.name }} - Interview Details
                  </h2>
                  <p class="text-sm text-gray-600 dark:text-gray-400">
                    Date: {{ formatDate(selectedInterview.date) }} | Time:
                    {{ selectedInterview.time }} | Status:
                    <span
                      :class="
                        selectedInterview.status === 'Done'
                          ? 'text-emerald-600'
                          : 'text-amber-600'
                      "
                      >{{ selectedInterview.status }}</span
                    >
                  </p>
                </div>
              </div>
              <button
                @click="closeInterviewModal"
                class="text-gray-400 hover:text-gray-600 dark:text-gray-400 dark:hover:text-gray-200"
              >
                <IconX :size="24" />
              </button>
            </div>
            <div class="p-6">
              <!-- Candidate Resume Section -->
              <div class="mb-8">
                <h3
                  class="text-lg font-semibold text-gray-900 dark:text-white mb-4"
                >
                  Candidate Resume
                </h3>
                <div
                  class="bg-white dark:bg-gray-800 border border-gray-200 dark:border-gray-700 rounded-lg p-6"
                >
                  <!-- Personal Info -->
                  <div class="mb-6">
                    <h4
                      class="font-semibold text-gray-900 dark:text-white mb-3"
                    >
                      Personal Information
                    </h4>
                    <div
                      class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4"
                    >
                      <div>
                        <p class="text-sm text-gray-600 dark:text-gray-400">
                          Full Name
                        </p>
                        <p class="font-medium text-gray-900 dark:text-white">
                          {{ selectedInterview.candidateInfo.fullName }}
                        </p>
                      </div>
                      <div>
                        <p class="text-sm text-gray-600 dark:text-gray-400">
                          Email
                        </p>
                        <p class="font-medium text-gray-900 dark:text-white">
                          {{ selectedInterview.candidateInfo.email }}
                        </p>
                      </div>
                      <div>
                        <p class="text-sm text-gray-600 dark:text-gray-400">
                          Phone
                        </p>
                        <p class="font-medium text-gray-900 dark:text-white">
                          {{ selectedInterview.candidateInfo.phone }}
                        </p>
                      </div>
                      <div>
                        <p class="text-sm text-gray-600 dark:text-gray-400">
                          Location
                        </p>
                        <p class="font-medium text-gray-900 dark:text-white">
                          {{ selectedInterview.candidateInfo.location }}
                        </p>
                      </div>
                    </div>
                  </div>

                  <!-- Professional Summary -->
                  <div class="mb-6">
                    <h4
                      class="font-semibold text-gray-900 dark:text-white mb-3"
                    >
                      Professional Summary
                    </h4>
                    <p
                      class="text-gray-700 dark:text-gray-300 text-sm leading-relaxed"
                    >
                      {{ selectedInterview.candidateInfo.summary }}
                    </p>
                  </div>

                  <!-- Work Experience -->
                  <div class="mb-6">
                    <h4
                      class="font-semibold text-gray-900 dark:text-white mb-3"
                    >
                      Work Experience
                    </h4>
                    <div class="space-y-4">
                      <div
                        v-for="exp in selectedInterview.candidateInfo
                          .experience"
                        :key="exp.company"
                        class="border-l-4 border-primary pl-4"
                      >
                        <div class="flex justify-between items-start mb-1">
                          <h5
                            class="font-semibold text-gray-900 dark:text-white"
                          >
                            {{ exp.position }}
                          </h5>
                          <span
                            class="text-sm text-gray-500 dark:text-gray-400"
                            >{{ exp.period }}</span
                          >
                        </div>
                        <p class="text-sm text-primary font-medium mb-1">
                          {{ exp.company }}
                        </p>
                        <p class="text-sm text-gray-600 dark:text-gray-300">
                          {{ exp.description }}
                        </p>
                        <div class="mt-2 flex flex-wrap gap-1">
                          <span
                            v-for="skill in exp.technologies"
                            :key="skill"
                            class="px-2 py-1 text-xs rounded-full bg-gray-100 dark:bg-gray-700 text-gray-700 dark:text-gray-300"
                          >
                            {{ skill }}
                          </span>
                        </div>
                      </div>
                    </div>
                  </div>

                  <!-- Skills -->
                  <div class="mb-6">
                    <h4
                      class="font-semibold text-gray-900 dark:text-white mb-3"
                    >
                      Technical Skills
                    </h4>
                    <div
                      class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4"
                    >
                      <div
                        v-for="category in selectedInterview.candidateInfo
                          .skills"
                        :key="category.category"
                      >
                        <h5
                          class="font-medium text-gray-900 dark:text-white mb-2"
                        >
                          {{ category.category }}
                        </h5>
                        <div class="flex flex-wrap gap-1">
                          <span
                            v-for="skill in category.items"
                            :key="skill"
                            class="px-2 py-1 text-xs rounded-full bg-primary/10 text-primary"
                          >
                            {{ skill }}
                          </span>
                        </div>
                      </div>
                    </div>
                  </div>

                  <!-- Education -->
                  <div class="mb-6">
                    <h4
                      class="font-semibold text-gray-900 dark:text-white mb-3"
                    >
                      Education
                    </h4>
                    <div class="space-y-3">
                      <div
                        v-for="edu in selectedInterview.candidateInfo.education"
                        :key="edu.degree"
                        class="flex justify-between items-start"
                      >
                        <div>
                          <h5 class="font-medium text-gray-900 dark:text-white">
                            {{ edu.degree }}
                          </h5>
                          <p class="text-sm text-primary">
                            {{ edu.institution }}
                          </p>
                        </div>
                        <span
                          class="text-sm text-gray-500 dark:text-gray-400"
                          >{{ edu.year }}</span
                        >
                      </div>
                    </div>
                  </div>

                  <!-- Certifications -->
                  <div>
                    <h4
                      class="font-semibold text-gray-900 dark:text-white mb-3"
                    >
                      Certifications
                    </h4>
                    <div class="flex flex-wrap gap-2">
                      <span
                        v-for="cert in selectedInterview.candidateInfo
                          .certifications"
                        :key="cert"
                        class="px-3 py-1 text-sm rounded-full bg-green-100 dark:bg-green-900/20 text-green-800 dark:text-green-300"
                      >
                        {{ cert }}
                      </span>
                    </div>
                  </div>
                </div>
              </div>

              <!-- Interview Notes -->
              <div class="mb-6">
                <h4 class="font-medium text-gray-900 dark:text-white mb-2">
                  Interview Notes
                </h4>
                <div
                  class="bg-yellow-50 dark:bg-yellow-900/20 rounded-lg p-4 border border-yellow-200 dark:border-yellow-800"
                >
                  <p class="text-sm text-yellow-800 dark:text-yellow-300">
                    {{ selectedInterview.notes }}
                  </p>
                </div>
              </div>

              <!-- Action Buttons -->
              <div class="flex gap-3 justify-end"></div>
            </div>
          </div>
        </div>
      </template>

      <!-- Applicant View -->
      <template v-else>
        <!-- Back Button -->
        <button
          @click="goBack"
          class="btn-secondary mb-6 flex items-center text-sm"
        >
          <svg
            class="w-4 h-4 mr-2"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
          >
            <path
              stroke-linecap="round"
              stroke-linejoin="round"
              stroke-width="2"
              d="M15 19l-7-7 7-7"
            ></path>
          </svg>
          Back to Jobs
        </button>

        <!-- Job Header -->
        <div class="mb-8">
          <h1 class="text-3xl font-bold text-gray-900 dark:text-white mb-2">
            {{ job.title }}
          </h1>
          <div class="flex flex-wrap gap-2 text-sm">
            <span
              class="px-3 py-1 rounded-full bg-gray-100 dark:bg-gray-800 text-gray-700 dark:text-gray-300"
            >
              Level: {{ job.level || 'Senior' }}
            </span>
            <span
              v-for="skill in job.requiredSkills"
              :key="skill"
              class="px-3 py-1 rounded-full bg-primary/10 text-primary dark:bg-primary/20"
            >
              {{ skill }}
            </span>
          </div>
        </div>

        <!-- TABS -->
        <TabGroup :defaultIndex="applicationStatus ? 1 : 0" as="div">
          <TabList
            class="relative flex mb-8 dark:border-border-dark/50 space-x-8 border-b-[1px] w-full"
          >
            <!-- JD TAB -->
            <Tab v-slot="{ selected }" as="template">
              <button
                class="relative inline-flex items-center justify-center pb-2 text-md font-medium focus:outline-none"
                :class="
                  selected
                    ? 'text-gray-800 dark:text-blue-400 border-b-2 border-blue-600 dark:border-blue-400'
                    : 'text-gray-500 dark:text-gray-400 border-b-2 border-transparent'
                "
              >
                <IconFileText class="w-5 h-5 mr-2" :stroke-width="1.5" />
                JD
              </button>
            </Tab>

            <!-- Interviews -->
            <Tab v-if="applicationStatus" v-slot="{ selected }" as="template">
              <button
                class="relative inline-flex items-center justify-center pb-2 text-md font-medium focus:outline-none"
                :class="
                  selected
                    ? 'text-gray-800 dark:text-blue-400 border-b-2 border-blue-600 dark:border-blue-400'
                    : 'text-gray-500 dark:text-gray-400 border-b-2 border-transparent'
                "
              >
                <IconVideo class="w-5 h-5 mr-2" :stroke-width="1.5" />
                Interviews
              </button>
            </Tab>
          </TabList>

          <TabPanels>
            <!-- JD PANEL -->
            <TabPanel>
              <div
                class="bg-white dark:bg-gray-800 rounded-xl shadow-sm border border-gray-200 dark:border-gray-700 p-8"
              >
                <div class="flex items-center justify-between mb-6">
                  <h2
                    class="text-2xl font-semibold text-gray-900 dark:text-white"
                  >
                    Job Description
                  </h2>
                  <button
                    @click="copyDescription"
                    class="btn-secondary text-sm flex items-center space-x-1 relative z-10"
                  >
                    <IconClipboard :size="16" />
                    <span>Copy to Clipboard</span>
                  </button>
                </div>
                <pre
                  class="whitespace-pre-wrap font-sans text-gray-700 dark:text-gray-300 leading-relaxed"
                  >{{ jobDescription }}</pre
                >
              </div>
            </TabPanel>

            <!-- INTERVIEWS PANEL -->
            <TabPanel v-if="applicationStatus">
              <div
                class="bg-white dark:bg-gray-800 rounded-xl shadow-sm border border-gray-200 dark:border-gray-700 p-8"
              >
                <h2
                  class="text-2xl font-semibold text-gray-900 dark:text-white mb-6"
                >
                  Your Interview
                </h2>
                <div
                  class="p-4 bg-blue-50 dark:bg-blue-900/20 rounded-lg border border-blue-200 dark:border-blue-800"
                >
                  <h3
                    class="text-lg font-semibold text-blue-900 dark:text-blue-300 mb-2"
                  >
                    Application Status: {{ applicationStatus }}
                  </h3>
                  <p class="text-blue-700 dark:text-blue-300 mb-3">
                    {{
                      applicationStatus === 'Applied'
                        ? 'Your application has been submitted. Ready to start the AI interview?'
                        : applicationStatus === 'Under Review'
                        ? 'Your interview is in progress.'
                        : 'Your interview has been completed.'
                    }}
                  </p>
                  <button
                    v-if="applicationStatus === 'Applied'"
                    @click="startInterview"
                    class="btn-primary"
                  >
                    Start AI Interview
                  </button>
                </div>
              </div>
            </TabPanel>
          </TabPanels>
        </TabGroup>
      </template>
    </div>
  </div>
</template>

<script>
import { useAuthStore } from '../stores/authStore';
import { useApplicationStore } from '../stores/applicationStore';
import { formatDate } from '@/utils/formatters';
import jobsData from '@/assets/jobs.json';
import { TabGroup, TabList, Tab, TabPanels, TabPanel } from '@headlessui/vue';
import {
  IconClipboard,
  IconX,
  IconFileText,
  IconUsers,
  IconBrain,
  IconVideo,
} from '@tabler/icons-vue';

// ALL MOCK DATA
const mockCandidates = [
  {
    id: 'liam-johnson',
    name: 'Liam Johnson',
    linkedin: 'https://linkedin.com/in/liamjohnson',
    match: 92,
    email: 'liam.j@example.com',
    experience: 8,
    location: 'San Francisco',
    appliedDate: '2024-06-25',
    skills: ['Python', 'Data Science', 'SQL'],
  },
  {
    id: 'olivia-chen',
    name: 'Olivia Chen',
    linkedin: 'https://linkedin.com/in/oliviachen',
    match: 88,
    email: 'olivia.c@example.com',
    experience: 6,
    location: 'New York',
    appliedDate: '2024-06-24',
    skills: ['Python', 'SQL'],
  },
  {
    id: 'sophia-miller',
    name: 'Sophia Miller',
    linkedin: 'https://linkedin.com/in/sophiamiller',
    match: 85,
    email: 'sophia.m@example.com',
    experience: 5,
    location: 'Remote',
    appliedDate: '2024-06-23',
    skills: ['Python', 'Machine Learning'],
  },
];

const aiSummaries = [
  {
    id: 'liam',
    name: 'Liam Johnson',
    match: 92,
    strengths: 'Strong analytical reasoning, proficient in Python & SQL.',
    feedback:
      'Confident communicator, excellent data interpretation skills. Recommended for next round.',
  },
  {
    id: 'olivia',
    name: 'Olivia Chen',
    match: 88,
    strengths:
      'Solid statistical background, clear understanding of ML models.',
    feedback:
      'Needs improvement in presentation clarity. Suitable for technical interview.',
  },
];

const interviews = [
  {
    id: '1',
    name: 'Liam Johnson',
    date: '2025-10-18',
    time: '3:00 PM',
    status: 'Pending',
    candidateInfo: {
      fullName: 'Liam Johnson',
      email: 'liam.j@example.com',
      phone: '+1 (555) 123-4567',
      location: 'San Francisco, CA',
      summary:
        'Senior Data Analyst with 8+ years of experience in data visualization, machine learning, and business intelligence. Proven track record of delivering data-driven solutions that improve business outcomes by 25%. Strong expertise in Python, SQL, Tableau, and statistical analysis.',
      experience: [
        {
          position: 'Senior Data Analyst',
          company: 'TechCorp Inc.',
          period: '2020 - Present',
          description:
            'Led data analysis projects that improved operational efficiency by 30%. Developed predictive models for customer behavior analysis.',
          technologies: ['Python', 'SQL', 'Tableau', 'Machine Learning', 'AWS'],
        },
        {
          position: 'Data Analyst',
          company: 'DataSystems LLC',
          period: '2017 - 2020',
          description:
            'Created dashboards and reports for stakeholders. Performed data cleaning and validation for large datasets.',
          technologies: ['Python', 'R', 'Excel', 'Power BI', 'SQL'],
        },
        {
          position: 'Junior Data Analyst',
          company: 'StartUp Innovations',
          period: '2015 - 2017',
          description:
            'Supported senior analysts in data collection and analysis. Created basic visualizations and reports.',
          technologies: ['Excel', 'SQL', 'Tableau', 'Statistics'],
        },
      ],
      skills: [
        {
          category: 'Programming Languages',
          items: ['Python', 'SQL', 'R', 'JavaScript'],
        },
        {
          category: 'Data Analysis',
          items: ['Pandas', 'NumPy', 'Scikit-learn', 'Statistical Analysis'],
        },
        {
          category: 'Data Visualization',
          items: ['Tableau', 'Power BI', 'Matplotlib', 'Seaborn'],
        },
        {
          category: 'Tools & Technologies',
          items: ['AWS', 'Docker', 'Git', 'Jupyter', 'Airflow'],
        },
        {
          category: 'Database',
          items: ['MySQL', 'PostgreSQL', 'MongoDB', 'Redis'],
        },
        {
          category: 'Machine Learning',
          items: ['Regression', 'Classification', 'Clustering', 'NLP'],
        },
      ],
      education: [
        {
          degree: 'MS in Data Science',
          institution: 'Stanford University',
          year: '2015',
        },
        {
          degree: 'BS in Computer Science',
          institution: 'University of California, Berkeley',
          year: '2013',
        },
      ],
      certifications: [
        'AWS Certified Data Analytics',
        'Google Data Analytics Professional',
        'Tableau Desktop Specialist',
        'Python for Data Science',
      ],
    },
    notes:
      'Strong technical background with excellent communication skills. Demonstrated deep understanding of machine learning concepts. Recommended for next technical round with engineering team.',
  },
  {
    id: '2',
    name: 'Sophia Miller',
    date: '2025-10-15',
    time: '11:00 AM',
    status: 'Done',
    candidateInfo: {
      fullName: 'Sophia Miller',
      email: 'sophia.m@example.com',
      phone: '+1 (555) 987-6543',
      location: 'Remote',
      summary:
        'Data Scientist with 5 years of experience in building machine learning models and data pipelines. Passionate about solving complex business problems through data-driven insights.',
      experience: [
        {
          position: 'Data Scientist',
          company: 'AI Solutions Inc.',
          period: '2021 - Present',
          description:
            'Developed and deployed machine learning models for customer segmentation and recommendation systems.',
          technologies: [
            'Python',
            'TensorFlow',
            'PyTorch',
            'MLflow',
            'Kubernetes',
          ],
        },
        {
          position: 'Machine Learning Engineer',
          company: 'DataTech StartUp',
          period: '2019 - 2021',
          description:
            'Built end-to-end ML pipelines and implemented NLP solutions for text classification.',
          technologies: ['Python', 'Scikit-learn', 'NLTK', 'Docker', 'Azure'],
        },
      ],
      skills: [
        {
          category: 'Machine Learning',
          items: [
            'Deep Learning',
            'NLP',
            'Computer Vision',
            'Reinforcement Learning',
          ],
        },
        {
          category: 'Programming',
          items: ['Python', 'Java', 'Scala', 'Bash'],
        },
        {
          category: 'MLOps',
          items: ['Docker', 'Kubernetes', 'MLflow', 'Kubeflow'],
        },
        {
          category: 'Cloud Platforms',
          items: ['AWS', 'Azure', 'GCP', 'Databricks'],
        },
      ],
      education: [
        {
          degree: 'MS in Artificial Intelligence',
          institution: 'MIT',
          year: '2019',
        },
        {
          degree: 'BS in Mathematics',
          institution: 'Harvard University',
          year: '2017',
        },
      ],
      certifications: [
        'TensorFlow Developer Certificate',
        'AWS Machine Learning Specialty',
        'Azure AI Engineer',
      ],
    },
    notes:
      'Excellent problem-solving skills with strong mathematical foundation. Performed well in technical assessment. Ready for final round with hiring manager.',
  },
  {
    id: '3',
    name: 'Aarav Patel',
    date: '2025-10-20',
    time: '10:30 AM',
    status: 'Pending',
    candidateInfo: {
      fullName: 'Aarav Patel',
      email: 'aarav.p@example.com',
      phone: '+1 (555) 456-7890',
      location: 'New York, NY',
      summary:
        'Business Intelligence Analyst with 6 years of experience in data warehousing and dashboard development. Strong background in SQL and data modeling.',
      experience: [
        {
          position: 'BI Analyst',
          company: 'FinanceCorp',
          period: '2020 - Present',
          description:
            'Designed and implemented data warehouses and created interactive dashboards for business stakeholders.',
          technologies: [
            'SQL',
            'Power BI',
            'Snowflake',
            'ETL',
            'Data Modeling',
          ],
        },
        {
          position: 'Data Analyst',
          company: 'Retail Insights',
          period: '2018 - 2020',
          description:
            'Developed reporting systems and performed data analysis for retail optimization.',
          technologies: ['SQL', 'Excel', 'Tableau', 'Python', 'Statistics'],
        },
      ],
      skills: [
        {
          category: 'BI Tools',
          items: ['Power BI', 'Tableau', 'Looker', 'Qlik'],
        },
        {
          category: 'Database',
          items: ['SQL', 'Snowflake', 'Redshift', 'BigQuery'],
        },
        {
          category: 'Data Warehousing',
          items: ['ETL', 'Data Modeling', 'Star Schema', 'Data Governance'],
        },
        {
          category: 'Analytics',
          items: [
            'Business Intelligence',
            'KPI Development',
            'Dashboard Design',
          ],
        },
      ],
      education: [
        {
          degree: 'MBA in Business Analytics',
          institution: 'Wharton School',
          year: '2018',
        },
        {
          degree: 'BS in Information Systems',
          institution: 'NYU',
          year: '2016',
        },
      ],
      certifications: [
        'Tableau Desktop Certified',
        'Microsoft Power BI Certification',
        'Snowflake SnowPro Core',
      ],
    },
    notes:
      'Strong business acumen with excellent data visualization skills. Good understanding of financial metrics and KPIs. Scheduled for technical interview.',
  },
];

export default {
  name: 'JobDetailView',
  components: {
    TabGroup,
    TabList,
    Tab,
    TabPanels,
    TabPanel,
    IconClipboard,
    IconX,
    IconFileText,
    IconUsers,
    IconBrain,
    IconVideo,
  },
  data() {
    return {
      candidates: mockCandidates,
      aiSummaries,
      interviews,
      aiFilter: { score: 85, date: '', time: '' },
      showCandidateModal: false,
      selectedCandidate: null,
      showAISummaryModal: false,
      selectedSummary: null,
      showInterviewModal: false,
      selectedInterview: null,
    };
  },
  computed: {
    authStore() {
      return useAuthStore();
    },
    applicationStore() {
      return useApplicationStore();
    },
    job() {
      const jobId = parseInt(this.$route.params.id, 10);
      return jobsData.find((j) => j.id === jobId) || {};
    },
    application() {
      return this.applicationStore.applications.find(
        (app) => app.job.id === this.job.id
      );
    },
    applicationStatus() {
      return this.application?.status || null;
    },
    jobDescription() {
      const j = this.job;
      const skills = (j.requiredSkills || []).join(' • ') || '—';
      return `Job Title: ${j.title}
Level: ${j.level}
Department: ${j.department}
Location: ${j.location}
Employment Type: ${j.employmentType}

Required Skills: ${skills}

Job Description:
We are looking for a ${j.level} ${j.title} to join our ${j.department} team.
This is a ${j.employmentType} ${
        j.location === 'Remote' ? 'remote' : j.location
      } role.

Responsibilities
• Collaborate with cross-functional teams
• Deliver high-quality work on time
• Continuously improve processes

Qualifications
• Proven experience in ${j.title}
• Proficiency in ${skills}
• Strong communication skills

We offer competitive compensation, flexible work hours, and a supportive environment.`;
    },
  },
  methods: {
    goBack() {
      const from = this.$route.path.includes('/explore') ? '/explore' : '/jobs';
      this.$router.push(from);
    },
    startInterview() {
      if (this.application) {
        this.applicationStore.startInterview(this.application.id);
        this.$router.push(`/interview/${this.job.id}`);
      }
    },
    scheduleAIInterview() {
      alert(
        `AI Interview scheduled for ${this.aiFilter.date} at ${this.aiFilter.time} (Match ≥ ${this.aiFilter.score}%)`
      );
    },
    formatDate,

    // MODAL: Candidate Details
    openCandidateModal(candidate) {
      this.selectedCandidate = candidate;
      this.showCandidateModal = true;
    },

    closeCandidateModal() {
      this.showCandidateModal = false;
      this.selectedCandidate = null;
    },

    // MODAL: AI Summary Details
    openAISummaryModal(summary) {
      this.selectedSummary = summary;
      this.showAISummaryModal = true;
    },

    closeAISummaryModal() {
      this.showAISummaryModal = false;
      this.selectedSummary = null;
    },

    // MODAL: Interview Details
    openInterviewModal(interview) {
      this.selectedInterview = interview;
      this.showInterviewModal = true;
    },

    closeInterviewModal() {
      this.showInterviewModal = false;
      this.selectedInterview = null;
    },

    async copyDescription() {
      try {
        await navigator.clipboard.writeText(this.jobDescription);
        alert('Job description copied!');
      } catch (error) {
        console.error('Failed to copy text: ', error);
        const textArea = document.createElement('textarea');
        textArea.value = this.jobDescription;
        textArea.style.position = 'fixed';
        textArea.style.left = '-999999px';
        textArea.style.top = '-999999px';
        document.body.appendChild(textArea);
        textArea.focus();
        textArea.select();
        document.execCommand('copy');
        document.body.removeChild(textArea);
        alert('Job description copied!');
      }
    },

    handleKeydown(event) {
      if (event.key === 'Escape') {
        if (this.showCandidateModal) this.closeCandidateModal();
        if (this.showAISummaryModal) this.closeAISummaryModal();
        if (this.showInterviewModal) this.closeInterviewModal();
      }
    },
  },
  mounted() {
    document.addEventListener('keydown', this.handleKeydown);
  },
  beforeUnmount() {
    document.removeEventListener('keydown', this.handleKeydown);
  },
};
</script>

<style scoped>
.font-display {
  font-family: var(--font-display, ui-sans-serif, system-ui, sans-serif);
}

.modal-enter-active,
.modal-leave-active {
  transition: opacity 0.3s ease;
}

.modal-enter-from,
.modal-leave-to {
  opacity: 0;
}
</style>
