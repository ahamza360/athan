const PRAYERS = ["Fajr", "Dhuhr", "Asr", "Maghrib", "Isha", "Sunrise"];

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

async function loadTimings() {
  const data = await fetchJson("/api/timings");
  if (data.status === "loading") return;

  document.getElementById("todayDate").textContent = data.date;
  document.getElementById("tz").textContent = data.timezone;
  document.getElementById("nextAthan").textContent = data.next_prayer || "--";
  document.getElementById("nextTime").textContent = formatTime(data.next_time);

  const container = document.getElementById("timings");
  container.innerHTML = "";
  for (const prayer of PRAYERS) {
    const item = document.createElement("div");
    item.className = "timing-item";
    const time = data.times?.[prayer];
    item.innerHTML = `<div class="label">${prayer}</div><div class="value">${formatTime(time)}</div>`;
    container.appendChild(item);
  }
}

async function loadAudioSelectors() {
  const [settings, audios] = await Promise.all([
    fetchJson("/api/settings"),
    fetchJson("/api/audios"),
  ]);

  const container = document.getElementById("audioSelectors");
  container.innerHTML = "";
  for (const prayer of ["Fajr", "Dhuhr", "Asr", "Maghrib", "Isha"]) {
    const wrapper = document.createElement("div");
    wrapper.className = "selector";
    const label = document.createElement("div");
    label.className = "label";
    label.textContent = prayer;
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
    wrapper.appendChild(label);
    wrapper.appendChild(select);
    container.appendChild(wrapper);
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

async function silentNow() {
  await fetchJson("/api/silent", { method: "POST" });
}

function bindActions() {
  document.getElementById("silentBtn").addEventListener("click", silentNow);
}

bindActions();
loadTimings();
loadAudioSelectors();
setInterval(loadTimings, 60000);
