/**
 * @file app.js — Frontend Interaction and Predictive Oracle Controller
 */

document.addEventListener("DOMContentLoaded", () => {
  // State
  let metaData = null;
  let trajectoryChartInstance = null;
  let lastPredictionRequest = null;
  let whatIfDebounceTimer = null;

  // DOM Elements
  const themeToggleBtn = document.getElementById("themeToggleBtn");
  const themeIcon = document.getElementById("themeIcon");
  const tabButtons = document.querySelectorAll(".tab-btn");
  const tabContents = document.querySelectorAll(".tab-content");

  const predictionForm = document.getElementById("predictionForm");
  const sourceStation = document.getElementById("sourceStation");
  const destStation = document.getElementById("destStation");
  const swapStationsBtn = document.getElementById("swapStationsBtn");
  const trainSelect = document.getElementById("trainSelect");
  const distanceKm = document.getElementById("distanceKm");
  const bookingDateInput = document.getElementById("bookingDate");
  const journeyDateInput = document.getElementById("journeyDate");
  const initialWlInput = document.getElementById("initialWl");
  const currentWlInput = document.getElementById("currentWl");
  const spotsMovedBadge = document.getElementById("spotsMovedBadge");
  const velocityBadge = document.getElementById("velocityBadge");
  const festivalAlertBox = document.getElementById("festivalAlertBox");
  const festivalTitle = document.getElementById("festivalTitle");
  const resetFormBtn = document.getElementById("resetFormBtn");

  // Output Elements
  const probValue = document.getElementById("probValue");
  const zoneStatusPill = document.getElementById("zoneStatusPill");
  const verdictText = document.getElementById("verdictText");
  const gaugeNeedle = document.getElementById("gaugeNeedle");
  const gaugeActiveArc = document.getElementById("gaugeActiveArc");
  const flatDeadlineDate = document.getElementById("flatDeadlineDate");
  const hoursToChartBadge = document.getElementById("hoursToChartBadge");
  const cancellationAdvice = document.getElementById("cancellationAdvice");
  const factorsList = document.getElementById("factorsList");
  const alternativesList = document.getElementById("alternativesList");
  const whatIfWlSlider = document.getElementById("whatIfWlSlider");
  const sliderWlVal = document.getElementById("sliderWlVal");
  const whatIfInsightText = document.getElementById("whatIfInsightText");

  // PNR Elements
  const pnrForm = document.getElementById("pnrForm");
  const pnrResultArea = document.getElementById("pnrResultArea");
  const pnrDisplayNo = document.getElementById("pnrDisplayNo");
  const pnrProbVal = document.getElementById("pnrProbVal");
  const pnrZoneBadge = document.getElementById("pnrZoneBadge");
  const pnrVerdictText = document.getElementById("pnrVerdictText");
  const pnrDeadlines = document.getElementById("pnrDeadlines");

  // Festivals Grid
  const festivalsGrid = document.getElementById("festivalsGrid");

  // --- 1. THEME TOGGLE ---
  const currentTheme = localStorage.getItem("theme") || "dark";
  document.documentElement.setAttribute("data-theme", currentTheme);
  themeIcon.textContent = currentTheme === "dark" ? "☀️" : "🌙";

  themeToggleBtn.addEventListener("click", () => {
    const activeTheme = document.documentElement.getAttribute("data-theme");
    const nextTheme = activeTheme === "dark" ? "light" : "dark";
    document.documentElement.setAttribute("data-theme", nextTheme);
    localStorage.setItem("theme", nextTheme);
    themeIcon.textContent = nextTheme === "dark" ? "☀️" : "🌙";
    if (trajectoryChartInstance) {
      updateChartTheme(nextTheme);
    }
  });

  // --- 2. TABS SWITCHING ---
  tabButtons.forEach(btn => {
    btn.addEventListener("click", () => {
      tabButtons.forEach(b => b.classList.remove("active"));
      tabContents.forEach(c => c.style.display = "none");

      btn.classList.add("active");
      const targetId = `tab-${btn.dataset.tab}`;
      const targetEl = document.getElementById(targetId);
      if (targetEl) targetEl.style.display = "block";
    });
  });

  // --- 3. INITIALIZE DEFAULT DATES ---
  function initDefaultDates() {
    const today = new Date();
    const defaultBooking = new Date(today);
    defaultBooking.setDate(today.getDate() - 10);
    const defaultJourney = new Date(today);
    defaultJourney.setDate(today.getDate() + 7);

    bookingDateInput.value = defaultBooking.toISOString().split("T")[0];
    journeyDateInput.value = defaultJourney.toISOString().split("T")[0];
    updateMovementBadges();
    checkFestivalRush();
  }

  // --- 4. FETCH METADATA FROM BACKEND ---
  async function loadMetadata() {
    try {
      const res = await fetch("/meta");
      if (!res.ok) throw new Error("Failed to fetch meta");
      metaData = await res.json();

      // Populate festival cards
      if (festivalsGrid && metaData.festival_calendar) {
        festivalsGrid.innerHTML = metaData.festival_calendar.map(fest => `
          <div style="background: var(--bg-card); border: 1px solid var(--border-subtle); padding: 14px 18px; border-radius: 10px;">
            <div style="display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 6px;">
              <strong style="color: var(--yellow); font-size: 14px;">${fest.name}</strong>
              <span style="font-size: 11px; color: var(--text-muted);">Month ${fest.month}</span>
            </div>
            <p style="font-size: 12px; color: var(--text-muted);">
              Peak travel dates: Day ${fest.days.join(", ")}
            </p>
            <div style="margin-top: 8px; font-size: 11px; color: var(--red); font-weight: 600;">
              ⚠️ Severe clearance drop: Expect 30-40% lower confirmation rates.
            </div>
          </div>
        `).join("");
      }

      checkFestivalRush();
    } catch (e) {
      console.warn("Using offline fallback meta:", e);
    }
  }

  // --- 5. SWAP STATIONS & AUTO-FILL DISTANCES ---
  swapStationsBtn.addEventListener("click", () => {
    const srcVal = sourceStation.value;
    const dstVal = destStation.value;
    sourceStation.value = dstVal;
    destStation.value = srcVal;
    lookupRouteDistance();
  });

  sourceStation.addEventListener("change", lookupRouteDistance);
  destStation.addEventListener("change", lookupRouteDistance);

  function lookupRouteDistance() {
    const src = sourceStation.value;
    const dst = destStation.value;

    if (metaData && metaData.trains) {
      const match = metaData.trains.find(t =>
        (t.source === src && t.destination === dst) ||
        (t.source === dst && t.destination === src)
      );
      if (match) {
        distanceKm.value = match.distance_km;
        const opt = trainSelect.querySelector(`option[value="${match.number}"]`);
        if (opt) {
          trainSelect.value = match.number;
        }
        return;
      }
    }

    distanceKm.value = 1150;
  }

  trainSelect.addEventListener("change", () => {
    const tVal = trainSelect.value;
    if (metaData && metaData.trains && tVal !== "custom") {
      const t = metaData.trains.find(x => x.number === tVal);
      if (t) {
        distanceKm.value = t.distance_km;
        if (sourceStation.querySelector(`option[value="${t.source}"]`)) {
          sourceStation.value = t.source;
        }
        if (destStation.querySelector(`option[value="${t.destination}"]`)) {
          destStation.value = t.destination;
        }
      }
    }
  });

  // --- 6. WAITLIST MOVEMENT CALCULATION ---
  function updateMovementBadges() {
    const initWl = parseInt(initialWlInput.value, 10) || 1;
    const currWl = parseInt(currentWlInput.value, 10) || 1;
    const moved = initWl - currWl;

    const bDate = new Date(bookingDateInput.value);
    const today = new Date();
    const elapsedDays = Math.max(1, Math.round((today - bDate) / (1000 * 60 * 60 * 24)));

    const vel = (moved / elapsedDays).toFixed(1);

    if (moved >= 0) {
      spotsMovedBadge.textContent = `-${moved} spots cleared`;
      spotsMovedBadge.style.color = "var(--green)";
      velocityBadge.textContent = `~${Math.max(0.1, vel)} spots/day`;
    } else {
      spotsMovedBadge.textContent = `+${Math.abs(moved)} (Queue Increased)`;
      spotsMovedBadge.style.color = "var(--red)";
      velocityBadge.textContent = `0.0 spots/day`;
    }
  }

  initialWlInput.addEventListener("input", updateMovementBadges);
  currentWlInput.addEventListener("input", updateMovementBadges);
  bookingDateInput.addEventListener("change", updateMovementBadges);

  // --- 7. FESTIVAL RUSH CHECK ---
  function checkFestivalRush() {
    if (!journeyDateInput.value) return;
    const jDate = new Date(journeyDateInput.value);
    const month = jDate.getMonth() + 1;
    const day = jDate.getDate();

    let matched = null;
    if (metaData && metaData.festival_calendar) {
      matched = metaData.festival_calendar.find(f => f.month === month && f.days.includes(day));
    } else {
      if (month === 10 || month === 11) matched = { name: "Diwali / Chhath / Durga Puja Rush" };
      else if (month === 3) matched = { name: "Holi Festival Surge" };
      else if (month === 5) matched = { name: "Summer Vacation Peak" };
    }

    if (matched) {
      festivalAlertBox.style.display = "flex";
      festivalTitle.textContent = `⚡ Festival Rush: ${matched.name}`;
      festivalAlertBox.dataset.isFestival = "1";
    } else {
      festivalAlertBox.style.display = "none";
      festivalAlertBox.dataset.isFestival = "0";
    }
  }

  journeyDateInput.addEventListener("change", checkFestivalRush);

  // --- 8. PREDICTION FORM SUBMISSION ---
  predictionForm.addEventListener("submit", async (e) => {
    e.preventDefault();

    const selectedClassEl = document.querySelector('input[name="travel_class"]:checked');
    const selectedClass = selectedClassEl ? selectedClassEl.value : "3A";

    const payload = {
      train_no: trainSelect.value !== "custom" ? trainSelect.value : "12000",
      source: sourceStation.value,
      destination: destStation.value,
      distance_km: parseInt(distanceKm.value, 10),
      travel_class: selectedClass,
      quota: document.getElementById("quotaSelect").value,
      waitlist_type: document.getElementById("waitlistType").value,
      booking_date: bookingDateInput.value,
      journey_date: journeyDateInput.value,
      initial_wl_position: parseInt(initialWlInput.value, 10),
      current_wl_position: parseInt(currentWlInput.value, 10),
      is_festival_season: parseInt(festivalAlertBox.dataset.isFestival || "0", 10)
    };

    lastPredictionRequest = payload;
    await executePrediction(payload);
  });

  async function executePrediction(payload) {
    const btn = document.getElementById("predictBtn");
    btn.disabled = true;
    btn.innerHTML = `<span>⏳</span> Consulting Oracle...`;

    try {
      const res = await fetch("/predict", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload)
      });

      if (!res.ok) {
        const err = await res.json();
        throw new Error(err.detail || "Prediction failed");
      }

      const data = await res.json();
      renderPredictionResults(data);
    } catch (err) {
      alert(`Error running prediction: ${err.message}`);
    } finally {
      btn.disabled = false;
      btn.innerHTML = `<span>🔮</span> Calculate Confirmation Odds`;
    }
  }

  // --- 9. RENDER PREDICTION RESULTS ---
  function renderPredictionResults(data) {
    const prob = data.probability;

    probValue.textContent = prob.toFixed(1);
    probValue.style.color = data.zone_color;

    zoneStatusPill.textContent = `● ${data.zone_label}`;
    zoneStatusPill.style.background = `${data.zone_color}22`;
    zoneStatusPill.style.color = data.zone_color;

    verdictText.innerHTML = `
      <strong>${data.verdict}</strong>
      <div style="margin-top: 6px; font-size: 12px; color: var(--text-subtle);">
        Confidence Interval: ${data.probability_range.lower}% – ${data.probability_range.upper}% (±${data.probability_range.confidence_margin}%)
      </div>
    `;

    // Corrected needle rotation mapping (-180deg for 0%, 0deg for 100%)
    const needleDeg = (prob / 100) * 180;
    gaugeNeedle.style.transform = `rotate(${needleDeg}deg)`;

    const targetOffset = 345 - (prob / 100) * 345;
    gaugeActiveArc.style.strokeDashoffset = targetOffset;
    gaugeActiveArc.style.stroke = data.zone_color;

    if (data.cancellation_info) {
      flatDeadlineDate.textContent = data.cancellation_info.flat_penalty_deadline;
      hoursToChartBadge.textContent = `${data.cancellation_info.days_to_travel} Days Left`;
      cancellationAdvice.textContent = data.cancellation_info.refund_advice;
    }

    if (data.factors && data.factors.length > 0) {
      factorsList.innerHTML = data.factors.map(f => `
        <div class="factor-item">
          <div class="factor-name">
            <span>${f.type === "positive" ? "✅" : "⚠️"}</span>
            <div>
              <div>${f.name}</div>
              <div class="factor-detail">${f.detail}</div>
            </div>
          </div>
          <span class="factor-impact-badge ${f.type === "positive" ? "impact-pos" : "impact-neg"}">
            ${f.impact > 0 ? "+" : ""}${f.impact}
          </span>
        </div>
      `).join("");
    }

    if (data.alternatives && data.alternatives.length > 0) {
      document.getElementById("alternativesBox").style.display = "block";
      alternativesList.innerHTML = data.alternatives.map(alt => `
        <div class="alt-card">
          <div class="alt-header">
            <span class="alt-title">${alt.title}</span>
            <span class="alt-badge">${alt.badge}</span>
          </div>
          <p class="alt-desc">${alt.action}</p>
        </div>
      `).join("");
    } else {
      alternativesList.innerHTML = `
        <div class="alt-card">
          <div class="alt-header">
            <span class="alt-title">No Class Switching Needed</span>
            <span class="alt-badge">Clear Path</span>
          </div>
          <p class="alt-desc">Your seat has sufficient clearance momentum. Retain your current booking with peace of mind.</p>
        </div>
      `;
    }

    if (data.trajectory && data.trajectory.length > 0) {
      renderTrajectoryChart(data.trajectory, data.zone_color);
    }

    whatIfWlSlider.value = 0;
    sliderWlVal.textContent = "0 spots";
    whatIfInsightText.textContent = `Baseline prediction: ${prob.toFixed(1)}%. Drag slider to simulate waitlist movement.`;
  }

  // --- 10. TRAJECTORY LINE CHART ---
  function renderTrajectoryChart(trajectory, color) {
    const ctx = document.getElementById("trajectoryChart").getContext("2d");
    const labels = trajectory.map(t => {
      const d = new Date(t.date);
      return `${d.getMonth() + 1}/${d.getDate()}`;
    });
    const values = trajectory.map(t => t.probability);

    if (trajectoryChartInstance) {
      trajectoryChartInstance.destroy();
    }

    const isDark = document.documentElement.getAttribute("data-theme") === "dark";
    const gridColor = isDark ? "rgba(255, 255, 255, 0.06)" : "rgba(0, 0, 0, 0.06)";
    const textColor = isDark ? "#94a3b8" : "#475569";

    trajectoryChartInstance = new Chart(ctx, {
      type: "line",
      data: {
        labels: labels,
        datasets: [{
          label: "Confirmation Probability (%)",
          data: values,
          borderColor: color || "#3b82f6",
          backgroundColor: `${color || "#3b82f6"}18`,
          fill: true,
          tension: 0.35,
          borderWidth: 2.5,
          pointRadius: 4,
          pointHoverRadius: 6,
          pointBackgroundColor: color || "#3b82f6"
        }]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: { display: false },
          tooltip: {
            callbacks: {
              label: (ctx) => `Odds: ${ctx.parsed.y}%`
            }
          }
        },
        scales: {
          x: {
            grid: { color: gridColor },
            ticks: { color: textColor, font: { size: 10 } }
          },
          y: {
            min: 0,
            max: 100,
            grid: { color: gridColor },
            ticks: {
              color: textColor,
              callback: (val) => `${val}%`,
              stepSize: 25,
              font: { size: 10 }
            }
          }
        }
      }
    });
  }

  function updateChartTheme(theme) {
    if (!trajectoryChartInstance) return;
    const isDark = theme === "dark";
    const gridColor = isDark ? "rgba(255, 255, 255, 0.06)" : "rgba(0, 0, 0, 0.06)";
    const textColor = isDark ? "#94a3b8" : "#475569";

    trajectoryChartInstance.options.scales.x.grid.color = gridColor;
    trajectoryChartInstance.options.scales.x.ticks.color = textColor;
    trajectoryChartInstance.options.scales.y.grid.color = gridColor;
    trajectoryChartInstance.options.scales.y.ticks.color = textColor;
    trajectoryChartInstance.update();
  }

  // --- 11. WHAT-IF INTERACTIVE SLIDER ---
  whatIfWlSlider.addEventListener("input", (e) => {
    const val = parseInt(e.target.value, 10);
    sliderWlVal.textContent = `${val > 0 ? "+" : ""}${val} spots`;

    if (!lastPredictionRequest) return;

    clearTimeout(whatIfDebounceTimer);
    whatIfDebounceTimer = setTimeout(async () => {
      try {
        const res = await fetch("/simulate-what-if", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            base_request: lastPredictionRequest,
            wl_adjustment: -val
          })
        });

        if (!res.ok) return;
        const simData = await res.json();

        probValue.textContent = simData.simulated_probability.toFixed(1);
        probValue.style.color = simData.simulated_zone_color;

        // Corrected needle rotation mapping for simulation view
        const needleDeg = -180 + (simData.simulated_probability / 100) * 180;
        gaugeNeedle.style.transform = `rotate(${needleDeg}deg)`;

        const targetOffset = 345 - (simData.simulated_probability / 100) * 345;
        gaugeActiveArc.style.strokeDashoffset = targetOffset;
        gaugeActiveArc.style.stroke = simData.simulated_zone_color;

        whatIfInsightText.innerHTML = `<strong>${simData.insight}</strong>`;
      } catch (e) {
        console.error("What-If simulation error:", e);
      }
    }, 180);
  });

  // --- 12. INSTANT PNR AUDIT FORM ---
  pnrForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    const pnr = document.getElementById("pnrInput").value;
    const wl = parseInt(document.getElementById("pnrWlInput").value, 10);
    const wlType = document.getElementById("pnrWlType").value;
    const tClass = document.getElementById("pnrClass").value;
    const daysLeft = parseInt(document.getElementById("pnrDaysLeft").value, 10);

    const submitBtn = pnrForm.querySelector('button[type="submit"]');
    submitBtn.disabled = true;
    submitBtn.textContent = "Auditing PNR Status...";

    try {
      const res = await fetch("/quick-check", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          pnr: pnr,
          travel_class: tClass,
          waitlist_type: wlType,
          current_wl: wl,
          days_to_go: daysLeft
        })
      });

      if (!res.ok) throw new Error("PNR Audit Failed");
      const data = await res.json();

      pnrResultArea.style.display = "block";
      pnrDisplayNo.textContent = pnr || "TEST-PNR-8091";
      pnrProbVal.textContent = `${data.probability.toFixed(1)}%`;
      pnrProbVal.style.color = data.zone_color;

      pnrZoneBadge.textContent = `● ${data.zone_label}`;
      pnrZoneBadge.style.background = `${data.zone_color}22`;
      pnrZoneBadge.style.color = data.zone_color;

      pnrVerdictText.textContent = data.verdict;

      pnrDeadlines.innerHTML = `
        <div><strong>Flat Clerkage Cancellation Deadline:</strong> ${data.cancellation_info.flat_penalty_deadline}</div>
        <div style="margin-top: 4px; color: var(--text-subtle);">${data.cancellation_info.refund_advice}</div>
      `;
    } catch (err) {
      alert(err.message);
    } finally {
      submitBtn.disabled = false;
      submitBtn.innerHTML = `<span>⚡</span> Run Instant PNR Audit`;
    }
  });

  // --- 13. RESET FORM ---
  resetFormBtn.addEventListener("click", () => {
    predictionForm.reset();
    initDefaultDates();
    lookupRouteDistance();
  });

  // --- BOOTSTRAP ---
  initDefaultDates();
  loadMetadata();
});