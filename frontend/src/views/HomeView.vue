<template>
  <div
    class="bg-background-light dark:bg-background-dark min-h-screen focus-outline-none"
  >
    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pt-5 pb-8">
      <TabGroup as="div">
        <TabList
          class="flex mb-8 dark:border-border-dark/50 space-x-8 border-b-[1px] w-full"
        >
          <Tab v-slot="{ selected }" as="template">
            <button
              class="relative inline-flex items-center justify-center pb-4 text-md font-medium focus:outline-none"
              :class="
                selected
                  ? 'text-gray-800 dark:text-blue-400 border-b-2 border-blue-600 dark:border-blue-400'
                  : 'text-gray-500 dark:text-gray-400 border-b-2 border-transparent'
              "
            >
              <IconBriefcase class="w-5 h-5 mr-2" :stroke-width="1.5" />
              Applications
              <span
                v-if="applications.length > 0"
                class="ml-1 px-1.5 py-0.5 text-xs bg-gray-200 dark:bg-gray-700 text-gray-800 dark:text-gray-200 rounded-full font-mono"
                >{{ applications.length }}</span
              >
            </button>
          </Tab>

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
                class="ml-1 px-1.5 py-0.5 text-xs bg-gray-200 dark:bg-gray-700 text-gray-800 dark:text-gray-200 rounded-full font-mono"
                >{{ interviews.length }}</span
              >
            </button>
          </Tab>
        </TabList>

        <div v-if="!authStore.hasProfile" class="card mb-8 rounded-2xl">
          <button
            @click="$router.push('/profile-setup')"
            class="w-full text-left focus:outline-none p-4"
          >
            <div class="flex items-center justify-between">
              <p
                class="text-base font-display tracking-tight font-medium text-gray-700 dark:text-gray-300"
              >
                Complete your profile to get personalized job matches.
              </p>
              <IconChevronRight class="w-4 h-4 text-gray-400" />
            </div>
          </button>
        </div>

        <TabPanels>
          <TabPanel>
            <!-- Applications List -->
            <div
              v-if="applications.length === 0"
              class="flex items-center justify-center min-h-[400px]"
            >
              <div class="text-center">
                <IconBriefcase
                  class="w-12 h-12 text-gray-400 mx-auto mb-4"
                  :stroke-width="2"
                />
                <h3
                  class="text-lg font-medium text-gray-900 dark:text-white mb-2"
                >
                  No applications yet
                </h3>
                <p class="text-sm text-gray-500 dark:text-gray-400">
                  Start by applying to some jobs.
                </p>
              </div>
            </div>
            <div
              v-else
              class="bg-white dark:bg-gray-800 rounded-xl border border-gray-100 dark:border-gray-600 overflow-visible"
            >
              <table class="w-full">
                <thead class="bg-gray-50 dark:bg-gray-700">
                  <tr>
                    <th
                      class="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-300 uppercase tracking-wider w-1/4"
                    >
                      Job Title
                    </th>
                    
                    <th
                      class="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-300 uppercase tracking-wider w-1/5"
                    >
                      Status
                    </th>
                    <th
                      class="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-300 uppercase tracking-wider w-1/6"
                    >
                      Applied Date
                    </th>
                    <th
                      class="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-300 uppercase tracking-wider w-1/6"
                    ></th>
                  </tr>
                </thead>
                <tbody class="divide-y divide-gray-200 dark:divide-gray-700">
                  <tr
                    v-for="(application, index) in applications"
                    :key="application.id"
                    @click="$router.push('/explore/' + application.job.id)"
                    class="hover:bg-gray-50 dark:hover:bg-gray-700 cursor-pointer"
                  >
                    <td
                      class="px-6 py-4 text-sm font-medium text-gray-900 dark:text-white w-1/4"
                    >
                      <router-link
                        :to="'/explore/' + application.job.id"
                        class="link"
                        >{{ application.job.title }}</router-link
                      >
                    </td>
                  
                    <td
                      class="px-6 py-4 text-sm text-gray-600 dark:text-gray-400 w-1/5"
                    >
                      {{ application.status }}
                    </td>
                    <td
                      class="px-6 py-4 text-sm text-gray-600 dark:text-gray-400 w-1/6"
                    >
                      {{ application.appliedDate }}
                    </td>
                    <td class="px-6 py-4 text-sm w-1/5" @click.stop>
                      <Menu as="div" class="relative">
                          <MenuButton
                            class="inline-flex items-center justify-center w-8 h-8 rounded-full hover:bg-gray-100 dark:hover:bg-gray-700 text-neutral-600 dark:text-gray-400 focus:outline-none"
                          >
                            <svg
                              xmlns="http://www.w3.org/2000/svg"
                              class="h-4 w-4"
                              viewBox="0 0 24 24"
                              fill="currentColor"
                            >
                              <circle cx="12" cy="5" r="1.5" />
                              <circle cx="12" cy="12" r="1.5" />
                              <circle cx="12" cy="19" r="1.5" />
                            </svg>
                          </MenuButton>
                          <transition
                            enter-active-class="transition ease-out duration-100"
                            enter-from-class="opacity-0 scale-95"
                            enter-to-class="opacity-100 scale-100"
                            leave-active-class="transition ease-in duration-75"
                            leave-from-class="opacity-100 scale-100"
                            leave-to-class="opacity-0 scale-95"
                          >
                            <MenuItems
                              :class="[
                                'absolute z-[9999] bg-white dark:bg-gray-800 border border-gray-200 dark:border-gray-700 rounded-2xl p-2 w-32',
                                index >= applications.length - 2
                                  ? 'bottom-full right-0 mb-2'
                                  : 'top-full right-0 -mt-2',
                              ]"
                            >
                              <MenuItem>
                                <button
                                  @click="withdrawApplication(application.id)"
                                  class="flex w-full items-center gap-2 text-left px-3 py-2 text-sm text-red-600 dark:text-red-400 hover:bg-red-50 dark:hover:bg-red-700 rounded-lg"
                                >
                                  <IconTrash class="w-4 h-4" /> Withdraw
                                </button>
                              </MenuItem>
                            </MenuItems>
                            </transition>
                            </Menu>
                            </td>
                  </tr>
                </tbody>
              </table>
            </div>
          </TabPanel>
          <TabPanel>
            <!-- Interviews List -->
            <div
              v-if="interviews.length === 0"
              class="flex items-center justify-center min-h-[400px]"
            >
              <div class="text-center">
                <IconVideo
                  class="w-12 h-12 text-gray-400 mx-auto mb-4"
                  :stroke-width="2"
                />
                <h3
                  class="text-lg font-medium text-gray-900 dark:text-white mb-2"
                >
                  No interviews yet
                </h3>
                <p class="text-sm text-gray-500 dark:text-gray-400">
                  All your interviews will be visible here.
                </p>
              </div>
            </div>
            <div
              v-else
              class="bg-white dark:bg-gray-800 rounded-xl border border-gray-100 dark:border-gray-600 overflow-visible"
            >
              <table class="w-full">
                <thead class="bg-gray-50 dark:bg-gray-700">
                  <tr>
                    <th
                      class="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-300 uppercase tracking-wider w-2/5"
                    >
                      Job Title
                    </th>
                    <th
                      class="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-300 uppercase tracking-wider w-1/5"
                    >
                      Location
                    </th>
                    <th
                      class="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-300 uppercase tracking-wider w-1/5"
                    >
                      Status
                    </th>
                    <th
                      class="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-300 uppercase tracking-wider w-1/5"
                    >
                      Interview Date
                    </th>
                    <th
                      class="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-300 uppercase tracking-wider w-1/5"
                    ></th>
                  </tr>
                </thead>
                <tbody class="divide-y divide-gray-200 dark:divide-gray-700">
                  <tr
                    v-for="(application, index) in interviews"
                    :key="application.id"
                    @click="$router.push('/explore/' + application.job.id)"
                    class="hover:bg-gray-50 dark:hover:bg-gray-700 cursor-pointer"
                  >
                    <td
                      class="px-6 py-4 text-sm font-medium text-gray-900 dark:text-white"
                    >
                      <router-link
                        :to="'/explore/' + application.job.id"
                        class="link"
                        >{{ application.job.title }}</router-link
                      >
                    </td>
                    <td
                      class="px-6 py-4 text-sm text-gray-600 dark:text-gray-400"
                    >
                      {{ application.job.location }}
                    </td>
                    <td
                      class="px-6 py-4 text-sm text-gray-600 dark:text-gray-400"
                    >
                      Under Review
                    </td>
                    <td
                      class="px-6 py-4 text-sm text-gray-600 dark:text-gray-400"
                    >
                      {{ application.interviewDate }}
                    </td>
                    <td class="px-6 py-4 text-sm" @click.stop>
                      <Menu as="div" class="relative">
                        <MenuButton
                          class="inline-flex items-center justify-center w-8 h-8 rounded-full hover:bg-gray-100 dark:hover:bg-gray-700 text-neutral-600 dark:text-gray-400 focus:outline-none"
                        >
                          <svg
                            xmlns="http://www.w3.org/2000/svg"
                            class="h-4 w-4"
                            viewBox="0 0 24 24"
                            fill="currentColor"
                          >
                            <circle cx="12" cy="5" r="1.5" />
                            <circle cx="12" cy="12" r="1.5" />
                            <circle cx="12" cy="19" r="1.5" />
                          </svg>
                        </MenuButton>
                        <transition
                          enter-active-class="transition ease-out duration-100"
                          enter-from-class="opacity-0 scale-95"
                          enter-to-class="opacity-100 scale-100"
                          leave-active-class="transition ease-in duration-75"
                          leave-from-class="opacity-100 scale-100"
                          leave-to-class="opacity-0 scale-95"
                        >
                          <MenuItems
                            :class="[
                              'absolute z-[100] bg-white dark:bg-gray-800 border border-gray-200 dark:border-gray-700 rounded-2xl p-2 w-40',
                              index >= interviews.length - 2
                                ? 'bottom-full right-0 mb-2'
                                : 'top-full right-0 -mt-2',
                            ]"
                          >
                            <MenuItem>
                              <button
                                @click="
                                  completeInterview(application.id, 'Accepted')
                                "
                                class="flex w-full items-center gap-2 text-left px-3 py-2 text-sm text-green-600 dark:text-green-400 hover:bg-green-50 dark:hover:bg-green-700 rounded-lg"
                              >
                                Accept
                              </button>
                            </MenuItem>
                            <MenuItem>
                              <button
                                @click="
                                  completeInterview(application.id, 'Rejected')
                                "
                                class="flex w-full items-center gap-2 text-left px-3 py-2 text-sm text-red-600 dark:text-red-400 hover:bg-red-50 dark:hover:bg-red-700 rounded-lg"
                              >
                                Reject
                              </button>
                            </MenuItem>
                          </MenuItems>
                        </transition>
                      </Menu>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
          </TabPanel>
        </TabPanels>
      </TabGroup>
    </div>
  </div>
