import { defineStore } from 'pinia';

export const useSidebarStore = defineStore('sidebarStore', {
  state: () => ({
    collapsed: JSON.parse(localStorage.getItem('sidebarCollapsed')) || false,
    open: JSON.parse(localStorage.getItem('sidebarOpen')) || false,
  }),
  actions: {
    setCollapsed(collapsed) {
      this.collapsed = collapsed;
      localStorage.setItem('sidebarCollapsed', JSON.stringify(collapsed));
    },
    setOpen(open) {
      this.open = open;
      localStorage.setItem('sidebarOpen', JSON.stringify(open));
    },
  },
});
