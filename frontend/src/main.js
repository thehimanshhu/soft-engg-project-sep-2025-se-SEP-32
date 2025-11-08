import { createApp } from 'vue';
import App from './App.vue';
import router from './router';
import pinia from './stores';
import './assets/main.css';
import { performanceMonitor } from './utils/performance';

const app = createApp(App);
app.use(pinia);
app.use(router);
app.mount('#app');

// Initialize performance monitoring
performanceMonitor.init();

// Register service worker for caching - changes for Vite
if ('serviceWorker' in navigator && import.meta.env.PROD) {
  window.addEventListener('load', () => {
    navigator.serviceWorker
      .register('/service-worker.js')
      .then((registration) => {
        console.log('SW registered: ', registration);
      })
      .catch((registrationError) => {
        console.log('SW registration failed: ', registrationError);
      });
  });
}
