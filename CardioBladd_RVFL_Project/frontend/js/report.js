/**
 * Medical Diagnostic Report Generator
 * Creates a printable clinical diagnostic evaluation sheet.
 */

const ReportGenerator = {
  printReport(patientData, diagnosisResult) {
    const printWindow = window.open('', '_blank', 'width=850,height=900');
    if (!printWindow) {
      alert("Please allow popups to print the diagnostic report.");
      return;
    }

    const dateStr = new Date().toLocaleDateString('en-US', {
      year: 'numeric', month: 'long', day: 'numeric', hour: '2-digit', minute: '2-digit'
    });

    const isPositive = diagnosisResult.prediction === 1;
    const statusColor = isPositive ? '#e11d48' : '#059669';
    const statusText = diagnosisResult.prediction_label;

    const featuresHtml = diagnosisResult.all_features ? diagnosisResult.all_features.map(f => `
      <tr>
        <td style="padding: 6px 10px; border-bottom: 1px solid #e2e8f0; font-weight: 500;">${f.label}</td>
        <td style="padding: 6px 10px; border-bottom: 1px solid #e2e8f0; font-family: monospace;">${f.value}</td>
        <td style="padding: 6px 10px; border-bottom: 1px solid #e2e8f0; font-weight: 600; color: ${f.direction === 'Risk Driver' ? '#e11d48' : '#059669'};">
          ${f.impact_percentage > 0 ? '+' : ''}${f.impact_percentage}% (${f.direction})
        </td>
      </tr>
    `).join('') : '';

    const modelsHtml = diagnosisResult.multi_model ? Object.entries(diagnosisResult.multi_model).map(([key, val]) => `
      <div style="flex: 1; min-width: 110px; background: #f8fafc; border: 1px solid #cbd5e1; border-radius: 6px; padding: 8px; text-align: center;">
        <div style="font-size: 11px; font-weight: 700; color: #475569;">${val.name}</div>
        <div style="font-size: 13px; font-weight: 800; color: ${val.prediction === 1 ? '#e11d48' : '#059669'}; margin: 3px 0;">
          ${val.prediction === 1 ? 'Positive' : 'Negative'}
        </div>
        <div style="font-size: 10px; color: #64748b;">Conf: ${val.confidence}%</div>
      </div>
    `).join('') : '';

    const actionsHtml = diagnosisResult.clinical_recommendation ? diagnosisResult.clinical_recommendation.actions.map(a => `
      <li style="margin-bottom: 4px; font-size: 12px; color: #334155;">${a}</li>
    `).join('') : '';

    const htmlContent = `
      <!DOCTYPE html>
      <html>
      <head>
        <title>Clinical Report - ${patientData.name || 'Patient'} - CardioBladd RVFL</title>
        <style>
          body {
            font-family: 'Helvetica Neue', Arial, sans-serif;
            margin: 0;
            padding: 30px;
            color: #0f172a;
            background: #fff;
          }
          .header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            border-bottom: 2px solid #0284c7;
            padding-bottom: 15px;
            margin-bottom: 20px;
          }
          .hospital-name {
            font-size: 20px;
            font-weight: 800;
            color: #0369a1;
            letter-spacing: -0.5px;
          }
          .hospital-sub {
            font-size: 11px;
            color: #64748b;
          }
          .report-badge {
            background: #f0f9ff;
            border: 1px solid #bae6fd;
            padding: 6px 14px;
            border-radius: 4px;
            font-size: 11px;
            font-weight: 700;
            color: #0284c7;
            text-align: right;
          }
          .section-title {
            font-size: 13px;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.5px;
            color: #475569;
            border-bottom: 1px solid #e2e8f0;
            padding-bottom: 4px;
            margin: 18px 0 10px;
          }
          .patient-grid {
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            gap: 10px;
            background: #f8fafc;
            padding: 12px;
            border-radius: 6px;
            font-size: 12px;
          }
          .patient-label {
            color: #64748b;
            font-size: 10px;
            text-transform: uppercase;
          }
          .patient-val {
            font-weight: 700;
            color: #0f172a;
          }
          .result-box {
            background: #f8fafc;
            border-left: 5px solid ${statusColor};
            border-radius: 4px;
            padding: 15px;
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin: 15px 0;
          }
          .result-main {
            font-size: 18px;
            font-weight: 800;
            color: ${statusColor};
          }
          .footer {
            margin-top: 40px;
            border-top: 1px solid #cbd5e1;
            padding-top: 20px;
            display: flex;
            justify-content: space-between;
            font-size: 11px;
            color: #64748b;
          }
          .signature-box {
            text-align: center;
            border-top: 1px solid #000;
            width: 180px;
            padding-top: 5px;
            font-weight: 600;
          }
          @media print {
            body { padding: 0; }
            .no-print { display: none; }
          }
        </style>
      </head>
      <body>
        <div class="no-print" style="margin-bottom: 15px; text-align: right;">
          <button onclick="window.print()" style="background: #0284c7; color: #fff; border: none; padding: 8px 18px; font-weight: 600; border-radius: 4px; cursor: pointer;">Print / Save PDF</button>
        </div>

        <div class="header">
          <div>
            <div class="hospital-name">CARDIOBLADD CLINICAL DECISION SUPPORT SYSTEM</div>
            <div class="hospital-sub">Random Vector Functional Links (RVFL) Diagnostic Evaluation Facility</div>
            <div class="hospital-sub">Department of Computer Science & Engineering | Narasaraopeta Engineering College</div>
          </div>
          <div class="report-badge">
            CLINICAL REPORT<br>
            <span style="font-weight: normal; color: #64748b;">${dateStr}</span>
          </div>
        </div>

        <div class="patient-grid">
          <div>
            <div class="patient-label">Patient Name</div>
            <div class="patient-val">${patientData.name || 'Anonymous Patient'}</div>
          </div>
          <div>
            <div class="patient-label">Patient ID</div>
            <div class="patient-val">${patientData.id || 'PT-2026-X'}</div>
          </div>
          <div>
            <div class="patient-label">Age / Gender</div>
            <div class="patient-val">${patientData.age || 50} Yrs / ${patientData.gender || 'Not specified'}</div>
          </div>
          <div>
            <div class="patient-label">Disease Target</div>
            <div class="patient-val" style="color: #0284c7;">${diagnosisResult.disease}</div>
          </div>
        </div>

        <div class="section-title">Diagnostic Finding (RVFL Core Model)</div>
        <div class="result-box">
          <div>
            <div class="result-main">${statusText}</div>
            <div style="font-size: 12px; color: #475569; margin-top: 4px;">
              Assessed Risk Level: <strong style="color: ${statusColor};">${diagnosisResult.risk_level}</strong> (${diagnosisResult.risk_percentage}% probability)
            </div>
          </div>
          <div style="text-align: right;">
            <div style="font-size: 24px; font-weight: 900; color: #0284c7;">${diagnosisResult.confidence}%</div>
            <div style="font-size: 10px; color: #64748b; text-transform: uppercase;">Confidence Score</div>
          </div>
        </div>

        <div class="section-title">Multi-Model Cross-Validation Matrix</div>
        <div style="display: flex; gap: 8px; margin-bottom: 15px; flex-wrap: wrap;">
          ${modelsHtml}
        </div>

        <div class="section-title">Explainable AI (XAI) Biomarker Impact Analysis</div>
        <table style="width: 100%; border-collapse: collapse; font-size: 11px; margin-bottom: 15px;">
          <thead>
            <tr style="background: #f1f5f9; text-align: left;">
              <th style="padding: 6px 10px; color: #475569;">Biomarker / Clinical Parameter</th>
              <th style="padding: 6px 10px; color: #475569;">Patient Value</th>
              <th style="padding: 6px 10px; color: #475569;">Directional Impact on Diagnosis</th>
            </tr>
          </thead>
          <tbody>
            ${featuresHtml}
          </tbody>
        </table>

        <div class="section-title">Physician Clinical Action Plan & Next Steps</div>
        <div style="background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 4px; padding: 12px; margin-bottom: 20px;">
          <div style="font-size: 12px; font-weight: 700; color: #0369a1; margin-bottom: 6px;">
            ${diagnosisResult.clinical_recommendation ? diagnosisResult.clinical_recommendation.urgency : 'Standard Protocol'}
          </div>
          <ul style="margin: 0; padding-left: 20px;">
            ${actionsHtml}
          </ul>
        </div>

        <div class="footer">
          <div>
            <div>System: RVFL Clinical Engine v2.4 (Closed-form Randomized Network)</div>
            <div>Scientific Reference: Mounika, Ravulapalli, Kama, et al. (2026)</div>
            <div style="font-size: 9px; color: #94a3b8; margin-top: 4px;">Notice: Computer-assisted decision support prototype for research & educational evaluation.</div>
          </div>
          <div class="signature-box">
            Pavani Ravulapalli<br>
            <span style="font-weight: normal; font-size: 9px;">Research Author & System Developer</span>
          </div>
        </div>
      </body>
      </html>
    `;

    printWindow.document.open();
    printWindow.document.write(htmlContent);
    printWindow.document.close();
  }
};

window.ReportGenerator = ReportGenerator;
