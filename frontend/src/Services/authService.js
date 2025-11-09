import api from "./api";

export default {
  async login(credentials) {
    try {
      const res = await api.post("/api/login", credentials, { authRequired: false });
      return {
        success: true,
        data: res.data,
      };
    } catch (err) {
      const errorMsg =
        err.response?.data?.error || err.message || "Login failed. Try again.";
      return {
        success: false,
        error: errorMsg,
      };
    }
  },
  googleLogin(role = "Applicant") {
    alert(api.defaults.baseURL);
    window.location.href = `${api.defaults.baseURL}/login/google/${role}`;
  },
};
