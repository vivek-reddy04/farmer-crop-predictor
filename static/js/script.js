// --- NEW: Reset to Home Function (No Refresh) ---
function resetToHome() {
    // 1. Hide everything else
    document.getElementById('resultsArea').classList.add('hidden');
    document.getElementById('step2').classList.add('hidden');
    document.getElementById('step2').classList.remove('active');
    document.getElementById('step3').classList.add('hidden');
    document.getElementById('step3').classList.remove('active');
    document.getElementById('financialModal').classList.add('hidden');
    
    // 2. Show the main Form and Step 1
    document.getElementById('predictionForm').classList.remove('hidden');
    const step1 = document.getElementById('step1');
    step1.classList.remove('hidden');
    step1.classList.add('active');
    
    // 3. Wipe all the typed data from the form
    document.getElementById('predictionForm').reset();
    
    // 4. Reset the background image back to Step 1
    updateBodyBackground(1);
    
    // 5. Scroll smoothly back to the top of the page
    window.scrollTo({ top: 0, behavior: 'smooth' });
}

// --- Dynamic Background Logic ---
function updateBodyBackground(stepName) {
    document.body.classList.remove('bg-step-1', 'bg-step-2', 'bg-step-3', 'bg-results');
    if (typeof stepName === 'number') {
        document.body.classList.add(`bg-step-${stepName}`);
    } else {
        document.body.classList.add(stepName);
    }
}
updateBodyBackground(1);

// --- Navigation Logic with Form Validation ---
function nextStep(currentStep) {
    const currentStepDiv = document.getElementById(`step${currentStep}`);
    const inputs = currentStepDiv.querySelectorAll('input, select');
    let isValid = true;

    for (let i = 0; i < inputs.length; i++) {
        if (!inputs[i].checkValidity()) {
            inputs[i].reportValidity(); 
            isValid = false;
            break; 
        }
    }

    if (isValid) {
        currentStepDiv.classList.add('hidden');
        currentStepDiv.classList.remove('active');
        document.getElementById(`step${currentStep + 1}`).classList.remove('hidden');
        document.getElementById(`step${currentStep + 1}`).classList.add('active');
        updateBodyBackground(currentStep + 1);
    }
}

function prevStep(currentStep) {
    document.getElementById(`step${currentStep}`).classList.add('hidden');
    document.getElementById(`step${currentStep}`).classList.remove('active');
    document.getElementById(`step${currentStep - 1}`).classList.remove('hidden');
    document.getElementById(`step${currentStep - 1}`).classList.add('active');
    updateBodyBackground(currentStep - 1);
}

document.getElementById('predictionForm').addEventListener('keydown', function(e) {
    if (e.key === 'Enter') { e.preventDefault(); }
});

let currentPredictions = [];

// --- Form Submission ---
document.getElementById('finalSubmitBtn').addEventListener('click', function(e) {
    const step3Div = document.getElementById('step3');
    const inputs = step3Div.querySelectorAll('input, select');
    for (let i = 0; i < inputs.length; i++) {
        if (!inputs[i].checkValidity()) {
            inputs[i].reportValidity();
            return;
        }
    }

    const submitBtn = this;
    const originalText = submitBtn.innerText;
    submitBtn.innerText = "Predicting...";
    submitBtn.disabled = true;

    const formData = {
        nitrogen: document.getElementById('nitrogen').value,
        phosphorus: document.getElementById('phosphorus').value,
        potassium: document.getElementById('potassium').value,
        soil_type: document.getElementById('soil_type').value,
        ph_level: document.getElementById('ph_level').value,
        temperature: document.getElementById('temperature').value,
        humidity: document.getElementById('humidity').value,
        rainfall: document.getElementById('rainfall').value,
        topography: document.getElementById('topography').value,
        crop_rotation_history: document.getElementById('crop_rotation_history').value,
        pest_disease_risk: document.getElementById('pest_disease_risk').value,
        crop_duration_days: document.getElementById('crop_duration_days').value,
        distance_to_market: document.getElementById('distance_to_market').value,
        water_necessity: document.getElementById('water_necessity').value,
        cold_storage_available: document.getElementById('cold_storage_available').value
    };

    fetch('/predict', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(formData)
    })
    .then(response => response.json())
    .then(data => {
        submitBtn.innerText = originalText;
        submitBtn.disabled = false;

        if (data.status === 'success') {
            currentPredictions = data.predictions;
            updateBodyBackground('bg-results');
            displayResults(data.predictions);
        } else {
            alert('Server Error: ' + data.error); 
        }
    })
    .catch(error => {
        submitBtn.innerText = originalText;
        submitBtn.disabled = false;
        console.error('Fetch Error:', error);
        alert('A network error occurred. Is your Flask server running?');
    });
});

