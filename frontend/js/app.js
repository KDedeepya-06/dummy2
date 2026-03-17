const API_BASE = 'http://localhost:5000/api';

// Utility functions
function showToast(message, type = 'success') {
    const toast = document.getElementById('toast');
    if (!toast) return;
    toast.innerText = message;
    toast.className = `toast toast-${type}`;
    toast.style.display = 'block';
    setTimeout(() => { toast.style.display = 'none'; }, 3000);
}

function showSpinner(show = true) {
    const spinner = document.getElementById('spinnerOverlay');
    if (spinner) spinner.style.display = show ? 'flex' : 'none';
}

// Authentication
async function handleLogin(event, domain) {
    event.preventDefault();
    const username = event.target.username.value;
    const password = event.target.password.value;

    showSpinner(true);
    try {
        const response = await fetch(`${API_BASE}/login`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ username, password, domain })
        });

        const data = await response.json();
        showSpinner(false);

        if (data.success) {
            localStorage.setItem('token', data.token);
            localStorage.setItem('domain', domain);
            showToast('Login successful!');
            setTimeout(() => {
            if (domain === "agriculture") {
                window.location.href = "agri.html";
            } else if (domain === "municipal") {
                window.location.href = "municipal.html";
            } else if (domain === "industry") {
                window.location.href = "industry.html";
            }
        }, 1000);
        } else {
            showToast(data.message, 'error');
        }
    } catch (error) {
        showSpinner(false);
        showToast('Server connection failed', 'error');
    }
}

function checkAuth() {
    const token = localStorage.getItem('token');
    const domain = localStorage.getItem('domain');
    const currentPage = window.location.pathname.split('/').pop();
    
    // Simple path-based check
    if (!token && !['index.html', '', 'login-agri.html', 'login-muni.html', 'login-industry.html'].includes(currentPage)) {
        window.location.href = 'index.html';
    }
}

function logout() {
    localStorage.removeItem('token');
    localStorage.removeItem('domain');
    window.location.href = 'index.html';
}

// Agriculture
async function handleAgriPredict(event) {
    event.preventDefault();
    const formData = new FormData(event.target);
    const data = Object.fromEntries(formData.entries());
     data.temperature = parseFloat(data.temperature) || 0;
    data.rainfall = parseFloat(data.rainfall) || 0;
    data.soil_moisture = parseFloat(data.soil_moisture) || 0;
    data.field_area = parseFloat(data.field_area) || 1;


    showSpinner(true);
    try {
        const response = await fetch(`${API_BASE}/agriculture/predict`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data)
        });
        const result = await response.json();
        showSpinner(false);
        
        if (result.error) {
            showToast(result.error, 'error');
            return;
        }
        
        const resultsDiv = document.getElementById('agriApiResult');
        resultsDiv.style.display = 'block';
        resultsDiv.innerHTML = `
            <h3>Irrigation Prediction Results</h3>
            <div class="result-item">
                <strong>Water Requirement:</strong> ${result.water_requirement} liters
            </div>
            <div class="result-item">
                <strong>Irrigation Timing Recommendation:</strong> ${result.irrigation_timing}
            </div>
            <div class="result-item">
                <strong>Next Irrigation Time:</strong> ${result.next_irrigation}
            </div>
            <div class="result-item">
                <strong>Rain Impact Alert:</strong> ${result.rain_impact_alert}
            </div>
            <div class="result-item">
                <strong>Crop Water Stress Level:</strong> ${result.crop_water_stress}
            </div>
            <div class="result-item">
                <strong>Water Usage Report:</strong>
                <br>Total water used this week: ${result.total_water_used} liters
                <br>Water saved using smart irrigation: ${result.water_saved} liters
            </div>
            <div class="result-item">
                <strong>Irrigation Duration:</strong> ${result.irrigation_duration} hours
            </div>

            <div class="result-item">
                <strong>Recommended Irrigation Method:</strong> ${result.recommended_method}
            </div>

            <div class="result-item">
                <strong>Water Saving Tip:</strong> ${result.water_saving_tip}
            </div>
        `;
        showToast('Prediction successful!');
        loadHistory('agriculture');
    } catch (error) {
        showSpinner(false);
        showToast('Prediction failed: ' + error.message, 'error');
    }
}

