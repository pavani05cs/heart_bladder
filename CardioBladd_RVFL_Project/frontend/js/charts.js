/**
 * Charts and Data Visualizations Module
 * Powered by Chart.js (Loaded via CDN)
 */

const ChartsManager = {
  benchmarkChart: null,
  rocChart: null,
  radarChart: null,

  init(paperMetrics) {
    this.renderBenchmarkChart(paperMetrics);
    this.renderRocChart('heart', paperMetrics);
    this.renderRadarChart();
    this.renderConfusionMatrix('heart', paperMetrics);
  },

  renderBenchmarkChart(paperMetrics) {
    const ctx = document.getElementById('benchmarkChart');
    if (!ctx) return;

    if (this.benchmarkChart) {
      this.benchmarkChart.destroy();
    }

    const models = ['RVFL (Proposed)', 'ELM', 'MLP', 'DNN', 'RNN'];
    const heartAccs = [98.54, 95.21, 93.17, 79.51, 69.76];
    const bladderAccs = [86.54, 81.23, 78.46, 80.00, 70.38];

    this.benchmarkChart = new Chart(ctx, {
      type: 'bar',
      data: {
        labels: models,
        datasets: [
          {
            label: 'Heart Disease Accuracy (%)',
            data: heartAccs,
            backgroundColor: 'rgba(14, 165, 233, 0.85)',
            borderColor: '#0ea5e9',
            borderWidth: 1.5,
            borderRadius: 6
          },
          {
            label: 'Bladder Cancer Accuracy (%)',
            data: bladderAccs,
            backgroundColor: 'rgba(20, 184, 166, 0.85)',
            borderColor: '#14b8a6',
            borderWidth: 1.5,
            borderRadius: 6
          }
        ]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: {
            position: 'top',
            labels: { color: '#94a3b8', font: { family: 'Plus Jakarta Sans', weight: 600 } }
          },
          tooltip: {
            callbacks: {
              label: (ctx) => `${ctx.dataset.label}: ${ctx.raw.toFixed(2)}%`
            }
          }
        },
        scales: {
          y: {
            min: 60,
            max: 100,
            ticks: { color: '#64748b' },
            grid: { color: 'rgba(255, 255, 255, 0.06)' }
          },
          x: {
            ticks: { color: '#94a3b8', font: { weight: 600 } },
            grid: { display: false }
          }
        }
      }
    });
  },

  renderRocChart(disease = 'heart', paperMetrics) {
    const ctx = document.getElementById('rocChart');
    if (!ctx) return;

    if (this.rocChart) {
      this.rocChart.destroy();
    }

    const isHeart = disease === 'heart';
    const rocData = isHeart
      ? [
          { x: 0.0, y: 0.0 }, { x: 0.0, y: 0.09 }, { x: 0.04, y: 0.09 },
          { x: 0.04, y: 0.98 }, { x: 0.10, y: 0.98 }, { x: 0.25, y: 0.98 },
          { x: 0.50, y: 0.98 }, { x: 0.79, y: 0.98 }, { x: 0.79, y: 1.0 },
          { x: 1.0, y: 1.0 }
        ]
      : [
          { x: 0.0, y: 0.0 }, { x: 0.08, y: 0.03 }, { x: 0.15, y: 0.12 },
          { x: 0.27, y: 0.23 }, { x: 0.39, y: 0.26 }, { x: 0.40, y: 0.29 },
          { x: 0.64, y: 0.42 }, { x: 0.67, y: 0.46 }, { x: 0.82, y: 0.49 },
          { x: 0.85, y: 0.55 }, { x: 0.89, y: 0.65 }, { x: 0.93, y: 0.67 },
          { x: 0.97, y: 0.71 }, { x: 1.0, y: 1.0 }
        ];

    const label = isHeart
      ? 'Heart RVFL ROC Curve (AUC = 0.94)'
      : 'Bladder RVFL ROC Curve (Macro-AUC = 0.35)';
    const color = isHeart ? '#f59e0b' : '#10b981';

    this.rocChart = new Chart(ctx, {
      type: 'scatter',
      data: {
        datasets: [
          {
            label: label,
            data: rocData,
            showLine: true,
            borderColor: color,
            borderWidth: 2.5,
            backgroundColor: 'transparent',
            pointRadius: 4,
            pointBackgroundColor: color
          },
          {
            label: 'Chance Diagonal (AUC = 0.50)',
            data: [{ x: 0, y: 0 }, { x: 1, y: 1 }],
            showLine: true,
            borderColor: 'rgba(255, 255, 255, 0.2)',
            borderDash: [5, 5],
            pointRadius: 0
          }
        ]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: {
            position: 'top',
            labels: { color: '#94a3b8', font: { weight: 600 } }
          }
        },
        scales: {
          x: {
            title: { display: true, text: 'False Positive Rate (1 - Specificity)', color: '#64748b' },
            min: 0,
            max: 1,
            ticks: { color: '#64748b' },
            grid: { color: 'rgba(255, 255, 255, 0.06)' }
          },
          y: {
            title: { display: true, text: 'True Positive Rate (Sensitivity)', color: '#64748b' },
            min: 0,
            max: 1.05,
            ticks: { color: '#64748b' },
            grid: { color: 'rgba(255, 255, 255, 0.06)' }
          }
        }
      }
    });
  },

  renderRadarChart() {
    const ctx = document.getElementById('radarChart');
    if (!ctx) return;

    if (this.radarChart) {
      this.radarChart.destroy();
    }

    this.radarChart = new Chart(ctx, {
      type: 'radar',
      data: {
        labels: ['Generalization', 'Inference Speed', 'Small-Data Robustness', 'Explainability', 'Convergence'],
        datasets: [
          {
            label: 'RVFL (Proposed)',
            data: [98, 99, 94, 92, 100],
            backgroundColor: 'rgba(14, 165, 233, 0.25)',
            borderColor: '#0ea5e9',
            pointBackgroundColor: '#0ea5e9'
          },
          {
            label: 'DNN (Deep Neural Net)',
            data: [79, 45, 68, 55, 60],
            backgroundColor: 'rgba(244, 63, 94, 0.15)',
            borderColor: '#f43f5e',
            pointBackgroundColor: '#f43f5e'
          }
        ]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        scales: {
          r: {
            angleLines: { color: 'rgba(255, 255, 255, 0.1)' },
            grid: { color: 'rgba(255, 255, 255, 0.08)' },
            pointLabels: { color: '#94a3b8', font: { size: 10, weight: 600 } },
            ticks: { display: false }
          }
        },
        plugins: {
          legend: { labels: { color: '#94a3b8' } }
        }
      }
    });
  },

  renderConfusionMatrix(disease = 'heart', paperMetrics) {
    const container = document.getElementById('confusionMatrixContainer');
    if (!container) return;

    const cmData = disease === 'heart'
      ? {
          title: "Fig. 4: Heart – RVFL Confusion Matrix",
          tn: 59, fp: 3, fn: 0, tp: 143,
          labels: ["Actual 0 (Healthy)", "Actual 1 (Disease)"],
          colLabels: ["Pred 0", "Pred 1"],
          acc: "98.54%",
          prec: "97.95%",
          rec: "100.00%"
        }
      : {
          title: "Fig. 5: Bladder – RVFL Confusion Matrix",
          tn: 213, fp: 16, fn: 19, tp: 12,
          labels: ["Actual 0 (Benign)", "Actual 1 (Malignant)"],
          colLabels: ["Pred 0", "Pred 1"],
          acc: "86.54%",
          prec: "42.86%",
          rec: "38.71%"
        };

    container.innerHTML = `
      <div class="confusion-matrix-box">
        <h4 style="font-size: 1.1rem; font-weight: 700; margin-bottom: 0.25rem;">${cmData.title}</h4>
        <div style="font-size: 0.8rem; color: #64748b; margin-bottom: 1rem;">Directly matches paper experimental outcomes</div>
        
        <div style="display: flex; align-items: center; gap: 1.5rem;">
          <div class="cm-grid-2x2">
            <div class="cm-cell tn">
              <span class="cm-val">${cmData.tn}</span>
              <span class="cm-lbl">True Negative</span>
            </div>
            <div class="cm-cell fp">
              <span class="cm-val">${cmData.fp}</span>
              <span class="cm-lbl">False Positive</span>
            </div>
            <div class="cm-cell fn">
              <span class="cm-val">${cmData.fn}</span>
              <span class="cm-lbl">False Negative</span>
            </div>
            <div class="cm-cell tp">
              <span class="cm-val">${cmData.tp}</span>
              <span class="cm-lbl">True Positive</span>
            </div>
          </div>
        </div>

        <div style="display: flex; gap: 1.5rem; margin-top: 0.75rem;">
          <div style="text-align: center;"><strong style="color: #38bdf8;">${cmData.acc}</strong> <br><small style="color: #64748b;">Accuracy</small></div>
          <div style="text-align: center;"><strong style="color: #34d399;">${cmData.prec}</strong> <br><small style="color: #64748b;">Precision</small></div>
          <div style="text-align: center;"><strong style="color: #fb7185;">${cmData.rec}</strong> <br><small style="color: #64748b;">Recall</small></div>
        </div>
      </div>
    `;
  }
};

window.ChartsManager = ChartsManager;