</template>

<script setup>
import { computed, ref, onMounted } from 'vue';
import { useRouter } from 'vue-router';
import { useAuthStore } from '../stores/authStore';
import { useApplicationStore } from '../stores/applicationStore';
import { useConfirmationModalStore } from '../stores/confirmationModalStore';
import apiClient from '../services/api';
import {
  IconTrash,
  IconBriefcase,
  IconVideo,
  IconChevronRight,
} from '@tabler/icons-vue';
import {
  Menu,
  MenuButton,
  MenuItems,
  MenuItem,
  TabGroup,
  TabList,
  Tab,
  TabPanels,
  TabPanel,
} from '@headlessui/vue';
const router = useRouter();
const authStore = useAuthStore();
const applicationStore = useApplicationStore();
const confirmationModalStore = useConfirmationModalStore();

const backendApplications = ref([]);
const isLoading = ref(false);

const fetchApplications = async () => {
  isLoading.value = true;
  try {
    const response = await apiClient.get('/applicant/applications');
    backendApplications.value = response.data.applications.map((app) => ({
      id: app.application_id,
      job: {
        id: app.job_id,
        title: app.job_title,
        location: app.job_location,
      },
      status: app.status,
      appliedDate: new Date(app.applied_on).toLocaleDateString(),
    }));
  } catch (error) {
    console.error('Failed to fetch applications:', error);
  } finally {
    isLoading.value = false;
  }
};

onMounted(() => {
  fetchApplications();
});

const startInterview = (applicationId) => {
  const application = applications.value.find(
    (app) => app.id === applicationId
  );
  applicationStore.startInterview(applicationId);
  router.push(`/interview/${application.job.id}`);
};

const completeInterview = (applicationId, result) => {
  applicationStore.completeInterview(applicationId, result);
};

const applications = computed(() => backendApplications.value);
const interviews = computed(() =>
  applications.value
    .filter((app) => app.status === 'Under Review')
    .map((app) => ({
      ...app,
      interviewDate: 'To be scheduled',
    }))
);

const withdrawApplication = (applicationId) => {
  const application = allApplications.value.find((app) => app.id === applicationId);
  confirmationModalStore.open({
    title: 'Withdraw application?',
    description: `You will withdraw your application for "${application.job.title}". This action cannot be undone.`,
    confirmLabel: 'Withdraw',
    cancelLabel: 'Cancel',
    isDestructive: true,
    onConfirm: () => executeWithdraw(applicationId),
  });
};

const executeWithdraw = (applicationId) => {
  applicationStore.removeApplication(applicationId);
};
</script>

<style scoped>
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.25s ease-in-out;
}
.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}
</style>
