const DB_NAME = 'JobPortalDB';
const DB_VERSION = 1;
const STORE_NAME = 'resumes';

export const indexedDbService = {
  async openDB() {
    return new Promise((resolve, reject) => {
      const request = indexedDB.open(DB_NAME, DB_VERSION);

      request.onerror = (event) => {
        console.error('IndexedDB error:', event.target.error);
        reject('Error opening database');
      };

      request.onsuccess = (event) => {
        resolve(event.target.result);
      };

      request.onupgradeneeded = (event) => {
        const db = event.target.result;
        if (!db.objectStoreNames.contains(STORE_NAME)) {
          db.createObjectStore(STORE_NAME, { keyPath: 'id' });
        }
      };
    });
  },

  async saveResume(file) {
    try {
      const db = await this.openDB();
      return new Promise((resolve, reject) => {
        const transaction = db.transaction([STORE_NAME], 'readwrite');
        const store = transaction.objectStore(STORE_NAME);
        
        // We'll store the resume with a fixed ID 'current_resume' for simplicity
        // as we only need one active resume per user session context for now.
        const request = store.put({ id: 'current_resume', file: file, timestamp: new Date() });

        request.onsuccess = () => resolve(true);
        request.onerror = (e) => reject(e.target.error);
      });
    } catch (error) {
      console.error('Error saving resume to IndexedDB:', error);
      throw error;
    }
  },

  async getResume() {
    try {
      const db = await this.openDB();
      return new Promise((resolve, reject) => {
        const transaction = db.transaction([STORE_NAME], 'readonly');
        const store = transaction.objectStore(STORE_NAME);
        const request = store.get('current_resume');

        request.onsuccess = (event) => {
          const result = event.target.result;
          resolve(result ? result.file : null);
        };
        request.onerror = (e) => reject(e.target.error);
      });
    } catch (error) {
      console.error('Error getting resume from IndexedDB:', error);
      throw error;
    }
  }
};
