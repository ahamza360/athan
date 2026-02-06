// Constants
const PRAYERS = ["Fajr", "Dhuhr", "Asr", "Maghrib", "Isha"];
const DISPLAY_PRAYERS = ["Fajr", "Sunrise", "Dhuhr", "Asr", "Maghrib", "Isha"];

// Prayer icons (inspired by reference images - sunrise, sun, sunset, moon style)
const PRAYER_ICONS = {
  // Fajr - sunrise over horizon with waves (dawn)
  Fajr: `<path stroke-linecap="round" stroke-linejoin="round" d="M12 7a4 4 0 014 4H8a4 4 0 014-4zm0-3v2m-6 5H4m2.5-4.5L5 5m14 6h-2m-.5-4.5L18 5M6 17h12M4 20h16" />`,
  
  // Sunrise - sun rising over horizon
  Sunrise: `<path stroke-linecap="round" stroke-linejoin="round" d="M12 7a4 4 0 014 4H8a4 4 0 014-4zm0-3v2m-6 5H4m2.5-4.5L5 5m14 6h-2m-.5-4.5L18 5M4 15h16" />`,
  
  // Dhuhr - full sun with rays (midday)
  Dhuhr: `<circle cx="12" cy="12" r="3" fill="none" /><path stroke-linecap="round" d="M12 5v2m0 10v2m7-7h-2M7 12H5m11.5-5.5l-1 1m-7 0l-1-1m9 9l-1-1m-7 0l-1 1" />`,
  
  // Asr - sun with rays (afternoon, slightly smaller)
  Asr: `<circle cx="12" cy="12" r="2.5" fill="none" /><path stroke-linecap="round" d="M12 6v1.5m0 9v1.5m6-6h-1.5M7.5 12H6m10-4.5l-1 1m-6 0l-1-1m8 8l-1-1m-6 0l-1 1" />`,
  
  // Maghrib - sunset over horizon with down indicator
  Maghrib: `<path stroke-linecap="round" stroke-linejoin="round" d="M12 11a4 4 0 014 4H8a4 4 0 014-4zm0-5v3m0 0l-2-2m2 2l2-2M4 19h16" />`,
  
  // Isha - crescent moon
  Isha: `<path stroke-linecap="round" stroke-linejoin="round" d="M17.5 17.5a7 7 0 01-9.9-9.9 7 7 0 109.9 9.9z" />`,
};

