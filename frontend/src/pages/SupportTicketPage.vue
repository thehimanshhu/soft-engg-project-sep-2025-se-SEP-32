<template>
    <div class="bg-background-light dark:bg-background-dark min-h-screen">
        <div class="max-w-3xl mx-auto px-4 sm:px-6 lg:px-8 pt-6 pb-12">
            <div class="flex justify-between items-center mb-8">
                <h1 class="heading-1">Support Tickets</h1>

                <button @click="showCreateModal = true"
                    class="px-5 py-2 rounded-full bg-primary text-white shadow-sm hover:opacity-90 transition font-medium">
                    + Create Ticket
                </button>
            </div>
            <div class="border border-gray-200 dark:border-gray-700 rounded-xl overflow-hidden">
                <div
                    class="grid grid-cols-5 bg-gray-100 dark:bg-gray-800 px-4 py-3 text-sm font-semibold text-gray-800 dark:text-gray-200">
                    <span>Ticket ID</span>
                    <span>Subject</span>
                    <span>Description</span>
                    <span class="text-center">Status</span>
                    <span class="text-right">Date</span>
                </div>
                <div v-if="tickets.length === 0" class="text-center py-16 text-gray-500 dark:text-gray-400">
                    <p>No tickets created yet.</p>
                </div>
                <div v-else>
                    <div v-for="ticket in tickets" :key="ticket.id"
                        class="grid grid-cols-5 px-4 py-3 items-center text-sm border-b border-gray-200 dark:border-gray-700 hover:bg-gray-50 dark:hover:bg-gray-800 transition">
                        <span class="font-mono text-xs text-primary">
                            #{{ ticket.ticket_id.slice(0, 8) }}…
                            <button @click.stop="copyId(ticket.id)"
                                class="text-xs text-gray-500 hover:text-primary underline">
                                <IconCopy class="inline-block w-4 h-4" />
                            </button>
                        </span>
                        <span class="font-medium">{{ ticket.subject }}</span>
                        <span class="truncate">{{ ticket.description }}</span>

                        <span :class="[
                            'text-center font-semibold px-2 py-0.5 rounded-full text-xs',
                            ticket.status === 'Open' ? 'bg-green-100 text-green-600'
                                : ticket.status === 'In Progress' ? 'bg-yellow-100 text-yellow-700'
                                    : 'bg-gray-200 text-gray-700'
                        ]">
                            {{ ticket.status }}
                        </span>
                        <span class="text-right text-gray-600 dark:text-gray-400">
                            {{ formatDate(ticket.created_at) }}
                        </span>
                    </div>
                </div>
            </div>
            <div v-if="showCreateModal"
                class="fixed inset-0 flex items-center justify-center bg-black/40 backdrop-blur-sm px-4">
                <div class="bg-white dark:bg-gray-900 rounded-xl p-6 w-full max-w-lg shadow-xl">

                    <h2 class="text-lg font-semibold mb-4">Create New Ticket</h2>

                    <form @submit.prevent="createTicket" class="space-y-4">

                        <div>
                            <label class="text-sm font-medium">Subject</label>
                            <input v-model="form.subject" type="text"
                                class="w-full mt-1 p-2 border rounded-md dark:bg-gray-800 dark:border-gray-700"
                                required />
                        </div>

                        <div>
                            <label class="text-sm font-medium">Description</label>
                            <textarea v-model="form.description" rows="4"
                                class="w-full mt-1 p-2 border rounded-md dark:bg-gray-800 dark:border-gray-700"
                                required></textarea>
                        </div>

                        <div class="flex justify-end gap-2 pt-2">
                            <button type="button" @click="closeModal"
                                class="px-4 py-2 text-sm bg-gray-200 dark:bg-gray-700 rounded-md hover:bg-gray-300 dark:hover:bg-gray-600 transition">
                                Cancel
                            </button>

                            <button type="submit" :disabled="isLoading" class="px-4 py-2 text-sm bg-primary text-white rounded-md font-medium
                                transition disabled:opacity-50 disabled:cursor-not-allowed">

                                <template v-if="!isLoading">Create</template>
                                <template v-else>
                                    <span class="animate-pulse">Creating...</span> 
                                </template>

                            </button>
                        </div>
                    </form>

                </div>
            </div>

        </div>
    </div>
</template>


<script>
import apiClient from "@/services/api";
import { toast } from "vue-sonner";
import { IconCopy } from '@tabler/icons-vue';
export default {
    name: "SupportTicketPage",

    data() {
        return {
            showCreateModal: false,
            isLoading: false,
            tickets: [],

            form: {
                subject: "",
                description: "",
            },
        };
    },
    components: {
        IconCopy,
    },
    mounted() {
        this.loadTickets();
    },

    methods: {
        formatDate(dateString) {
            const date = new Date(dateString);

            return date.toLocaleString("en-US", {
                year: "numeric",
                month: "2-digit",
                day: "2-digit",
                hour: "2-digit",
                minute: "2-digit",
                hour12: true,
            }).replace(",", "");
        },
        async loadTickets() {
            try {
                const res = await apiClient.get("/support/tickets");
                this.tickets = res.data.tickets;
            } catch (error) {
                toast.error("Couldn't load support tickets");
                console.error("Fetch failed:", error.response?.data || error);
            }
        },
        async createTicket() {
            this.isLoading = true
            try {
                const response = await apiClient.post("/support/ticket/create", {
                    subject: this.form.subject,
                    description: this.form.description,
                });
                const ticket = response.data;
                this.tickets.push({
                    ticket_id: ticket.ticket_id,
                    subject: ticket.subject,
                    description: ticket.description,
                    status: ticket.status,
                    created_at: ticket.created_at
                });

                toast.success("Ticket created successfully");

                this.closeModal();

            } catch (error) {
                toast.error("Couldn't create ticket");

                console.error("Ticket creation failed:", error.response?.data || error);

            }
            finally {
                this.isLoading = false
            }
        },

        closeModal() {
            this.showCreateModal = false;
            this.form.subject = "";
            this.form.description = "";
        }
    }
};
</script>