// Industry
async function handleIndustryWaterUsage(event) {
    event.preventDefault();
    const formData = new FormData(event.target);
    const data = Object.fromEntries(formData.entries());

    showSpinner(true);
    try {
        const response = await fetch(`${API_BASE}/industry/water-usage`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data)
        });
        const result = await response.json();
        showSpinner(false);
        
        const resultsDiv = document.getElementById('results');
        resultsDiv.style.display = 'block';
        
        resultsDiv.innerHTML = `
            <h3>Industrial Water Usage Analysis</h3>
            <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 20px; margin-top: 20px;">
                <div class="result-item">
                    <strong>Predicted Water Demand (MLD):</strong><br>
                    <span style="font-size: 1.4rem; color: var(--success-color);">${result.predicted_demand}</span>
                </div>
                <div class="result-item">
                    <strong>Water Consumption Efficiency (%):</strong><br>
                    <span style="font-size: 1.4rem; color: var(--accent-color);">${result.efficiency_score}</span>
                </div>
                <div class="result-item">
                    <strong>Water per Unit Production (L/unit):</strong><br>
                    <span style="font-size: 1.3rem; color: #00f2fe;">${result.water_per_unit}</span>
                </div>
                <div class="result-item">
                    <strong>Excess Water Usage (%):</strong><br>
                    <span style="font-size: 1.3rem; color: #ff9800;">${result.excess_usage}</span>
                </div>
                <div class="result-item" style="grid-column: 1 / -1; background: rgba(100,200,255,0.1); padding: 15px; border-radius: 8px;">
                    <strong>Water Saving Recommendation:</strong><br>
                    <p style="margin-top: 10px; color: rgba(255,255,255,0.9);">${result.recommendation}</p>
                </div>
                <div class="result-item" style="grid-column: 1 / -1; background: rgba(100,200,255,0.1); padding: 15px; border-radius: 8px;">
                    <strong>Future Water Demand Forecast (Next Day):</strong><br>
                    <span style="font-size: 1.3rem; color: var(--accent-color);">${result.future_demand} MLD</span>
                </div>
            </div>
        `;
        showToast('Analysis completed successfully!');
        loadHistory('industry_water_usage');
    } catch (error) {
        showSpinner(false);
        showToast('Analysis failed: ' + error.message, 'error');
    }
}

async function handleWastewaterMonitoring(event) {
    event.preventDefault();
    const formData = new FormData(event.target);
    const data = Object.fromEntries(formData.entries());

    showSpinner(true);
    try {
        const response = await fetch(`${API_BASE}/industry/wastewater-monitoring`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data)
        });
        const result = await response.json();
        showSpinner(false);
        
        const resultsDiv = document.getElementById('results');
        resultsDiv.style.display = 'block';
        
        // Determine status colors
        let statusColor = '#4caf50';
        if (result.quality_status === 'Unsafe') {
            statusColor = '#f44336';
        }
        
        let pollutionRiskColor = '#4caf50';
        if (result.pollution_risk === 'High') {
            pollutionRiskColor = '#f44336';
        } else if (result.pollution_risk === 'Medium') {
            pollutionRiskColor = '#ff9800';
        }
        
        let complianceColor = '#4caf50';
        if (result.compliance_status === 'Not Fully Compliant') {
            complianceColor = '#ff9800';
        } else if (result.compliance_status === 'Non-Compliant') {
            complianceColor = '#f44336';
        }
        
        resultsDiv.innerHTML = `
            <h3>Wastewater Quality Assessment</h3>
            <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 20px; margin-top: 20px;">
                <div class="result-item">
                    <strong>Water Quality Status:</strong><br>
                    <span style="display: inline-block; padding: 8px 16px; background: ${statusColor}; border-radius: 20px; color: white; font-weight: 600; margin-top: 8px;">${result.quality_status}</span>
                </div>
                <div class="result-item">
                    <strong>Pollution Risk Level:</strong><br>
                    <span style="display: inline-block; padding: 8px 16px; background: ${pollutionRiskColor}; border-radius: 20px; color: white; font-weight: 600; margin-top: 8px;">${result.pollution_risk}</span>
                </div>
                <div class="result-item">
                    <strong>Pollution Severity Level:</strong><br>
                    <span style="font-size: 1.2rem; color: var(--accent-color);">${result.severity_level}</span>
                </div>
                <div class="result-item">
                    <strong>Environmental Compliance Status:</strong><br>
                    <span style="display: inline-block; padding: 8px 16px; background: ${complianceColor}; border-radius: 20px; color: white; font-weight: 600; margin-top: 8px;">${result.compliance_status}</span>
                </div>
                <div class="result-item">
                    <strong>Estimated Treatment Cost:</strong><br>
                    <span style="font-size: 1.3rem; color: #ff9800; margin-top: 8px; display: block;">₹${result.treatment_cost}/day</span>
                </div>
                <div class="result-item">
                    <strong>Discharge Safety Status:</strong><br>
                    <span style="font-size: 1.2rem; color: var(--success-color); margin-top: 8px; display: block;">${result.discharge_safety}</span>
                </div>
                <div class="result-item" style="grid-column: 1 / -1; background: rgba(100,200,255,0.1); padding: 15px; border-radius: 8px;">
                    <strong>Treatment Recommendation:</strong><br>
                    <p style="margin-top: 10px; color: rgba(255,255,255,0.9);">${result.treatment_recommendation}</p>
                </div>
            </div>
        `;
        showToast('Wastewater assessment completed!');
        loadHistory('industry_wastewater');
    } catch (error) {
        showSpinner(false);
        showToast('Assessment failed: ' + error.message, 'error');
    }
}

