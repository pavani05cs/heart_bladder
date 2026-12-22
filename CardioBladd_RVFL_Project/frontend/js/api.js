/**
 * API Client for CardioBladd-RVFL CDSS
 * Auto-detects local Flask server or falls back to current origin.
 */

const API_BASE = window.location.origin.includes('5000') || window.location.protocol === 'file:'
  ? 'http://127.0.0.1:5000/api'
  : '/api';

const ApiClient = {
  async getHealth() {
    try {
      const res = await fetch(`${API_BASE}/health`);
      return await res.json();
    } catch (e) {
      console.warn("API health check fallback:", e);
      return { status: "offline" };
    }
  },

  async getPaperMetrics() {
    const res = await fetch(`${API_BASE}/paper/metrics`);
    return await res.json();
  },

  async getFeaturesMetadata() {
    const res = await fetch(`${API_BASE}/metadata/features`);
    return await res.json();
  },

  async getPresets(disease) {
    const res = await fetch(`${API_BASE}/presets/${disease}`);
    return await res.json();
  },

  async predictHeart(payload) {
    const res = await fetch(`${API_BASE}/predict/heart`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    });
    return await res.json();
  },

  async predictBladder(payload) {
    const res = await fetch(`${API_BASE}/predict/bladder`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    });
    return await res.json();
  },

  async login(username, password) {
    const res = await fetch(`${API_BASE}/auth/login`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ username, password })
    });
    return await res.json();
  },

  async signup(userData) {
    const res = await fetch(`${API_BASE}/auth/signup`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(userData)
    });
    return await res.json();
  },

  async getDemoUsers() {
    const res = await fetch(`${API_BASE}/auth/demo-users`);
    return await res.json();
  },

  async getHistory() {
    const res = await fetch(`${API_BASE}/history`);
    return await res.json();
  },

  async saveDiagnosis(recordData) {
    const res = await fetch(`${API_BASE}/history/save`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(recordData)
    });
    return await res.json();
  },

  async deleteRecord(id) {
    const res = await fetch(`${API_BASE}/history/${id}`, {
      method: 'DELETE'
    });
    return await res.json();
  },

  async getStats() {
    const res = await fetch(`${API_BASE}/stats`);
    return await res.json();
  },

  async sendChatMessage(message, context = {}) {
    const res = await fetch(`${API_BASE}/chat`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ message, context })
    });
    return await res.json();
  }
};

window.ApiClient = ApiClient;
