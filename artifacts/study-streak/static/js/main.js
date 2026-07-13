// ===== DARK MODE =====
(function() {
  const saved = localStorage.getItem('darkMode');
  if (saved === 'true') {
    document.documentElement.classList.add('dark-pending');
  }
})();

document.addEventListener('DOMContentLoaded', function() {
  // Apply dark mode on page load
  const savedDark = localStorage.getItem('darkMode') === 'true';
  if (savedDark) document.body.classList.add('dark');

  const toggle = document.getElementById('darkToggle');
  if (toggle) {
    toggle.addEventListener('click', function() {
      document.body.classList.toggle('dark');
      localStorage.setItem('darkMode', document.body.classList.contains('dark'));
      updateCharts();
    });
  }

  // ===== HAMBURGER MENU =====
  const hamburger = document.getElementById('hamburger');
  const nav = document.getElementById('mainNav');
  if (hamburger && nav) {
    hamburger.addEventListener('click', function() {
      nav.classList.toggle('open');
    });
    document.addEventListener('click', function(e) {
      if (!hamburger.contains(e.target) && !nav.contains(e.target)) {
        nav.classList.remove('open');
      }
    });
  }

  // ===== AUTO-DISMISS ALERTS =====
  const alerts = document.querySelectorAll('.alert');
  alerts.forEach(function(alert) {
    setTimeout(function() {
      alert.style.transition = 'opacity 0.5s, transform 0.5s';
      alert.style.opacity = '0';
      alert.style.transform = 'translateY(-10px)';
      setTimeout(function() { alert.remove(); }, 500);
    }, 4000);
  });

  // ===== STUDY ANALYTICS CHART =====
  const chartCanvas = document.getElementById('studyChart');
  if (chartCanvas) {
    const labels = JSON.parse(chartCanvas.dataset.labels || '[]');
    const values = JSON.parse(chartCanvas.dataset.values || '[]');
    renderStudyChart(chartCanvas, labels, values);
  }
});

// ===== CHARTS =====
let studyChartInstance = null;