async function handleWaterRecycling(event) {
    event.preventDefault();
    const formData = new FormData(event.target);
    const data = Object.fromEntries(formData.entries());

    showSpinner(true);
    try {
        const response = await fetch(`${API_BASE}/industry/water-recycling`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data)
        });
        const result = await response.json();
        showSpinner(false);
        
        const resultsDiv = document.getElementById('results');
        resultsDiv.style.display = 'block';
        
        resultsDiv.innerHTML = `
            <h3>Water Recycling Optimization Results</h3>
            <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 20px; margin-top: 20px;">
                <div class="result-item">
                    <strong>Recycling Efficiency (%):</strong><br>
                    <span style="font-size: 1.4rem; color: var(--success-color);">${result.recycling_efficiency}</span>
                </div>
                <div class="result-item">
                    <strong>Reuse Potential (MLD):</strong><br>
                    <span style="font-size: 1.4rem; color: var(--accent-color);">${result.reuse_potential}</span>
                </div>
                <div class="result-item">
                    <strong>Water Savings (%):</strong><br>
                    <span style="font-size: 1.4rem; color: #00f2fe;">${result.water_savings}</span>
                </div>
                <div class="result-item">
                    <strong>Recycling Performance Score:</strong><br>
                    <span style="font-size: 1.3rem; color: #4caf50;">${result.performance_score}/100</span>
                </div>
                <div class="result-item">
                    <strong>Treatment System Utilization Rate (%):</strong><br>
                    <span style="font-size: 1.3rem; color: #ff9800;">${result.utilization_rate}</span>
                </div>
                <div class="result-item">
                    <strong>Sustainability Index:</strong><br>
                    <span style="display: inline-block; padding: 8px 16px; background: #4caf50; border-radius: 20px; color: white; font-weight: 600; margin-top: 8px;">${result.sustainability_index}</span>
                </div>
                <div class="result-item" style="grid-column: 1 / -1; background: rgba(100,200,255,0.1); padding: 15px; border-radius: 8px;">
                    <strong>Improvement Suggestion:</strong><br>
                    <p style="margin-top: 10px; color: rgba(255,255,255,0.9);">${result.improvement_suggestion}</p>
                </div>
            </div>
        `;
        showToast('Recycling optimization analysis completed!');
        loadHistory('industry_recycling');
    } catch (error) {
        showSpinner(false);
        showToast('Optimization failed: ' + error.message, 'error');
    }
}