// API helpers
async function fetchJson(path, options = {}) {
  const res = await fetch(path, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  return res.json();
}

function formatTime(iso) {
  if (!iso) return "--";
  const date = new Date(iso);
  return date.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
}

// Theme management
function initTheme() {
  const saved = localStorage.getItem('theme');
  const prefersDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
  
  if (saved === 'dark' || (!saved && prefersDark)) {
    document.documentElement.classList.add('dark');
  } else {
    document.documentElement.classList.remove('dark');
  }
}

function toggleTheme() {
  const isDark = document.documentElement.classList.toggle('dark');
  localStorage.setItem('theme', isDark ? 'dark' : 'light');
}

// Time updates
function updateCurrentTime() {
  const now = new Date();
  document.getElementById("currentTime").textContent = now.toLocaleTimeString([], { 
    hour: "2-digit", 
    minute: "2-digit", 
    second: "2-digit" 
  });
}

// Load timings data
let currentTimings = null;

async function loadTimings() {
  const data = await fetchJson("/api/timings");
  if (data.status === "loading") return;
  
  currentTimings = data;

  document.getElementById("todayDate").textContent = data.date;
  document.getElementById("tz").textContent = data.timezone;
  document.getElementById("nextAthan").textContent = data.next_prayer || "--";
  document.getElementById("nextTime").textContent = formatTime(data.next_time);

  // Update prayer time cards
  for (const prayer of DISPLAY_PRAYERS) {
    const timeEl = document.getElementById(`prayer-time-${prayer}`);
    if (timeEl) {
      const time = data.times?.[prayer];
      let timeText = formatTime(time);
      
      if (prayer === "Fajr" && data.actual_fajr && data.actual_fajr !== time) {
        timeText = formatTime(time);
        const actualEl = document.getElementById(`prayer-actual-${prayer}`);
        if (actualEl) {
          actualEl.textContent = `Actual: ${formatTime(data.actual_fajr)}`;
          actualEl.classList.remove('hidden');
        }
      }
      
      timeEl.textContent = timeText;
    }
  }
  
  // Highlight next prayer
  updateNextPrayerHighlight(data.next_prayer);
}

function updateNextPrayerHighlight(nextPrayer) {
  for (const prayer of DISPLAY_PRAYERS) {
    const card = document.getElementById(`prayer-card-${prayer}`);
    if (card) {
      if (prayer === nextPrayer) {
        card.classList.add('ring-2', 'ring-primary-500', 'bg-primary-50', 'dark:bg-primary-900/20');
      } else {
        card.classList.remove('ring-2', 'ring-primary-500', 'bg-primary-50', 'dark:bg-primary-900/20');
      }
    }
  }
}

// Prayer icon colors (matching reference images)
const PRAYER_COLORS = {
  Fajr: 'text-orange-400',
  Sunrise: 'text-yellow-500',
  Dhuhr: 'text-yellow-500',
  Asr: 'text-cyan-500',
  Maghrib: 'text-teal-500',
  Isha: 'text-indigo-400',
};

// Render prayer time cards
function renderPrayerTimeCards() {
  const container = document.getElementById("prayerTimesGrid");
  container.innerHTML = "";
  
  for (const prayer of DISPLAY_PRAYERS) {
    const card = document.createElement("div");
    card.id = `prayer-card-${prayer}`;
    card.className = `bg-white dark:bg-slate-800 rounded-2xl p-4 shadow-soft hover:shadow-hover transition-all duration-300 cursor-default group`;
    
    const iconColor = PRAYER_COLORS[prayer] || 'text-primary-500';
    
    card.innerHTML = `
      <div class="flex flex-col items-center text-center">
        <div class="w-12 h-12 rounded-xl bg-secondary-50 dark:bg-slate-700 flex items-center justify-center mb-3 group-hover:scale-110 transition-transform">
          <svg class="w-7 h-7 ${iconColor}" fill="none" stroke="currentColor" stroke-width="1.5" viewBox="0 0 24 24">
            ${PRAYER_ICONS[prayer]}
          </svg>
        </div>
        <p class="text-sm font-medium text-secondary-500 dark:text-slate-400 mb-1">${prayer}</p>
        <p id="prayer-time-${prayer}" class="text-xl font-semibold font-display">--</p>
        <p id="prayer-actual-${prayer}" class="text-xs text-secondary-400 dark:text-slate-500 mt-1 hidden"></p>
      </div>
    `;
    
    container.appendChild(card);
  }
}

// Render audio settings
async function renderAudioSettings() {
  const [settings, audios] = await Promise.all([
    fetchJson("/api/settings"),
    fetchJson("/api/audios"),
  ]);

  const container = document.getElementById("audioSettings");
  container.innerHTML = "";
  
  for (const prayer of PRAYERS) {
    const card = document.createElement("div");
    card.className = "bg-white dark:bg-slate-800 rounded-2xl p-5 shadow-soft";
    
    const iconColor = PRAYER_COLORS[prayer] || 'text-primary-500';
    
    card.innerHTML = `
      <div class="flex flex-col md:flex-row md:items-center gap-4">
        <div class="flex items-center gap-3 md:w-32">
          <div class="w-10 h-10 rounded-xl bg-secondary-50 dark:bg-slate-700 flex items-center justify-center">
            <svg class="w-5 h-5 ${iconColor}" fill="none" stroke="currentColor" stroke-width="1.5" viewBox="0 0 24 24">
              ${PRAYER_ICONS[prayer]}
            </svg>
          </div>
          <span class="font-semibold">${prayer}</span>
        </div>
        
        <div class="flex-1 grid grid-cols-1 sm:grid-cols-3 gap-4">
          <!-- Audio Select -->
          <div class="space-y-1">
            <label class="text-xs font-medium text-secondary-500 dark:text-slate-400 uppercase tracking-wide">Audio File</label>
            <select id="audio-${prayer}" class="w-full px-3 py-2 bg-secondary-50 dark:bg-slate-700 border border-secondary-200 dark:border-slate-600 rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-primary-500 transition-all">
              ${(audios.files || []).map(file => `
                <option value="${file}" ${settings.selected_audio?.[prayer] === file ? 'selected' : ''}>${file}</option>
              `).join('')}
            </select>
          </div>
          
          <!-- Volume -->
          <div class="space-y-1">
            <label class="text-xs font-medium text-secondary-500 dark:text-slate-400 uppercase tracking-wide">Volume</label>
            <input type="number" id="volume-${prayer}" min="1" max="100" step="1"
              value="${settings.prayer_volumes?.[prayer] ? Math.round(settings.prayer_volumes[prayer] * 100) : 70}"
              class="w-full px-3 py-2 bg-secondary-50 dark:bg-slate-700 border border-secondary-200 dark:border-slate-600 rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-primary-500 transition-all"
              placeholder="1-100"
            />
          </div>
          
          <!-- Speed -->
          <div class="space-y-1">
            <label class="text-xs font-medium text-secondary-500 dark:text-slate-400 uppercase tracking-wide">Speed</label>
            <select id="speed-${prayer}" class="w-full px-3 py-2 bg-secondary-50 dark:bg-slate-700 border border-secondary-200 dark:border-slate-600 rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-primary-500 transition-all">
              ${[1.0, 1.25, 1.5, 1.75, 2.0].map(s => `
                <option value="${s}" ${settings.prayer_speeds?.[prayer] && Math.abs(settings.prayer_speeds[prayer] - s) < 0.01 ? 'selected' : ''}>${s}x</option>
              `).join('')}
            </select>
          </div>
        </div>
        
        <!-- Test Button -->
        <button 
          onclick="testPrayerAudio('${prayer}')"
          class="px-4 py-2 bg-primary-500 hover:bg-primary-600 text-white text-sm font-medium rounded-xl transition-all duration-200 hover:shadow-hover flex items-center justify-center gap-2"
        >
          <svg class="w-4 h-4" fill="none" stroke="currentColor" stroke-width="1.5" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" d="M5.25 5.653c0-.856.917-1.398 1.667-.986l11.54 6.348a1.125 1.125 0 010 1.971l-11.54 6.347a1.125 1.125 0 01-1.667-.985V5.653z" />
          </svg>
          Test
        </button>
      </div>
    `;
    
    container.appendChild(card);
    
    // Add event listeners
    document.getElementById(`audio-${prayer}`).addEventListener('change', (e) => updateAudio(prayer, e.target.value));
    document.getElementById(`volume-${prayer}`).addEventListener('change', (e) => updatePrayerVolume(prayer, e.target.value));
    document.getElementById(`speed-${prayer}`).addEventListener('change', (e) => updatePrayerSpeed(prayer, e.target.value));
  }
}

// API update functions
async function updateAudio(prayer, file) {
  const settings = await fetchJson("/api/settings");
  settings.selected_audio = settings.selected_audio || {};
  settings.selected_audio[prayer] = file;
  await fetchJson("/api/settings", {
    method: "POST",
    body: JSON.stringify({ selected_audio: settings.selected_audio }),
  });
}

async function updatePrayerVolume(prayer, value) {
  const volume = value ? parseFloat(value) / 100 : null;
  const settings = await fetchJson("/api/settings");
  const prayer_volumes = settings.prayer_volumes || {};
  if (volume === null || value === "") {
    delete prayer_volumes[prayer];
  } else {
    prayer_volumes[prayer] = Math.max(0, Math.min(1, volume));
  }
  await fetchJson("/api/settings", {
    method: "POST",
    body: JSON.stringify({ prayer_volumes }),
  });
}

async function updatePrayerSpeed(prayer, value) {
  const speed = value ? parseFloat(value) : 1.0;
  const settings = await fetchJson("/api/settings");
  const prayer_speeds = settings.prayer_speeds || {};
  if (speed === 1.0) {
    delete prayer_speeds[prayer];
  } else {
    prayer_speeds[prayer] = speed;
  }
  await fetchJson("/api/settings", {
    method: "POST",
    body: JSON.stringify({ prayer_speeds }),
  });
}

async function testPrayerAudio(prayer) {
  const audio = document.getElementById(`audio-${prayer}`).value;
  const volume = parseInt(document.getElementById(`volume-${prayer}`).value) / 100;
  const speed = parseFloat(document.getElementById(`speed-${prayer}`).value);
  
  await fetchJson("/api/test-audio", {
    method: "POST",
    body: JSON.stringify({ prayer, volume, speed, audio }),
  });
}

async function silentNow() {
  await fetchJson("/api/silent", { method: "POST" });
}

// Custom Fajr functions
async function loadCustomFajr() {
  const settings = await fetchJson("/api/settings");
  if (settings.custom_fajr_time) {
    document.getElementById("customFajrInput").value = settings.custom_fajr_time;
  }
}

async function saveCustomFajr() {
  const time = document.getElementById("customFajrInput").value;
  if (!time) return;
  await fetchJson("/api/settings", {
    method: "POST",
    body: JSON.stringify({ custom_fajr_time: time }),
  });
  await loadTimings();
}

async function clearCustomFajr() {
  document.getElementById("customFajrInput").value = "";
  await fetchJson("/api/settings", {
    method: "POST",
    body: JSON.stringify({ custom_fajr_time: null }),
  });
  await loadTimings();
}

// Event bindings
function bindEvents() {
  document.getElementById("silentBtn").addEventListener("click", silentNow);
  document.getElementById("saveFajrBtn").addEventListener("click", saveCustomFajr);
  document.getElementById("clearFajrBtn").addEventListener("click", clearCustomFajr);
  document.getElementById("themeToggle").addEventListener("click", toggleTheme);
}

// Initialize
initTheme();
bindEvents();
updateCurrentTime();
setInterval(updateCurrentTime, 1000);

(async () => {
  renderPrayerTimeCards();
  await renderAudioSettings();
  await loadTimings();
  await loadCustomFajr();
  setInterval(loadTimings, 60000);
})();
