const PRAYERS = ["Fajr", "Dhuhr", "Asr", "Maghrib", "Isha"];
const DISPLAY_PRAYERS = ["Fajr", "Dhuhr", "Asr", "Maghrib", "Isha", "Sunrise"];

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

function updateCurrentTime() {
  const now = new Date();
  document.getElementById("currentTime").textContent = now.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit", second: "2-digit" });
}

async function loadTimings() {
  const data = await fetchJson("/api/timings");
  if (data.status === "loading") return;

  document.getElementById("todayDate").textContent = data.date;
  document.getElementById("tz").textContent = data.timezone;
  document.getElementById("nextAthan").textContent = data.next_prayer || "--";
  document.getElementById("nextTime").textContent = formatTime(data.next_time);

  // Update times in prayer settings
  for (const prayer of DISPLAY_PRAYERS) {
    const timeEl = document.getElementById(`time-${prayer}`);
    if (timeEl) {
      const time = data.times?.[prayer];
      timeEl.textContent = formatTime(time);
    }
  }
}

async function loadPrayerSettings() {
  const [settings, audios] = await Promise.all([
    fetchJson("/api/settings"),
    fetchJson("/api/audios"),
  ]);

  const container = document.getElementById("prayerSettings");
  container.innerHTML = "";
  
  for (const prayer of DISPLAY_PRAYERS) {
    const row = document.createElement("div");
    row.className = "prayer-row";
    
    const nameTime = document.createElement("div");
    nameTime.className = "prayer-name-time";
    nameTime.innerHTML = `
      <div class="prayer-name">${prayer}</div>
      <div class="prayer-time" id="time-${prayer}">--</div>
    `;
    row.appendChild(nameTime);
    
    if (PRAYERS.includes(prayer)) {
      const controls = document.createElement("div");
      controls.className = "prayer-controls";
      
      // Audio selector
      const audioGroup = document.createElement("div");
      audioGroup.className = "control-group";
      audioGroup.innerHTML = '<label>Audio</label>';
      const select = document.createElement("select");
      for (const file of audios.files || []) {
        const opt = document.createElement("option");
        opt.value = file;
        opt.textContent = file;
        if (settings.selected_audio?.[prayer] === file) {
          opt.selected = true;
        }
        select.appendChild(opt);
      }
      select.addEventListener("change", () => updateAudio(prayer, select.value));
      audioGroup.appendChild(select);
      controls.appendChild(audioGroup);
      
      // Volume control
      const volumeGroup = document.createElement("div");
      volumeGroup.className = "control-group volume-group";
      volumeGroup.innerHTML = '<label>Volume</label>';
      
      const volumeWrapper = document.createElement("div");
      volumeWrapper.className = "volume-wrapper";
      
      const volumeSlider = document.createElement("input");
      volumeSlider.type = "range";
      volumeSlider.min = "0";
      volumeSlider.max = "100";
      volumeSlider.value = "70";
      const vol = settings.prayer_volumes?.[prayer];
      if (vol !== undefined && vol !== null) {
        volumeSlider.value = Math.round(vol * 100);
      }
      volumeSlider.id = `volume-${prayer}`;
      
      const volumeValue = document.createElement("span");
      volumeValue.className = "volume-value";
      volumeValue.textContent = volumeSlider.value + "%";
      
      volumeSlider.addEventListener("input", (e) => {
        volumeValue.textContent = e.target.value + "%";
      });
      volumeSlider.addEventListener("change", (e) => {
        updatePrayerVolume(prayer, e.target.value);
      });
      
      const testBtn = document.createElement("button");
      testBtn.className = "btn-test";
      testBtn.textContent = "Test";
      testBtn.addEventListener("click", () => testPrayerAudio(prayer));
      
      volumeWrapper.appendChild(volumeSlider);
      volumeWrapper.appendChild(volumeValue);
      volumeWrapper.appendChild(testBtn);
      volumeGroup.appendChild(volumeWrapper);
      controls.appendChild(volumeGroup);
      
      row.appendChild(controls);
    }
    
    container.appendChild(row);
  }
}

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

async function testPrayerAudio(prayer) {
  const settings = await fetchJson("/api/settings");
  const volume = settings.prayer_volumes?.[prayer];
  const audio = settings.selected_audio?.[prayer];
  
  await fetchJson("/api/test-audio", {
    method: "POST",
    body: JSON.stringify({ prayer, volume, audio }),
  });
}

async function silentNow() {
  await fetchJson("/api/silent", { method: "POST" });
}

function bindActions() {
  document.getElementById("silentBtn").addEventListener("click", silentNow);
}

bindActions();

updateCurrentTime();
setInterval(updateCurrentTime, 1000);

(async () => {
  await loadPrayerSettings();
  await loadTimings();
  setInterval(loadTimings, 60000);
})();