// Municipal
async function handleMuniSource(event) {
    event.preventDefault();
    const formData = new FormData(event.target);
    const data = Object.fromEntries(formData.entries());

    showSpinner(true);
    try {
        const response = await fetch(`${API_BASE}/municipal/water-source`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data)
        });
        const result = await response.json();
        showSpinner(false);
        
        const resultsDiv = document.getElementById('results');
        resultsDiv.style.display = 'block';
        
        // Determine status color
        let statusColor = '#4caf50';
        let statusClass = 'status-good';
        if (result.water_source_status === 'Low') {
            statusColor = '#f44336';
            statusClass = 'status-low';
        } else if (result.water_source_status === 'Moderate') {
            statusColor = '#ff9800';
            statusClass = 'status-moderate';
        }
        
        resultsDiv.innerHTML = `
            <h3>Water Source Analysis Results</h3>
            <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 20px; margin-top: 20px;">
                <div class="result-item">
                    <strong>Total Water Availability (MLD):</strong><br>
                    <span style="font-size: 1.4rem; color: var(--success-color);">${result.total_water_availability}</span>
                </div>
                <div class="result-item">
                    <strong>Water Source Status:</strong><br>
                    <span style="display: inline-block; padding: 8px 16px; background: ${statusColor}; border-radius: 20px; color: white; font-weight: 600; margin-top: 8px;">${result.water_source_status}</span>
                </div>
                <div class="result-item" style="grid-column: 1 / -1;">
                    <strong>Supply Recommendation (MLD):</strong><br>
                    <span style="font-size: 1.3rem; color: var(--accent-color); margin-top: 8px; display: block;">${result.supply_recommendation} MLD</span>
                    <p style="color: rgba(255,255,255,0.8); margin-top: 10px; font-size: 0.9rem;">${result.supply_notes}</p>
                </div>
            </div>
        `;
        showToast('Water source analysis completed!');
        loadHistory('municipal_source');
    } catch (error) {
        showSpinner(false);
        showToast('Analysis failed: ' + error.message, 'error');
    }
}

async function handleMuniAllocation(event) {
    event.preventDefault();
    const formData = new FormData(event.target);
    const data = Object.fromEntries(formData.entries());

    showSpinner(true);
    try {
        const response = await fetch(`${API_BASE}/municipal/zone-allocation`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data)
        });
        const result = await response.json();
        showSpinner(false);
        
        const resultsDiv = document.getElementById('results');
        resultsDiv.style.display = 'block';
        
        // Determine risk color
        let riskColor = '#4caf50';
        let riskBadge = 'Low';
        if (result.shortage_risk === 'High') {
            riskColor = '#f44336';
        } else if (result.shortage_risk === 'Medium') {
            riskColor = '#ff9800';
        }
        
        resultsDiv.innerHTML = `
            <h3>Zone Allocation Analysis</h3>
            <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 20px; margin-top: 20px;">
                <div class="result-item">
                    <strong>Predicted Water Demand (MLD):</strong><br>
                    <span style="font-size: 1.4rem; color: var(--accent-color);">${result.predicted_demand}</span>
                </div>
                <div class="result-item">
                    <strong>Recommended Allocation (MLD):</strong><br>
                    <span style="font-size: 1.4rem; color: var(--success-color);">${result.recommended_allocation}</span>
                </div>
                <div class="result-item" style="grid-column: 1 / -1;">
                    <strong>Shortage Risk:</strong><br>
                    <span style="display: inline-block; padding: 8px 16px; background: ${riskColor}; border-radius: 20px; color: white; font-weight: 600; margin-top: 8px;">${result.shortage_risk}</span>
                </div>
                <div class="result-item" style="grid-column: 1 / -1; background: rgba(100,200,255,0.1); padding: 15px; border-radius: 8px;">
                    <strong>Zone Status Summary:</strong><br>
                    <p style="margin-top: 10px; color: rgba(255,255,255,0.9);">
                        Zone: <strong>${data.zone_name}</strong> | Population: <strong>${parseInt(data.population).toLocaleString()}</strong> | 
                        Current Supply: <strong>${data.current_supply}</strong> MLD
                    </p>
                </div>
            </div>
        `;
        showToast('Allocation calculation completed!');
        loadHistory('municipal_allocation');
    } catch (error) {
        showSpinner(false);
        showToast('Calculation failed: ' + error.message, 'error');
    }
}