function displayResults(predictions) {
    document.getElementById('predictionForm').classList.add('hidden');
    document.getElementById('resultsArea').classList.remove('hidden');
    
    const grid = document.getElementById('cropGrid');
    grid.innerHTML = ''; 

    predictions.forEach((crop, index) => {
        const card = document.createElement('div');
        card.className = 'crop-card';
        card.innerHTML = `
            <img src="${crop.image}" alt="${crop.name}" onclick="openModal(${index})">
            <h4>${crop.name}</h4>
            <p style="font-size: 12px; color: #15803d; font-weight: bold; cursor: pointer;" onclick="openModal(${index})">View Advisory ➔</p>
        `;
        grid.appendChild(card);
    });
}

// --- Modal Logic ---
function openModal(index) {
    const data = currentPredictions[index];
    const fin = data.financials;
    
    document.getElementById('modalCropName').innerText = data.name + " Advisory Profile";
    
    document.getElementById('mDuration').innerText = fin.duration;
    document.getElementById('mYield').innerText = fin.expected_yield;
    document.getElementById('mShelf').innerText = fin.shelf_life;
    document.getElementById('mDepletion').innerText = fin.soil_depletion;
    
    document.getElementById('mSeason').innerText = fin.season;
    document.getElementById('mTemp').innerText = fin.temperature;
    document.getElementById('mFertilizer').innerText = fin.fertilizers;
    document.getElementById('mPest').innerText = fin.pests;
    document.getElementById('mDisease').innerText = fin.diseases;
    document.getElementById('mWeather').innerText = fin.weather_sensitivity;
    
    document.getElementById('mDemand').innerText = fin.demand;
    document.getElementById('mMsp').innerText = fin.msp === 0 ? "Not Applicable" : fin.msp;
    document.getElementById('mPrice').innerText = fin.market_price;
    document.getElementById('mVol').innerText = fin.volatility;
    document.getElementById('mSeed').innerText = fin.seed_cost;
    document.getElementById('mSub').innerText = fin.subsidy;
    document.getElementById('mMach').innerText = fin.machinery;
    document.getElementById('mLab').innerText = fin.labour;
    
    document.getElementById('financialModal').classList.remove('hidden');
}

function closeModal() {
    document.getElementById('financialModal').classList.add('hidden');
}

// --- PDF Generation Logic ---
document.getElementById('downloadPdfBtn').addEventListener('click', function() {
    const element = document.querySelector('.tech-panel');
    const cropName = document.getElementById('modalCropName').innerText.split(' ')[0]; 
    
    const closeBtn = document.querySelector('.close-btn');
    const dlBtn = document.getElementById('downloadPdfBtn');
    closeBtn.style.display = 'none';
    dlBtn.style.display = 'none';

    const originalMaxHeight = element.style.maxHeight;
    const originalOverflow = element.style.overflow;
    element.style.maxHeight = 'none';
    element.style.overflow = 'visible';
    
    element.classList.add('pdf-mode'); 

    const opt = {
        margin:       [0.4, 0.4, 0.4, 0.4],
        filename:     `${cropName}_Advisory_Report.pdf`,
        image:        { type: 'jpeg', quality: 0.98 },
        pagebreak:    { mode: ['avoid-all', 'css', 'legacy'] },
        html2canvas:  { 
            scale: 2, 
            useCORS: true, 
            backgroundColor: '#ffffff',
            scrollY: 0
        }, 
        jsPDF: { unit: 'in', format: 'a4', orientation: 'portrait' }
    };

    html2pdf().set(opt).from(element).save().then(() => {
        closeBtn.style.display = 'block';
        dlBtn.style.display = 'inline-block';
        element.style.maxHeight = originalMaxHeight || '';
        element.style.overflow = originalOverflow || '';
        element.classList.remove('pdf-mode'); 
    });
});