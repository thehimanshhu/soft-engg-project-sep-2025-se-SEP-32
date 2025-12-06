/**
 * Pinia plugin that adds caching capabilities to all stores
 * - 10s global TTL
 * - Request deduplication
 * - Manual cache invalidation
 */

export function createCachePlugin(ttlMs = 10000) {
  return (context) => {
    const { store } = context;

    // Initialize cache for this store
    store._cache = new Map();
    store._pendingRequests = new Map();
    store._ttlMs = ttlMs;

    /**
     * Fetch data with automatic caching
     * @param {string} key - Cache key
     * @param {Function} fetchFn - Async function to fetch data
     * @param {boolean} forceRefresh - Skip cache
     * @returns {Promise}
     */
    store.cachedFetch = async function (key, fetchFn, forceRefresh = false) {
      // Return pending request if already in flight
      if (this._pendingRequests.has(key)) {
        return this._pendingRequests.get(key);
      }

      // Return cached data if valid (10s TTL)
      if (!forceRefresh && this._cache.has(key)) {
        const cached = this._cache.get(key);
        if (Date.now() - cached.timestamp < this._ttlMs) {
          return cached.data;
        }
      }

      // Fetch fresh data
      const promise = fetchFn()
        .then((data) => {
          this._cache.set(key, {
            data,
            timestamp: Date.now(),
          });
          this._pendingRequests.delete(key);
          return data;
        })
        .catch((error) => {
          this._pendingRequests.delete(key);
          throw error;
        });

      this._pendingRequests.set(key, promise);
      return promise;
    };

    /**
     * Invalidate cache for a key
     */
    store.invalidateCache = function (key) {
      if (key) {
        this._cache.delete(key);
      } else {
        this._cache.clear();
      }
    };

    /**
     * Clear all cache and pending requests
     */
    store.clearCache = function () {
      this._cache.clear();
      this._pendingRequests.clear();
    };
  };
}