async function handleMuniQuality(event) {
    event.preventDefault();
    const formData = new FormData(event.target);
    const data = Object.fromEntries(formData.entries());

    showSpinner(true);
    try {
        const response = await fetch(`${API_BASE}/municipal/quality-monitoring`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data)
        });
        const result = await response.json();
        showSpinner(false);
        
        const resultsDiv = document.getElementById('results');
        resultsDiv.style.display = 'block';
        
        // Determine quality color
        let qualityColor = '#4caf50';
        if (result.water_quality_status === 'Unsafe') {
            qualityColor = '#f44336';
        }
        
        // Determine health risk color
        let healthRiskColor = '#4caf50';
        if (result.health_risk_level === 'High') {
            healthRiskColor = '#f44336';
        } else if (result.health_risk_level === 'Medium') {
            healthRiskColor = '#ff9800';
        }
        
        resultsDiv.innerHTML = `
            <h3>Water Quality Assessment Results</h3>
            <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 20px; margin-top: 20px;">
                <div class="result-item">
                    <strong>Water Quality Status:</strong><br>
                    <span style="display: inline-block; padding: 8px 16px; background: ${qualityColor}; border-radius: 20px; color: white; font-weight: 600; margin-top: 8px;">${result.water_quality_status}</span>
                </div>
                <div class="result-item">
                    <strong>Health Risk Level:</strong><br>
                    <span style="display: inline-block; padding: 8px 16px; background: ${healthRiskColor}; border-radius: 20px; color: white; font-weight: 600; margin-top: 8px;">${result.health_risk_level}</span>
                </div>
                <div class="result-item" style="grid-column: 1 / -1;">
                    <strong>Treatment Recommendation:</strong><br>
                    <p style="margin-top: 10px; color: rgba(255,255,255,0.9); font-size: 0.95rem;">${result.treatment_recommendation}</p>
                </div>
                <div class="result-item" style="grid-column: 1 / -1; background: rgba(100,200,255,0.1); padding: 15px; border-radius: 8px;">
                    <strong>Quality Parameters Summary:</strong><br>
                    <p style="margin-top: 10px; color: rgba(255,255,255,0.9); font-size: 0.9rem;">
                        pH: <strong>${data.ph_level}</strong> | 
                        Turbidity: <strong>${data.turbidity}</strong> NTU | 
                        Dissolved O₂: <strong>${data.dissolved_oxygen}</strong> mg/L | 
                        Contamination: <strong>${data.contamination_index}</strong> | 
                        Plant Status: <strong>${data.treatment_plant_status}</strong>
                    </p>
                </div>
            </div>
        `;
        showToast('Quality assessment completed!');
        loadHistory('municipal_quality');
    } catch (error) {
        showSpinner(false);
        showToast('Assessment failed: ' + error.message, 'error');
    }
}

// Water Shortage Prediction
async function handleMuniWaterShortagePrediction(event) {
    event.preventDefault();
    const formData = new FormData(event.target);
    const data = Object.fromEntries(formData.entries());

    showSpinner(true);
    try {
        const response = await fetch(`${API_BASE}/municipal/water-shortage-prediction`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data)
        });
        const result = await response.json();
        showSpinner(false);

        // Determine risk level based on shortage percentage
        let riskLevel = 'Low';
        let riskBadgeClass = 'risk-low';
        let riskColor = '#4caf50';

        const shortagePercentage = result.shortage_percentage || 0;
        if (shortagePercentage > 20) {
            riskLevel = 'High';
            riskBadgeClass = 'risk-high';
            riskColor = '#f44336';
        } else if (shortagePercentage > 10) {
            riskLevel = 'Medium';
            riskBadgeClass = 'risk-medium';
            riskColor = '#ff9800';
        }

        const resultsDiv = document.getElementById('shortagePredictionResults');
        const resultsContent = document.getElementById('resultsContent');
        resultsDiv.style.display = 'block';
        
        resultsContent.innerHTML = `
            <div class="shortage-prediction-result">
                <div class="result-row">
                    <div class="result-item">
                        <strong>Predicted Water Demand (MLD):</strong><br>
                        <span style="font-size: 1.3rem; color: var(--success-color);">${result.predicted_demand || 0}</span>
                    </div>
                    <div class="result-item">
                        <strong>Water Shortage Risk:</strong><br>
                        <span class="risk-badge ${riskBadgeClass}">${riskLevel}</span>
                    </div>
                </div>
                
                <div class="result-row">
                    <div class="result-item">
                        <strong>Expected Shortage Duration (Days):</strong><br>
                        <span style="font-size: 1.3rem; color: var(--accent-color);">${result.shortage_duration || 0}</span>
                    </div>
                    <div class="result-item">
                        <strong>Availability-Demand Gap (MLD):</strong><br>
                        <span style="font-size: 1.3rem; color: #ff9800;">${result.gap_value || 0}</span>
                    </div>
                </div>

                <div class="result-item" style="margin-top: 20px; padding: 15px; background: rgba(255,255,255,0.08);">
                    <strong style="color: #00f2fe;">Recommended Action:</strong><br>
                    <p style="margin-top: 10px; line-height: 1.6; color: var(--text-color);">${result.recommendation || 'Monitor water levels and maintain current supply policies.'}</p>
                </div>

                <div class="result-item" style="margin-top: 15px; padding: 12px; background: rgba(100, 200, 255, 0.1); border-left: 4px solid var(--success-color);">
                    <strong>Analysis Summary:</strong><br>
                    <p style="margin-top: 8px; font-size: 0.95rem;">
                        Current supply: ${parseFloat(data.current_supply).toFixed(2)} MLD | 
                        Demand projection: ${(result.predicted_demand || 0).toFixed(2)} MLD | 
                        Gap: ${(result.gap_value || 0).toFixed(2)} MLD
                    </p>
                </div>
            </div>
        `;
        showToast('Water shortage prediction completed!');
        loadHistory('municipal_water_shortage_prediction');
    } catch (error) {
        showSpinner(false);
        showToast('Prediction failed: ' + error.message, 'error');
    }
}