function renderStudyChart(canvas, labels, values) {
  const isDark = document.body.classList.contains('dark');
  const textColor = isDark ? '#a1a1cc' : '#6b7280';
  const gridColor = isDark ? '#2d2b4e' : '#e5e7eb';

  if (studyChartInstance) studyChartInstance.destroy();

  const colors = [
    '#7c3aed', '#06b6d4', '#f59e0b', '#10b981', '#ef4444',
    '#8b5cf6', '#0ea5e9', '#f97316', '#14b8a6', '#ec4899'
  ];

  if (labels.length === 0) {
    canvas.parentElement.innerHTML = '<div class="empty-state"><div class="empty-state-icon">📊</div><div class="empty-state-text">Log study sessions to see your analytics</div></div>';
    return;
  }

  studyChartInstance = new Chart(canvas, {
    type: 'doughnut',
    data: {
      labels: labels,
      datasets: [{
        data: values,
        backgroundColor: colors.slice(0, labels.length),
        borderWidth: 0,
        hoverOffset: 8,
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      cutout: '65%',
      plugins: {
        legend: {
          position: 'right',
          labels: {
            color: textColor,
            font: { size: 12, weight: '600' },
            padding: 16,
            usePointStyle: true,
            pointStyleWidth: 10,
          }
        },
        tooltip: {
          callbacks: {
            label: function(context) {
              return ' ' + context.label + ': ' + context.parsed + ' min';
            }
          }
        }
      }
    }
  });
}

function updateCharts() {
  const canvas = document.getElementById('studyChart');
  if (canvas && studyChartInstance) {
    const labels = JSON.parse(canvas.dataset.labels || '[]');
    const values = JSON.parse(canvas.dataset.values || '[]');
    renderStudyChart(canvas, labels, values);
  }
}

// ===== POMODORO TIMER =====
let timerInterval = null;
let totalSeconds = 25 * 60;
let remainingSeconds = totalSeconds;
let isRunning = false;
let sessionCount = 0;

function updateTimerDisplay() {
  const mins = Math.floor(remainingSeconds / 60);
  const secs = remainingSeconds % 60;
  const display = document.getElementById('timerDisplay');
  if (display) {
    display.textContent = String(mins).padStart(2, '0') + ':' + String(secs).padStart(2, '0');
  }

  // Update SVG ring
  const ring = document.getElementById('progressRing');
  if (ring) {
    const circumference = 2 * Math.PI * 115;
    const offset = circumference * (1 - remainingSeconds / totalSeconds);
    ring.style.strokeDasharray = circumference;
    ring.style.strokeDashoffset = offset;
  }
}

function startTimer() {
  if (isRunning) return;
  isRunning = true;
  document.getElementById('startBtn').disabled = true;
  document.getElementById('pauseBtn').disabled = false;

  timerInterval = setInterval(function() {
    if (remainingSeconds <= 0) {
      clearInterval(timerInterval);
      isRunning = false;
      sessionCount++;
      document.getElementById('sessionCount').textContent = sessionCount;
      document.getElementById('startBtn').disabled = false;
      document.getElementById('pauseBtn').disabled = true;
      playAlert();
      showNotification('Pomodoro complete! Take a break.');
      resetTimer(false);
      return;
    }
    remainingSeconds--;
    updateTimerDisplay();
  }, 1000);
}

function pauseTimer() {
  clearInterval(timerInterval);
  isRunning = false;
  document.getElementById('startBtn').disabled = false;
  document.getElementById('pauseBtn').disabled = true;
}

function resetTimer(full) {
  clearInterval(timerInterval);
  isRunning = false;
  const mode = document.getElementById('timerMode');
  const selectedMode = mode ? mode.value : '25';
  totalSeconds = parseInt(selectedMode) * 60;
  remainingSeconds = full === false ? 25 * 60 : totalSeconds;
  updateTimerDisplay();
  if (document.getElementById('startBtn')) {
    document.getElementById('startBtn').disabled = false;
    document.getElementById('pauseBtn').disabled = true;
  }
}

function playAlert() {
  try {
    const ctx = new (window.AudioContext || window.webkitAudioContext)();
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    osc.connect(gain);
    gain.connect(ctx.destination);
    osc.frequency.value = 800;
    osc.type = 'sine';
    gain.gain.setValueAtTime(0.5, ctx.currentTime);
    gain.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + 1.5);
    osc.start(ctx.currentTime);
    osc.stop(ctx.currentTime + 1.5);
  } catch(e) {}
}

function showNotification(msg) {
  if ('Notification' in window && Notification.permission === 'granted') {
    new Notification('StudyStreak', { body: msg, icon: '/static/favicon.ico' });
  }
}

document.addEventListener('DOMContentLoaded', function() {
  // Timer setup
  const startBtn = document.getElementById('startBtn');
  const pauseBtn = document.getElementById('pauseBtn');
  const resetBtn = document.getElementById('resetBtn');
  const modeSelect = document.getElementById('timerMode');

  if (startBtn) {
    startBtn.addEventListener('click', startTimer);
    pauseBtn.addEventListener('click', pauseTimer);
    resetBtn.addEventListener('click', function() { resetTimer(true); });
    updateTimerDisplay();

    if ('Notification' in window) {
      Notification.requestPermission();
    }
  }

  if (modeSelect) {
    modeSelect.addEventListener('change', function() {
      resetTimer(true);
    });
  }

  // ===== QUIZ OPTION HIGHLIGHT =====
  const quizOptions = document.querySelectorAll('.quiz-option-label');
  quizOptions.forEach(function(label) {
    const radio = label.previousElementSibling;
    if (radio) {
      label.parentElement.addEventListener('click', function() {
        quizOptions.forEach(function(l) {
          l.parentElement.classList.remove('selected');
        });
        label.parentElement.classList.add('selected');
      });
    }
  });
});
