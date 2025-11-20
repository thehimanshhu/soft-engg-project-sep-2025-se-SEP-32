import apiClient from './api';

const authService = {
  /**
   * Login with email and password
   * @param {string} email
   * @param {string} password
   * @returns {Promise} User data and auth token
   */
  async login(email, password) {
    try {
      const response = await apiClient.post('/api/login', {
        email,
        password,
      });
      
      const { token, user } = response.data;
      
      // Store token and user data
      localStorage.setItem('auth_token', token);
      localStorage.setItem('auth_user', JSON.stringify(user));
      localStorage.setItem('auth_isLoggedIn', 'true');
      
      return {
        token,
        user: {
          id: user.id,
          name: user.name,
          email: user.email,
          roles: user.roles,
        },
      };
    } catch (error) {
      const message = error.response?.data?.error || 'Login failed';
      throw new Error(message);
    }
  },

  /**
   * Register a new user
   * @param {string} name
   * @param {string} email
   * @param {string} password
   * @param {string} role - 'applicant', 'hr', or 'support'
   * @returns {Promise} User data
   */
  async register(name, email, password, role = 'applicant') {
    try {
      const response = await apiClient.post('/api/register', {
        name,
        email,
        password,
        role,
      });
      
      const { user } = response.data;
      
      return {
        user: {
          id: user.id,
          name: user.name,
          email: user.email,
          roles: user.roles,
        },
      };
    } catch (error) {
      const message = error.response?.data?.error || 'Registration failed';
      throw new Error(message);
    }
  },

  /**
   * Logout user
   */
  logout() {
    localStorage.removeItem('auth_token');
    localStorage.removeItem('auth_user');
    localStorage.removeItem('auth_isLoggedIn');
  },

  /**
   * Get stored auth token
   */
  getToken() {
    return localStorage.getItem('auth_token');
  },

  /**
   * Check if user is authenticated
   */
  isAuthenticated() {
    return !!localStorage.getItem('auth_token');
  },
};

export default authService;
