// Performance monitoring utilities
export const performanceMonitor = {
  // Measure Core Web Vitals
  measureCoreWebVitals() {
    if ('web-vitals' in window) return;

    // Largest Contentful Paint (LCP)
    new PerformanceObserver((list) => {
      const entries = list.getEntries();
      const lastEntry = entries[entries.length - 1];
      console.log('LCP:', lastEntry.startTime);
    }).observe({ entryTypes: ['largest-contentful-paint'] });

    // First Input Delay (FID)
    new PerformanceObserver((list) => {
      for (const entry of list.getEntries()) {
        console.log('FID:', entry.processingStart - entry.startTime);
      }
    }).observe({ entryTypes: ['first-input'] });

    // Cumulative Layout Shift (CLS)
    let clsValue = 0;
    new PerformanceObserver((list) => {
      for (const entry of list.getEntries()) {
        if (!entry.hadRecentInput) {
          clsValue += entry.value;
        }
      }
      console.log('CLS:', clsValue);
    }).observe({ entryTypes: ['layout-shift'] });
  },

  // Measure page load time
  measurePageLoad() {
    window.addEventListener('load', () => {
      const loadTime = performance.now();
      console.log('Page load time:', loadTime, 'ms');

      // Log navigation timing
      const navigation = performance.getEntriesByType('navigation')[0];
      if (navigation) {
        console.log('Navigation timing:', {
          domContentLoaded: navigation.domContentLoadedEventEnd - navigation.domContentLoadedEventStart,
          loadComplete: navigation.loadEventEnd - navigation.loadEventStart,
          totalTime: navigation.loadEventEnd - navigation.fetchStart
        });
      }
    });
  },

  // Monitor long tasks (tasks > 50ms)
  monitorLongTasks() {
    new PerformanceObserver((list) => {
      for (const entry of list.getEntries()) {
        if (entry.duration > 50) {
          console.warn('Long task detected:', entry.duration, 'ms');
        }
      }
    }).observe({ entryTypes: ['longtask'] });
  },

  // Initialize all monitoring
  init() {
    if (typeof window !== 'undefined' && 'performance' in window) {
      this.measureCoreWebVitals();
      this.measurePageLoad();
      this.monitorLongTasks();
    }
  }
};