// History loading
async function loadHistory(domain) {
    const historyDiv = document.getElementById('history-table');
    if (!historyDiv) return;

    try {
        const response = await fetch(`${API_BASE}/history/${domain}`);
        const data = await response.json();
        
        let html = '<table><thead><tr>';
        if (data.length > 0) {
            Object.keys(data[0]).forEach(key => {
                if (key !== 'id') html += `<th>${key.replace('_', ' ').toUpperCase()}</th>`;
            });
            html += '</tr></thead><tbody>';
            data.forEach(row => {
                html += '<tr>';
                Object.entries(row).forEach(([key, val]) => {
                    if (key !== 'id') html += `<td>${val}</td>`;
                });
                html += '</tr>';
            });
            html += '</tbody></table>';
        } else {
            html = '<p>No records found.</p>';
        }
        historyDiv.innerHTML = html;
    } catch (error) {
        console.error('History load failed', error);
    }
}

// Initialize based on page
document.addEventListener('DOMContentLoaded', () => {
    checkAuth();
    const path = window.location.pathname;
    if (path.includes('agri.html')) loadHistory('agriculture');
    if (path.includes('industry.html')) loadHistory('industry');
    if (path.includes('industrial-water-usage.html')) loadHistory('industry_water_usage');
    if (path.includes('wastewater-monitoring.html')) loadHistory('industry_wastewater');
    if (path.includes('water-recycling-optimization.html')) loadHistory('industry_recycling');
    if (path.includes('water-source.html')) loadHistory('municipal_source');
    if (path.includes('zone-allocation.html')) loadHistory('municipal_allocation');
    if (path.includes('quality-monitoring.html')) loadHistory('municipal_quality');
    if (path.includes('water-shortage-prediction.html')) loadHistory('municipal_water_shortage_prediction');

async function getRainfall() {

const city = document.getElementById("location").value;

const API_KEY = "6a0668083b7f17ea528723e3b471e739";

const url =
`https://api.openweathermap.org/data/2.5/weather?q=${city}&appid=${API_KEY}&units=metric`;

try {

const response = await fetch(url);
const data = await response.json();

if (data.cod !== 200) {
    showToast(`Error: ${data.message}`, "error");
    return;
}

let rainfall = 0;

if(data.rain){
rainfall = data.rain["1h"] || data.rain["3h"] || 0;
}

const temperature = data.main.temp;

console.log("Rainfall:", rainfall);
console.log("Temperature:", temperature);

document.getElementById("rainfall").value = rainfall;
document.getElementById("temperature").value = temperature;

showToast(`Weather fetched: Rainfall ${rainfall} mm, Temp ${temperature} °C`);

}
catch(error){
showToast("Unable to fetch weather data", "error");
}

}
});