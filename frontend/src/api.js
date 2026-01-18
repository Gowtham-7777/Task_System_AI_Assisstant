import axios from "axios";

const API_BASE_URL = "http://localhost:8000/api";

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    "Content-Type": "application/json",
  },
});

// Add auth token to requests
api.interceptors.request.use((config) => {
  const token = localStorage.getItem("auth_token");
  if (token) {
    config.auth = {
      username: localStorage.getItem("username"),
      password: localStorage.getItem("password"),
    };
  }
  return config;
});

export const taskAPI = {
  // Task CRUD
  getTasks: () => api.get("/tasks/"),
  getTaskById: (id) => api.get(`/tasks/${id}/`),
  createTask: (title, description = "") =>
    api.post("/tasks/", { title, description, state: "Not Started" }),
  updateTask: (id, data) => api.patch(`/tasks/${id}/`, data),
  deleteTask: (id) => api.delete(`/tasks/${id}/`),

  // Task State Management
  getTasksByState: (state) =>
    api.get("/tasks/by_state/", { params: { state } }),
  startTask: (id) => api.post(`/tasks/${id}/start/`),
  completeTask: (id) => api.post(`/tasks/${id}/complete/`),
  transitionState: (id, newState) =>
    api.post(`/tasks/${id}/transition_state/`, { new_state: newState }),

  // AI Commands
  executeAICommand: (command) => api.post("/ai/command/", { command }),
};

export const authAPI = {
  login: (username, password) => {
    // Call demo login endpoint to ensure the backend user exists (demo only)
    return api.post("/auth/demo-login/", { username, password }).then(() => {
      localStorage.setItem("username", username);
      localStorage.setItem("password", password);
      localStorage.setItem("auth_token", `${username}:${password}`);
    });
  },
  logout: () => {
    localStorage.removeItem("username");
    localStorage.removeItem("password");
    localStorage.removeItem("auth_token");
  },
  isLoggedIn: () => !!localStorage.getItem("auth_token"),
  getUsername: () => localStorage.getItem("username"),
};

export default api;
