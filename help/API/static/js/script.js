let currentProgress = 0;
let targetProgress = 0;
let pollingInterval = null;
let isPlantingActive = false;  // Track if planting is active
let isPollingActive = false;  // Track if polling is currently active

window.onload = () => {
  checkIfPlantingActive();  // Check planting status on page load
};

async function checkIfPlantingActive() {
  try {
    const response = await fetch('/api/is_planting');
    if (!response.ok) throw new Error('Failed to check planting status');
    const data = await response.json();

    if (data.plantingActive) {
      isPlantingActive = true;
      document.getElementById('input-screen').classList.add('hidden');
      document.getElementById('planting-screen').classList.remove('hidden');
      startPollingProgress();
    } else {
      isPlantingActive = false;
      document.getElementById('input-screen').classList.remove('hidden');
      document.getElementById('planting-screen').classList.add('hidden');
      stopPollingProgress(); // Ensure polling is stopped
    }
  } catch (error) {
    console.error('Error checking planting status:', error);
    showErrorBox();  // Show the error modal if the check fails
    stopPollingProgress();  // Stop polling if the API is unreachable
  }
}

function startPlanting() {
  const x = parseFloat(document.getElementById('x-dimension').value);
  const y = parseFloat(document.getElementById('y-dimension').value);
  const columnSeparation = parseFloat(document.getElementById('column-separation').value);
  const seedSpacing = parseFloat(document.getElementById('seed-spacing').value);
  const dispenseWater = document.getElementById('dispense-water').checked;

  clearInlineError();

  if (
    isNaN(x) || x <= 0 ||
    isNaN(y) || y <= 0 ||
    isNaN(columnSeparation) || columnSeparation <= 0 ||
    isNaN(seedSpacing) || seedSpacing <= 0
  ) {
    alert("Please enter positive values for all numeric fields.");
    return;
  }

  fetch('/api/start_planting', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ x, y, columnSeparation, seedSpacing, dispenseWater }),
  })
  .then(response => {
    if (!response.ok) throw new Error('Failed to start planting.');
    return response.json();
  })
  .then(data => {
    currentProgress = 0;
    targetProgress = 0;
    updateProgressBar();

    isPlantingActive = true;  // Mark planting as active
    document.getElementById('input-screen').classList.add('hidden');
    document.getElementById('planting-screen').classList.remove('hidden');

    startPollingProgress(); // Start polling as planting is active
  })
  .catch(error => {
    console.error('Error starting planting:', error);
    showInlineError("Unable to start planting. Please try again.");
  });
}

function stopPlanting() {
  if (pollingInterval) {
    clearInterval(pollingInterval);
    pollingInterval = null;
  }

  fetch('/api/stop_planting', { method: 'POST' })
    .then(() => {
      isPlantingActive = false;  // Mark planting as not active
      resetToHome();
    })
    .catch(err => {
      console.error('Error stopping planting:', err);
      isPlantingActive = false;  // Mark planting as not active
      resetToHome();
    });
}

function resetToHome() {
  document.getElementById('planting-screen').classList.add('hidden');
  document.getElementById('input-screen').classList.remove('hidden');

  document.getElementById('x-dimension').value = '';
  document.getElementById('y-dimension').value = '';
  document.getElementById('column-separation').value = '';
  document.getElementById('seed-spacing').value = '';
  document.getElementById('dispense-water').checked = false;

  currentProgress = 0;
  targetProgress = 0;
  updateProgressBar();

  hideErrorBox();
  clearInlineError();
}

function returnHome() {
  resetToHome();  // Go to the home screen
  checkIfPlantingActive();  // Check if planting is still active when going back to home
}

async function fetchCurrentProgressFromAPI() {
  try {
    const response = await fetch('/api/target_progress');
    if (!response.ok) throw new Error('Progress API failed.');
    const data = await response.json();

    if (typeof data.currentProgress === 'number' && typeof data.targetProgress === 'number') {
      currentProgress = data.currentProgress;
      targetProgress = data.targetProgress;
      updateProgressBar();

      if (currentProgress >= targetProgress) {
        plantingComplete();
      }
    }
  } catch (error) {
    console.error("Error fetching current progress:", error);
    showErrorBox(); // Show connection modal
    stopPollingProgress();  // Stop polling if there's an error
  }
}

function startPollingProgress() {
  if (isPollingActive) return;  // Prevent starting polling if already active
  isPollingActive = true;  // Mark polling as active
  pollingInterval = setInterval(fetchCurrentProgressFromAPI, 1000);  // Start polling for progress
}

function stopPollingProgress() {
  if (pollingInterval) {
    clearInterval(pollingInterval);
    pollingInterval = null;
  }
  isPollingActive = false;  // Mark polling as inactive
}

function updateProgressBar() {
  if (!targetProgress || targetProgress <= 0) return;

  let progressPercent = (currentProgress / targetProgress) * 100;
  progressPercent = Math.min(Math.max(progressPercent, 0), 100);

  const progressBar = document.getElementById('progress');
  const leafIcon = document.getElementById('leaf-icon');

  progressBar.style.width = `${progressPercent}%`;

  const leafWidthPx = leafIcon.offsetWidth || 24;
  const progressBarWidthPx = progressBar.parentElement.offsetWidth || 300;

  let leafLeftPx = (progressPercent / 100) * progressBarWidthPx - (leafWidthPx / 2);
  leafLeftPx = Math.min(Math.max(leafLeftPx, 0), progressBarWidthPx - leafWidthPx);

  leafIcon.style.left = `${leafLeftPx}px`;

  if (progressPercent === 100) {
    progressBar.style.borderRadius = "15px";
  } else if (progressPercent === 0) {
    progressBar.style.borderRadius = "0 0 0 0";
  } else {
    progressBar.style.borderRadius = "15px 0 0 15px";
  }
}

function plantingComplete() {
  clearInterval(pollingInterval);
  pollingInterval = null;

  document.getElementById('planting-title').textContent = "Planting Complete!";
  document.getElementById('stop-button').classList.add('hidden');
  document.getElementById('return-home-button').classList.remove('hidden');
}

function showInlineError(message) {
  const errorElem = document.getElementById('inline-error');
  errorElem.textContent = message;
  errorElem.classList.remove('hidden');
}

function clearInlineError() {
  const errorElem = document.getElementById('inline-error');
  errorElem.textContent = '';
  errorElem.classList.add('hidden');
}

function showErrorBox() {
  document.getElementById('connection-modal').classList.remove('hidden');
  document.getElementById('retry-button').classList.remove('hidden');  // Show retry button
}

function hideErrorBox() {
  document.getElementById('connection-modal').classList.add('hidden');
  document.getElementById('retry-button').classList.add('hidden');  // Hide retry button
}

// Retry button logic
function retryConnection() {
  hideErrorBox();  // Hide modal and retry button
  checkIfPlantingActive();  // Retry checking if planting is active
}

// "Home" button in the error modal
function goToHomeFromErrorModal() {
  stopPlanting();  // Stop planting and clear all polling requests
  resetToHome();  // Go to the home screen
  hideErrorBox();  // Hide the error modal
}