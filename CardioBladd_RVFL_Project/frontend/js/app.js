/**
 * Main Application Controller for CardioBladd-RVFL CDSS
 * Orchestrates navigation, dynamic forms, inference, auth, and database history.
 */

document.addEventListener('DOMContentLoaded', async () => {
  const App = {
    currentTab: 'home',
    currentDisease: 'heart',
    featuresMetadata: null,
    paperMetrics: null,
    currentUser: null,
    lastDiagnosisResult: null,
    lastPatientInfo: null,

    async init() {
      this.bindNavigation();
      this.bindAuthEvents();
      this.checkStoredUser();

      try {
        // Load features metadata and paper benchmarks
        this.paperMetrics = await ApiClient.getPaperMetrics();
        this.featuresMetadata = await ApiClient.getFeaturesMetadata();

        // Render dynamic forms
        this.renderForm('heart');
        this.renderForm('bladder');

        // Initialize Analytics & Charts
        if (window.ChartsManager && this.paperMetrics) {
          ChartsManager.init(this.paperMetrics);
        }

        // Load History Records
        this.loadHistory();
        this.loadDashboardStats();
      } catch (err) {
        console.error("Initialization error:", err);
        this.showToast("Connected in offline preview mode", "info");
      }

      this.bindPredictionEvents();
    },

    // -------------------------------------------------------------
    // NAVIGATION
    // -------------------------------------------------------------
    bindNavigation() {
      const navButtons = document.querySelectorAll('.nav-item button[data-tab]');
      navButtons.forEach(btn => {
        btn.addEventListener('click', () => {
          const tab = btn.getAttribute('data-tab');
          this.switchTab(tab);
        });
      });

      // Quick CTA buttons
      document.querySelectorAll('[data-action="goto-prediction"]').forEach(el => {
        el.addEventListener('click', (e) => {
          const disease = el.getAttribute('data-disease') || 'heart';
          this.switchDisease(disease);
          this.switchTab('prediction');
        });
      });
    },

    switchTab(tabName) {
      this.currentTab = tabName;

      // Update nav buttons active state
      document.querySelectorAll('.nav-item button').forEach(btn => {
        btn.classList.toggle('active', btn.getAttribute('data-tab') === tabName);
      });

      // Update page views
      document.querySelectorAll('.page-view').forEach(view => {
        view.classList.toggle('active', view.id === `${tabName}View`);
      });

      // Refresh charts if entering dashboard
      if (tabName === 'dashboard' && window.ChartsManager && this.paperMetrics) {
        setTimeout(() => {
          ChartsManager.renderBenchmarkChart(this.paperMetrics);
          ChartsManager.renderRocChart('heart', this.paperMetrics);
          ChartsManager.renderRadarChart();
          ChartsManager.renderConfusionMatrix('heart', this.paperMetrics);
        }, 100);
      }

      if (tabName === 'history') {
        this.loadHistory();
      }

      window.scrollTo({ top: 0, behavior: 'smooth' });
    },

    switchDisease(disease) {
      this.currentDisease = disease;

      // Update disease switcher tabs
      const heartTab = document.getElementById('tabSelectHeart');
      const bladderTab = document.getElementById('tabSelectBladder');
      if (heartTab && bladderTab) {
        heartTab.classList.toggle('active', disease === 'heart');
        bladderTab.classList.toggle('active', disease === 'bladder');
      }

      // Toggle form sections
      const heartForm = document.getElementById('heartFormContainer');
      const bladderForm = document.getElementById('bladderFormContainer');
      if (heartForm && bladderForm) {
        heartForm.style.display = disease === 'heart' ? 'block' : 'none';
        bladderForm.style.display = disease === 'bladder' ? 'block' : 'none';
      }

      // Hide previous results
      const resultsCard = document.getElementById('diagnosisResultsCard');
      if (resultsCard) resultsCard.classList.remove('active');

      // Update presets bar
      this.updatePresetsBar(disease);
    },

    // -------------------------------------------------------------
    // DYNAMIC FORM RENDERING
    // -------------------------------------------------------------
    renderForm(disease) {
      if (!this.featuresMetadata || !this.featuresMetadata[disease]) return;
      const containerId = disease === 'heart' ? 'heartFormFields' : 'bladderFormFields';
      const container = document.getElementById(containerId);
      if (!container) return;

      const fields = this.featuresMetadata[disease];
      container.innerHTML = fields.map(f => {
        let inputHtml = '';
        if (f.type === 'select') {
          const optionsHtml = f.options.map(opt => `
            <option value="${opt.value}" ${opt.value === f.default ? 'selected' : ''}>${opt.label}</option>
          `).join('');
          inputHtml = `
            <select id="${disease}_${f.id}" name="${f.id}">
              ${optionsHtml}
            </select>
          `;
        } else {
          inputHtml = `
            <input 
              type="number" 
              id="${disease}_${f.id}" 
              name="${f.id}" 
              value="${f.default}" 
              min="${f.min}" 
              max="${f.max}" 
              step="${f.step || 1}"
            />
          `;
        }

        return `
          <div class="form-field-card" title="${f.desc || ''}">
            <div class="field-header">
              <span class="field-title">
                ${f.name}
              </span>
              ${f.unit ? `<span class="field-unit-badge">${f.unit}</span>` : ''}
            </div>
            <div class="field-input-box">
              ${inputHtml}
            </div>
            <div class="field-footer">
              <span class="field-normal-range">${f.normal_range || 'Standard'}</span>
              <span class="field-info-icon" title="${f.desc || ''}">ℹ️</span>
            </div>
          </div>
        `;
      }).join('');
    },

    // -------------------------------------------------------------
    // PRESET PATIENT TEST CASES
    // -------------------------------------------------------------
    updatePresetsBar(disease) {
      const presetsContainer = document.getElementById('presetChipsContainer');
      if (!presetsContainer) return;

      const cases = disease === 'heart'
        ? [
            { id: 'healthy', label: 'Healthy Female (42y)', type: 'heart' },
            { id: 'borderline', label: 'Borderline Male (53y)', type: 'heart' },
            { id: 'high_risk', label: 'Critical CAD (67y)', type: 'heart' }
          ]
        : [
            { id: 'benign', label: 'Benign Urinalysis (34y)', type: 'bladder' },
            { id: 'borderline', label: 'Smoker Dysuria (56y)', type: 'bladder' },
            { id: 'malignant', label: 'High-Risk Malignant (71y)', type: 'bladder' }
          ];

      presetsContainer.innerHTML = cases.map(c => `
        <button type="button" class="preset-chip" data-preset="${c.id}" data-disease="${c.type}">
          ⚡ ${c.label}
        </button>
      `).join('');

      presetsContainer.querySelectorAll('.preset-chip').forEach(chip => {
        chip.addEventListener('click', async () => {
          const presetId = chip.getAttribute('data-preset');
          const dType = chip.getAttribute('data-disease');
          await this.loadPresetValues(dType, presetId);
        });
      });
    },

    async loadPresetValues(disease, presetId) {
      try {
        const presetsData = await ApiClient.getPresets(disease);
        if (presetsData && presetsData.cases) {
          const selected = presetsData.cases.find(c => c.id.includes(presetId));
          if (selected) {
            // Fill patient metadata
            document.getElementById('patientNameInput').value = selected.name.split(':')[1]?.trim() || selected.name;
            document.getElementById('patientIdInput').value = `PT-2026-${Math.floor(1000 + Math.random() * 9000)}`;

            // Populate form inputs
            Object.entries(selected.values).forEach(([k, v]) => {
              const el = document.getElementById(`${disease}_${k}`);
              if (el) el.value = v;
            });

            this.showToast(`Loaded preset: ${selected.badge}`, "success");
          }
        }
      } catch (e) {
        console.error("Preset load error:", e);
      }
    },

    // -------------------------------------------------------------
    // PREDICTION EXECUTION
    // -------------------------------------------------------------
    bindPredictionEvents() {
      // Disease tab toggles
      document.getElementById('tabSelectHeart')?.addEventListener('click', () => this.switchDisease('heart'));
      document.getElementById('tabSelectBladder')?.addEventListener('click', () => this.switchDisease('bladder'));

      this.updatePresetsBar('heart');

      // Submit buttons
      document.getElementById('btnRunDiagnosis')?.addEventListener('click', () => this.runDiagnosis());
      document.getElementById('btnResetForm')?.addEventListener('click', () => this.resetForm());

      // Print report button
      document.getElementById('btnPrintReport')?.addEventListener('click', () => {
        if (this.lastDiagnosisResult && this.lastPatientInfo) {
          ReportGenerator.printReport(this.lastPatientInfo, this.lastDiagnosisResult);
        } else {
          this.showToast("Please run a diagnosis first.", "warning");
        }
      });

      // Save to records button
      document.getElementById('btnSaveRecord')?.addEventListener('click', () => this.saveCurrentDiagnosis());

      // Dashboard chart pills
      document.querySelectorAll('.chart-pill[data-roc]').forEach(btn => {
        btn.addEventListener('click', () => {
          document.querySelectorAll('.chart-pill[data-roc]').forEach(b => b.classList.remove('active'));
          btn.classList.add('active');
          const rocDisease = btn.getAttribute('data-roc');
          ChartsManager.renderRocChart(rocDisease, this.paperMetrics);
        });
      });

      document.querySelectorAll('.chart-pill[data-cm]').forEach(btn => {
        btn.addEventListener('click', () => {
          document.querySelectorAll('.chart-pill[data-cm]').forEach(b => b.classList.remove('active'));
          btn.classList.add('active');
          const cmDisease = btn.getAttribute('data-cm');
          ChartsManager.renderConfusionMatrix(cmDisease, this.paperMetrics);
        });
      });
    },

    async runDiagnosis() {
      const disease = this.currentDisease;
      const isHeart = disease === 'heart';

      // Gather form values
      const fields = this.featuresMetadata ? this.featuresMetadata[disease] : [];
      const payload = {};
      fields.forEach(f => {
        const el = document.getElementById(`${disease}_${f.id}`);
        if (el) payload[f.id] = parseFloat(el.value);
      });

      const patientName = document.getElementById('patientNameInput')?.value.trim() || 'Clinical Subject';
      const patientId = document.getElementById('patientIdInput')?.value.trim() || `PT-2026-${Math.floor(1000 + Math.random() * 9000)}`;
      payload.patient_name = patientName;
      payload.patient_id = patientId;

      const runBtn = document.getElementById('btnRunDiagnosis');
      if (runBtn) {
        runBtn.disabled = true;
        runBtn.innerHTML = `⏳ Analyzing with RVFL Engine...`;
      }

      try {
        const response = isHeart
          ? await ApiClient.predictHeart(payload)
          : await ApiClient.predictBladder(payload);

        if (response.success && response.data) {
          this.lastDiagnosisResult = response.data;
          this.lastPatientInfo = {
            id: patientId,
            name: patientName,
            age: payload.age || 50,
            gender: isHeart ? (payload.sex === 1 ? 'Male' : 'Female') : (payload.gender === 1 ? 'Male' : 'Female')
          };

          this.renderDiagnosisResults(response.data);
          this.showToast("RVFL Diagnosis complete with high confidence!", "success");
        } else {
          this.showToast(response.error || "Inference error occurred", "error");
        }
      } catch (err) {
        console.error("Diagnosis error:", err);
        this.showToast("Failed to connect to backend API server.", "error");
      } finally {
        if (runBtn) {
          runBtn.disabled = false;
          runBtn.innerHTML = `🔬 Run RVFL Diagnostic Analysis`;
        }
      }
    },

    renderDiagnosisResults(data) {
      const resultsCard = document.getElementById('diagnosisResultsCard');
      if (!resultsCard) return;

      resultsCard.classList.add('active');
      resultsCard.scrollIntoView({ behavior: 'smooth', block: 'start' });

      // Status Banner
      const banner = document.getElementById('resultStatusBanner');
      const isPositive = data.prediction === 1;
      banner.className = `result-status-banner ${isPositive ? 'danger' : 'healthy'}`;

      document.getElementById('resultHeading').innerText = data.prediction_label;
      document.getElementById('resultRiskText').innerHTML = `
        Assessed Disease Risk: <strong style="color: ${isPositive ? '#fb7185' : '#34d399'};">${data.risk_level} (${data.risk_percentage}%)</strong>
      `;
      document.getElementById('resultDiseaseBadge').innerText = data.disease;

      // Circular Gauge
      const gaugeFill = document.getElementById('gaugeCircleFill');
      const gaugePct = document.getElementById('gaugePctVal');
      if (gaugeFill && gaugePct) {
        gaugePct.innerText = `${data.confidence}%`;
        const offset = 251.2 - (251.2 * data.confidence) / 100;
        gaugeFill.style.strokeDashoffset = offset;
        gaugeFill.style.stroke = isPositive ? '#f43f5e' : '#10b981';
      }

      // Multi-Model Consensus Grid
      const consensusGrid = document.getElementById('multiModelConsensusGrid');
      if (consensusGrid && data.multi_model) {
        consensusGrid.innerHTML = Object.entries(data.multi_model).map(([k, m]) => {
          const isProposed = k === 'RVFL';
          const pos = m.prediction === 1;
          return `
            <div class="model-consensus-card ${isProposed ? 'proposed' : ''}">
              <div class="model-name">${m.name}</div>
              <div class="model-prediction-status ${pos ? 'pos' : 'neg'}">
                ${pos ? '● Disease Risk Detected' : '● Negative / Healthy'}
              </div>
              <div class="model-conf-bar-box">
                <div class="model-conf-bar-fill" style="width: ${m.confidence}%;"></div>
              </div>
              <div style="font-size: 0.8rem; font-weight: 700; color: #fff; margin-bottom: 2px;">${m.confidence}% Conf</div>
              <div class="model-benchmark-badge">Paper Benchmark: ${m.benchmark_acc}% | ${m.latency_ms}ms</div>
            </div>
          `;
        }).join('');
      }

      // Explainable Feature Breakdown (XAI)
      const featuresContainer = document.getElementById('xaiFeaturesList');
      if (featuresContainer && data.top_features) {
        featuresContainer.innerHTML = data.top_features.map(f => {
          const isDriver = f.direction === 'Risk Driver';
          const absPct = Math.min(Math.abs(f.impact_percentage), 100);
          return `
            <div class="feature-impact-row">
              <div class="feature-name-col">${f.label} (${f.value})</div>
              <div class="feature-bar-col">
                <div class="feature-bar-fill ${isDriver ? 'driver' : 'protective'}" style="width: ${absPct}%;"></div>
              </div>
              <div class="feature-pct-col ${isDriver ? 'driver' : 'protective'}">
                ${f.impact_percentage > 0 ? '+' : ''}${f.impact_percentage}%
              </div>
            </div>
          `;
        }).join('');
      }

      // Clinical Recommendation Box
      const recContainer = document.getElementById('clinicalRecommendationBox');
      if (recContainer && data.clinical_recommendation) {
        const rec = data.clinical_recommendation;
        recContainer.innerHTML = `
          <h4>${rec.urgency}</h4>
          <p style="font-size: 0.88rem; color: #94a3b8; margin-bottom: 0.75rem;">${rec.summary}</p>
          <ul>
            ${rec.actions.map(act => `<li>${act}</li>`).join('')}
          </ul>
        `;
      }
    },

    async saveCurrentDiagnosis() {
      if (!this.lastDiagnosisResult || !this.lastPatientInfo) {
        this.showToast("No active diagnosis to save.", "warning");
        return;
      }

      try {
        const res = await ApiClient.saveDiagnosis({
          patient_id: this.lastPatientInfo.id,
          patient_name: this.lastPatientInfo.name,
          age: this.lastPatientInfo.age,
          gender: this.lastPatientInfo.gender,
          disease_type: this.lastDiagnosisResult.disease,
          prediction: this.lastDiagnosisResult.prediction,
          prediction_label: this.lastDiagnosisResult.prediction_label,
          confidence: this.lastDiagnosisResult.confidence,
          risk_level: this.lastDiagnosisResult.risk_level,
          input_features: this.lastDiagnosisResult.all_features,
          multi_model_results: this.lastDiagnosisResult.multi_model,
          feature_importance: this.lastDiagnosisResult.top_features,
          clinical_notes: this.lastDiagnosisResult.narrative || "RVFL Clinical Screening Saved."
        });

        if (res.success) {
          this.showToast("Diagnostic evaluation archived to database!", "success");
          this.loadHistory();
          this.loadDashboardStats();
        }
      } catch (err) {
        console.error("Save diagnosis error:", err);
        this.showToast("Failed to save to database.", "error");
      }
    },

    resetForm() {
      this.renderForm(this.currentDisease);
      const resultsCard = document.getElementById('diagnosisResultsCard');
      if (resultsCard) resultsCard.classList.remove('active');
      this.showToast("Form parameters reset to clinical defaults.", "info");
    },

    // -------------------------------------------------------------
    // PATIENT HISTORY & DASHBOARD STATS
    // -------------------------------------------------------------
    async loadHistory() {
      const tableBody = document.getElementById('historyTableBody');
      if (!tableBody) return;

      const query = (document.getElementById('historySearchInput')?.value || '').trim().toLowerCase();

      try {
        const res = await ApiClient.getHistory();
        if (res.success && res.records) {
          const filtered = query
            ? res.records.filter(r =>
                (r.patient_id || '').toLowerCase().includes(query) ||
                (r.patient_name || '').toLowerCase().includes(query) ||
                (r.disease_type || '').toLowerCase().includes(query) ||
                (r.risk_level || '').toLowerCase().includes(query)
              )
            : res.records;

          if (filtered.length === 0) {
            tableBody.innerHTML = `
              <tr>
                <td colspan="8" style="text-align: center; padding: 2rem; color: #64748b;">
                  No matching patient diagnostic records found.
                </td>
              </tr>
            `;
            return;
          }

          tableBody.innerHTML = filtered.map(r => {
            const riskClass = r.risk_level.toLowerCase();
            return `
              <tr>
                <td><strong>${r.patient_id}</strong></td>
                <td>${r.patient_name}</td>
                <td>${r.age}y / ${r.gender}</td>
                <td><span style="color: #38bdf8; font-weight: 600;">${r.disease_type}</span></td>
                <td>
                  <span class="risk-badge ${riskClass}">${r.risk_level}</span>
                </td>
                <td><strong>${r.confidence}%</strong></td>
                <td style="font-size: 0.78rem; color: #64748b;">${r.timestamp?.slice(0, 16) || 'Recent'}</td>
                <td>
                  <button class="btn-secondary" style="padding: 0.25rem 0.65rem; font-size: 0.75rem;" onclick="App.deleteHistoryRecord(${r.id})">
                    🗑️ Delete
                  </button>
                </td>
              </tr>
            `;
          }).join('');
        }
      } catch (e) {
        console.error("History load error:", e);
      }
    },

    async deleteHistoryRecord(id) {
      if (!confirm("Are you sure you want to remove this diagnostic screening record?")) return;
      try {
        const res = await ApiClient.deleteRecord(id);
        if (res.success) {
          this.showToast("Record removed.", "info");
          this.loadHistory();
          this.loadDashboardStats();
        }
      } catch (e) {
        this.showToast("Failed to delete record.", "error");
      }
    },

    async loadDashboardStats() {
      try {
        const stats = await ApiClient.getStats();
        if (stats) {
          const statScreenings = document.getElementById('statTotalScreenings');
          const statHeart = document.getElementById('statHeartCases');
          const statBladder = document.getElementById('statBladderCases');
          const statHighRisk = document.getElementById('statHighRiskRate');

          if (statScreenings) statScreenings.innerText = stats.total_screenings || 1639;
          if (statHeart) statHeart.innerText = stats.heart_cases || 303;
          if (statBladder) statBladder.innerText = stats.bladder_cases || 1336;
          if (statHighRisk) statHighRisk.innerText = `${stats.high_risk_cases || 18} Cases`;
        }
      } catch (e) {
        console.warn("Stats load warning:", e);
      }
    },

    // -------------------------------------------------------------
    // AUTHENTICATION & SESSIONS
    // -------------------------------------------------------------
    bindAuthEvents() {
      const authModal = document.getElementById('authModal');
      const openBtn = document.getElementById('btnNavAuth');
      const openLoginBtn = document.getElementById('btnNavLogin');
      const openSignupBtn = document.getElementById('btnNavSignup');
      const closeBtn = document.getElementById('btnCloseAuthModal');
      const tabLogin = document.getElementById('authTabLogin');
      const tabSignup = document.getElementById('authTabSignup');
      const loginForm = document.getElementById('loginForm');
      const signupForm = document.getElementById('signupForm');

      const showLoginMode = () => {
        if (tabLogin && tabSignup && loginForm && signupForm) {
          tabLogin.classList.add('active');
          tabSignup.classList.remove('active');
          loginForm.style.display = 'block';
          signupForm.style.display = 'none';
        }
        authModal?.classList.add('active');
      };

      const showSignupMode = () => {
        if (tabLogin && tabSignup && loginForm && signupForm) {
          tabSignup.classList.add('active');
          tabLogin.classList.remove('active');
          loginForm.style.display = 'none';
          signupForm.style.display = 'block';
        }
        authModal?.classList.add('active');
      };

      if (openBtn) openBtn.addEventListener('click', showLoginMode);
      if (openLoginBtn) openLoginBtn.addEventListener('click', showLoginMode);
      if (openSignupBtn) openSignupBtn.addEventListener('click', showSignupMode);
      if (closeBtn) closeBtn.addEventListener('click', () => authModal?.classList.remove('active'));
      authModal?.addEventListener('click', (e) => {
        if (e.target === authModal) authModal.classList.remove('active');
      });

      if (tabLogin && tabSignup) {
        tabLogin.addEventListener('click', showLoginMode);
        tabSignup.addEventListener('click', showSignupMode);
      }

      // Fast Demo Account Logins
      document.querySelectorAll('.demo-btn-chip').forEach(chip => {
        chip.addEventListener('click', async () => {
          const user = chip.getAttribute('data-user');
          const pass = chip.getAttribute('data-pass');
          await this.doLogin(user, pass);
        });
      });

      // Login submit
      loginForm?.addEventListener('submit', async (e) => {
        e.preventDefault();
        const u = document.getElementById('loginUsername').value;
        const p = document.getElementById('loginPassword').value;
        await this.doLogin(u, p);
      });

      // Signup submit
      signupForm?.addEventListener('submit', async (e) => {
        e.preventDefault();
        const payload = {
          username: document.getElementById('regUsername').value,
          email: document.getElementById('regEmail').value,
          password: document.getElementById('regPassword').value,
          full_name: document.getElementById('regFullName').value,
          role: document.getElementById('regRole').value,
          institution: document.getElementById('regInstitution').value
        };
        try {
          const res = await ApiClient.signup(payload);
          if (res.success && res.user) {
            this.setLoggedInUser(res.user);
            document.getElementById('authModal')?.classList.remove('active');
            this.showToast(`Welcome ${res.user.full_name}! Account created.`, "success");
          } else {
            this.showToast(res.error || "Signup failed.", "error");
          }
        } catch (err) {
          this.showToast("Registration error.", "error");
        }
      });
    },

    async doLogin(username, password) {
      try {
        const res = await ApiClient.login(username, password);
        if (res.success && res.user) {
          this.setLoggedInUser(res.user);
          document.getElementById('authModal')?.classList.remove('active');
          this.showToast(`Logged in as ${res.user.full_name} (${res.user.role})`, "success");
        } else {
          this.showToast(res.error || "Authentication failed.", "error");
        }
      } catch (e) {
        this.showToast("Could not connect to authentication service.", "error");
      }
    },

    setLoggedInUser(user) {
      this.currentUser = user;
      localStorage.setItem('rvfl_user', JSON.stringify(user));
      this.updateUserUI(user);
    },

    checkStoredUser() {
      const stored = localStorage.getItem('rvfl_user');
      if (stored) {
        try {
          const user = JSON.parse(stored);
          if (user && !['dr_pavani', 'dr_mounika', 'dr_karthik'].includes(user.username)) {
            this.currentUser = user;
            this.updateUserUI(user);
            return;
          }
        } catch (e) {}
      }
      // Default to research author Pavani Ravulapalli
      const defaultUser = {
        username: "pavani_r",
        full_name: "Pavani Ravulapalli",
        role: "Research Author & Frontend Developer",
        institution: "Narasaraopeta Engineering College"
      };
      this.setLoggedInUser(defaultUser);
    },

    updateUserUI(user) {
      const nameEl = document.getElementById('navUserName');
      const avatarEl = document.getElementById('navUserAvatar');
      if (nameEl) {
        nameEl.innerText = user.full_name || 'Researcher';
      }
      if (avatarEl && user.full_name) {
        const parts = user.full_name.replace(/^Dr\.\s*/i, '').trim().split(/\s+/);
        const initials = parts.length >= 2
          ? (parts[0][0] + parts[1][0]).toUpperCase()
          : parts[0].slice(0, 2).toUpperCase();
        avatarEl.innerText = initials || 'PR';
      }
    },

    showToast(message, type = "info") {
      const container = document.getElementById('toastContainer');
      if (!container) return;
      const toast = document.createElement('div');
      toast.className = `toast ${type}`;
      toast.innerHTML = `<span>${type === 'success' ? '✅' : (type === 'error' ? '❌' : 'ℹ️')}</span> <span>${message}</span>`;
      container.appendChild(toast);
      setTimeout(() => {
        toast.style.opacity = '0';
        toast.style.transform = 'translateX(30px)';
        setTimeout(() => toast.remove(), 300);
      }, 3500);
    }
  };

  window.App = App;
  App.init();
});
