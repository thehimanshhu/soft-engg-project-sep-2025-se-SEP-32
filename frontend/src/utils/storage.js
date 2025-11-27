// Debounced localStorage utility to reduce write operations
class DebouncedStorage {
  constructor() {
    this.debounceMap = new Map();
    this.DEBOUNCE_DELAY = 300; // 300ms delay
  }

  setItem(key, value, immediate = false) {
    if (immediate) {
      localStorage.setItem(key, JSON.stringify(value));
      return;
    }

    // Clear existing timeout for this key
    if (this.debounceMap.has(key)) {
      clearTimeout(this.debounceMap.get(key));
    }

    // Set new timeout
    const timeout = setTimeout(() => {
      localStorage.setItem(key, JSON.stringify(value));
      this.debounceMap.delete(key);
    }, this.DEBOUNCE_DELAY);

    this.debounceMap.set(key, timeout);
  }

  getItem(key) {
    const item = localStorage.getItem(key);
    return item ? JSON.parse(item) : null;
  }

  removeItem(key) {
    localStorage.removeItem(key);
    if (this.debounceMap.has(key)) {
      clearTimeout(this.debounceMap.get(key));
      this.debounceMap.delete(key);
    }
  }

  clear() {
    localStorage.clear();
    // Clear all pending timeouts
    for (const timeout of this.debounceMap.values()) {
      clearTimeout(timeout);
    }
    this.debounceMap.clear();
  }
}

export const debouncedStorage = new DebouncedStorage();
