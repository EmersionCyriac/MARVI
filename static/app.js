/**
 * Smart MARVI Community Groundwater & Agronomic Advisory Platform (v6.0 - Zero Synthetic)
 *
 * Strictly backed by verified GoI NWDP (CGWB + Rajasthan GWD + Rajasthan SW Rainfall),
 * ECMWF ERA5-Land, NASA POWER, Copernicus GLO-30 DEM, and Google Dynamic World V1 EO.
 * Zero mock arrays, zero synthetic curve shifting, zero hardcoded test accuracy claims.
 */

let mapInstance = null;
let markersLayer = null;
let forecastChart = null;
let wellsData = [];
let forecastsCache = null;
let metricsSummary = null;
let currentForecastData = null;
let currentHorizonMode = "DUAL";
let selectedSimWellId = null;

document.addEventListener("DOMContentLoaded", () => {
    initTabs();
    initMap();
    loadMetricsAndWells();
    initSimulator();
    initGuard();

    const urlParams = new URLSearchParams(window.location.search);
    const targetTab = urlParams.get("tab");
    if (targetTab) {
        const tabBtn = document.querySelector(`[data-tab="tab-${targetTab}"]`) || document.querySelector(`[data-tab="${targetTab}"]`);
        if (tabBtn) tabBtn.click();
    } else if (window.location.hash) {
        const hashTab = document.querySelector(`[data-tab="${window.location.hash.slice(1)}"]`);
        if (hashTab) hashTab.click();
    }

    if (urlParams.get("drawer") === "math") {
        const d = document.getElementById("math-validation-drawer");
        if (d) d.style.display = "block";
    }
    if (urlParams.get("modal") === "ourwater") {
        openOurWaterModal();
    }
    const simDepthParam = urlParams.get("depth");
    if (simDepthParam) {
        const depthSlider = document.getElementById("sim-depth");
        if (depthSlider) {
            depthSlider.value = parseFloat(simDepthParam);
            depthSlider.dispatchEvent(new Event("input"));
        }
    }

    const fcSelect = document.getElementById("forecast-well-select");
    if (fcSelect) {
        fcSelect.addEventListener("change", (e) => {
            if (e.target.value) loadForecast(e.target.value);
        });
    }
});

// -----------------------------------------------------------------------------
// TAB NAVIGATION
// -----------------------------------------------------------------------------
function initTabs() {
    const tabs = document.querySelectorAll(".tab-btn");
    tabs.forEach(tab => {
        tab.addEventListener("click", () => {
            tabs.forEach(t => t.classList.remove("active"));
            document.querySelectorAll(".tab-pane").forEach(p => p.classList.remove("active"));

            tab.classList.add("active");
            const targetPane = document.getElementById(tab.dataset.tab);
            if (targetPane) targetPane.classList.add("active");

            if (tab.dataset.tab === "tab-map" && mapInstance) {
                setTimeout(() => mapInstance.invalidateSize(), 100);
            }
        });
    });
}

// -----------------------------------------------------------------------------
// 1. LEAFLET GIS MAP & WATERSHED TELEMETRY LOADER
// -----------------------------------------------------------------------------
function initMap() {
    try {
        if (typeof L === "undefined") {
            console.warn("Leaflet library not loaded yet");
            return;
        }
        // Centered squarely on Dharta / Bhinder / Vallabhnagar Watershed (lon 74.06E, lat 24.60N)
        mapInstance = L.map("map", {
            center: [24.60, 74.06],
            zoom: 11,
            zoomControl: true
        });

        const esriStreetLayer = L.tileLayer("https://server.arcgisonline.com/ArcGIS/rest/services/World_Street_Map/MapServer/tile/{z}/{y}/{x}", {
            attribution: "Tiles &copy; Esri &mdash; Street Map",
            maxZoom: 19
        }).addTo(mapInstance);

        const esriTopoLayer = L.tileLayer("https://server.arcgisonline.com/ArcGIS/rest/services/World_Topo_Map/MapServer/tile/{z}/{y}/{x}", {
            attribution: "Tiles &copy; Esri &mdash; Topographic",
            maxZoom: 19
        });

        const satelliteLayer = L.tileLayer("https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}", {
            attribution: "Tiles &copy; Esri &mdash; Aerial Imagery",
            maxZoom: 19
        });

        const osmLayer = L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
            subdomains: ["a", "b", "c"],
            attribution: "&copy; OpenStreetMap contributors",
            maxZoom: 19
        });

        [esriStreetLayer, esriTopoLayer, satelliteLayer, osmLayer].forEach(layer => {
            layer.on("tileerror", function(error, tile) {
                if (tile && !tile._retryCount) {
                    tile._retryCount = 1;
                    setTimeout(() => {
                        tile.src = tile.src.split("?")[0] + "?r=" + Date.now();
                    }, 350);
                }
            });
        });

        L.control.layers({
            "Street Map (Default)": esriStreetLayer,
            "Topographic Terrain": esriTopoLayer,
            "Satellite Aerial View": satelliteLayer,
            "OpenStreetMap": osmLayer
        }).addTo(mapInstance);

        L.control.scale({ imperial: false }).addTo(mapInstance);
        markersLayer = L.layerGroup().addTo(mapInstance);

        setTimeout(() => { if (mapInstance) mapInstance.invalidateSize(); }, 150);
        setTimeout(() => { if (mapInstance) mapInstance.invalidateSize(); }, 600);
    } catch (e) {
        console.error("Error initializing Leaflet map:", e);
    }
}

async function fetchJsonStrict(url) {
    const res = await fetch(url);
    const contentType = res.headers.get("content-type") || "";
    if (!res.ok || !contentType.includes("application/json")) {
        throw new Error(`Non-JSON response from ${url}: ${res.status}`);
    }
    return await res.json();
}

async function loadMetricsAndWells() {
    try {
        const json = await fetchJsonStrict(`/api/wells?_t=${Date.now()}`);
        if (json && Array.isArray(json.wells) && json.wells.length > 0) {
            wellsData = json.wells;
            metricsSummary = json.metrics_summary || null;
        }
    } catch (err) {
        console.warn("API /api/wells unavailable, falling back to verified static NWDP JSON:", err.message);
        try {
            const fallback = await fetchJsonStrict(`/static/data/marvi_wells_real.json?_t=${Date.now()}`);
            wellsData = fallback.wells || [];
        } catch (err2) {
            console.error("Failed loading verified station dataset:", err2);
            return;
        }
    }

    try {
        const m = await fetchJsonStrict(`/api/metrics?_t=${Date.now()}`);
        metricsSummary = {
            r2_60d: m.r2_60d,
            rmse_60d_m: m.rmse_60d_m,
            mae_60d_m: m.mae_60d_m,
            r2_90d: m.r2_90d,
            rmse_90d_m: m.rmse_90d_m,
            mae_90d_m: m.mae_90d_m,
            rabi_dw_r2: m.rabi_dugwell_benchmark ? m.rabi_dugwell_benchmark.r2 : null,
            cgwb_30yr_r2: m.cgwb_30yr_rabi_60d_benchmark ? m.cgwb_30yr_rabi_60d_benchmark.r2 : null
        };
    } catch (_) {
        // Optional metrics endpoint offline
    }

    updateKpiCards(wellsData);
    renderMapMarkers(wellsData);
    renderFleetTable(wellsData);
    populateDropdowns(wellsData);

    if (wellsData.length > 0) {
        loadForecast(wellsData[0].well_id);
        const firstGuard = document.getElementById("guard-well");
        const depthInput = document.getElementById("guard-depth");
        if (firstGuard && depthInput) {
            const w0 = wellsData.find(w => w.well_id === firstGuard.value) || wellsData[0];
            depthInput.value = w0.current_depth_m;
        }
    }
}

function updateKpiCards(wells) {
    if (!wells || wells.length === 0) return;

    const totalWells = wells.length;
    const greenCount = wells.filter(w => w.status === "GREEN").length;
    const amberCount = wells.filter(w => w.status === "AMBER").length;
    const redCount = wells.filter(w => w.status === "RED").length;

    const depths = wells.map(w => w.current_depth_m);
    const meanDepth = (depths.reduce((a, b) => a + b, 0) / totalWells).toFixed(1);
    const minDepth = Math.min(...depths).toFixed(1);
    const maxDepth = Math.max(...depths).toFixed(1);

    const piezometers = wells.filter(w => w.well_type === "PZ").length;
    const dugWells = totalWells - piezometers;

    const kpiTotal = document.getElementById("kpi-total-stations");
    if (kpiTotal) kpiTotal.innerText = `${totalWells} Stations`;

    const tableTitle = document.getElementById("map-stations-title");
    if (tableTitle) tableTitle.innerText = `Monitored Well Network Status (${totalWells} Verified GoI NWDP Stations)`;

    const kpiTypes = document.getElementById("kpi-station-types");
    if (kpiTypes) kpiTypes.innerText = `${dugWells} Open Dug Wells + ${piezometers} 6-Hourly DWLR PZ`;

    const kpiMean = document.getElementById("kpi-mean-depth");
    if (kpiMean) kpiMean.innerText = `${meanDepth} m bgl`;

    const kpiRange = document.getElementById("kpi-depth-range");
    if (kpiRange) kpiRange.innerText = `Observed ${minDepth}m to ${maxDepth}m bgl`;

    const kpiDist = document.getElementById("kpi-security-dist");
    if (kpiDist) {
        kpiDist.innerHTML = `
            <span class="chip chip-green"><span class="chip-dot"></span> ${greenCount} Safe</span>
            <span class="chip chip-amber"><span class="chip-dot"></span> ${amberCount} Alert</span>
            <span class="chip chip-red"><span class="chip-dot"></span> ${redCount} Stress</span>
        `;
    }

    const distBar = document.getElementById("kpi-dist-bar");
    if (distBar && totalWells > 0) {
        distBar.innerHTML = `
            <div class="dist-bar-green" style="width: ${(greenCount / totalWells) * 100}%;"></div>
            <div class="dist-bar-amber" style="width: ${(amberCount / totalWells) * 100}%;"></div>
            <div class="dist-bar-red" style="width: ${(redCount / totalWells) * 100}%;"></div>
        `;
    }

    const modelBadge = document.getElementById("fc-model-badge");
    if (modelBadge && metricsSummary && metricsSummary.r2_60d !== undefined) {
        modelBadge.innerText = `Model: LSTM + Ridge + GBR (Unseen 60d R² = ${Number(metricsSummary.r2_60d).toFixed(3)} | 90d R² = ${Number(metricsSummary.r2_90d).toFixed(3)})`;
    }
}

function renderMapMarkers(wells) {
    if (typeof L === "undefined" || !markersLayer) return;
    markersLayer.clearLayers();

    wells.forEach(well => {
        const statusClass = well.status === "GREEN" ? "pin-green" : (well.status === "AMBER" ? "pin-amber" : "pin-red");
        const iconHtml = `
            <div class="custom-pin ${statusClass}">
                <div class="pulse-ring"></div>
                <div class="pin-core"></div>
            </div>
        `;
        const customIcon = L.divIcon({
            className: "custom-leaflet-icon",
            html: iconHtml,
            iconSize: [22, 22],
            iconAnchor: [11, 11],
            popupAnchor: [0, -11]
        });

        const eoStr = (well.elev_m != null && well.dw_crops_pct != null)
            ? `<div class="popup-row"><span>Terrain / Crop Cover:</span><span>${well.elev_m}m ASL &bull; ${well.dw_crops_pct}% Crops</span></div>`
            : "";

        const popupHtml = `
            <div class="well-popup">
                <div class="popup-header">
                    <div class="popup-title">${well.name}</div>
                    <div class="popup-village">${well.village} &bull; ${well.well_id} (${well.well_type})</div>
                </div>
                <div class="popup-row">
                    <span>Observed Depth (${well.latest_obs_date}):</span>
                    <strong>${well.current_depth_m} m bgl</strong>
                </div>
                <div class="popup-row">
                    <span>90d AI Predicted Depth:</span>
                    <strong>${well.pred_90d_depth_m} m (Col: ${well.water_column_90d_m} m)</strong>
                </div>
                <div class="popup-row">
                    <span>Total Depth / Volume:</span>
                    <span>${well.total_depth_m} m &bull; ${Number(well.stored_litres).toLocaleString()} L</span>
                </div>
                ${eoStr}
                <div class="popup-row">
                    <span>Aquifer Status:</span>
                    <span class="status-badge status-${well.status.toLowerCase()}">${well.status}</span>
                </div>
                <div class="popup-row">
                    <span>Recommended Crop:</span>
                    <span style="font-weight:600; color:#1e40af;">${well.recommended_crop}</span>
                </div>
                <div style="display:flex; gap:6px; margin-top:8px;">
                    <button class="popup-btn" style="flex:1;" onclick="selectWellForForecast('${well.well_id}')">AI Forecast</button>
                    <button class="popup-btn" style="flex:1; background:#0d9488;" onclick="selectWellForSimulator('${well.well_id}')">Simulate Sowing</button>
                </div>
            </div>
        `;

        const marker = L.marker([well.lat, well.lon], { icon: customIcon }).bindPopup(popupHtml);
        markersLayer.addLayer(marker);
    });

    if (mapInstance && wells.length > 0) {
        const bounds = L.latLngBounds(wells.map(w => [w.lat, w.lon]));
        mapInstance.fitBounds(bounds, { padding: [36, 36] });
    }
}

function renderFleetTable(wells) {
    const tableBody = document.getElementById("fleet-table-body");
    if (!tableBody) return;
    tableBody.innerHTML = "";

    wells.forEach(well => {
        const tr = document.createElement("tr");
        tr.innerHTML = `
            <td class="col-well-id desktop-only"><strong>${well.well_id}</strong></td>
            <td class="col-station">
                <div class="table-station-name">${well.name}</div>
                <div class="table-sub-text mobile-only">${well.well_id} &bull; ${well.village}</div>
            </td>
            <td class="col-village desktop-only">${well.village}</td>
            <td class="col-depth">
                <div class="table-depth-main">${well.current_depth_m}m <span style="font-size:0.72rem;color:#64748b;">(${well.latest_obs_date})</span></div>
                <div class="table-sub-text mobile-only">of ${well.total_depth_m}m</div>
            </td>
            <td class="col-total desktop-only">${well.total_depth_m} m</td>
            <td class="col-status">
                <span class="status-badge status-${well.status.toLowerCase()}">${well.status}</span>
                <div class="table-sub-crop mobile-only">${well.recommended_crop}</div>
            </td>
            <td class="col-crop desktop-only">${well.recommended_crop}</td>
            <td class="col-action">
                <button class="btn btn-outline btn-inspect" onclick="selectWellForForecast('${well.well_id}')"><span class="desktop-only">Inspect</span><span class="mobile-only">View</span></button>
            </td>
        `;
        tableBody.appendChild(tr);
    });
}

let forecastStationFilter = "ALL";

window.filterForecastStations = function(kind) {
    forecastStationFilter = kind;
    const btns = { ALL: "btn-fc-filter-all", PZ: "btn-fc-filter-pz", DW: "btn-fc-filter-dw" };
    Object.entries(btns).forEach(([k, id]) => {
        const b = document.getElementById(id);
        if (b) b.className = k === kind ? "btn" : "btn btn-outline";
    });
    populateDropdowns(wellsData);
    const fcSelect = document.getElementById("forecast-well-select");
    if (fcSelect && fcSelect.value) loadForecast(fcSelect.value);
};

function populateDropdowns(wells) {
    if (!wells || wells.length === 0) return;

    const fcSelect = document.getElementById("forecast-well-select");
    if (fcSelect) {
        const curVal = fcSelect.value;
        const filtered = forecastStationFilter === "ALL" ? wells : wells.filter(w => w.well_type === forecastStationFilter);
        fcSelect.innerHTML = "";
        filtered.forEach(w => {
            const opt = document.createElement("option");
            opt.value = w.well_id;
            const cadence = w.well_type === "PZ" ? "6-Hrly" : "Bi-Annual";
            opt.textContent = `${w.well_id} - ${w.name} (${cadence}, ${w.status})`;
            fcSelect.appendChild(opt);
        });
        if (filtered.length > 0) {
            fcSelect.value = filtered.some(w => w.well_id === curVal) ? curVal : filtered[0].well_id;
        }
    }

    const simSelect = document.getElementById("sim-well-select");
    if (simSelect) {
        simSelect.innerHTML = '<option value="">-- Choose Monitored Station --</option>';
        wells.forEach(w => {
            const opt = document.createElement("option");
            opt.value = w.well_id;
            opt.textContent = `${w.well_id} - ${w.name} (${w.current_depth_m}m @ ${w.latest_obs_date})`;
            simSelect.appendChild(opt);
        });
    }

    const guardSelect = document.getElementById("guard-well");
    if (guardSelect) {
        const prev = guardSelect.value;
        guardSelect.innerHTML = "";
        wells.forEach(w => {
            const opt = document.createElement("option");
            opt.value = w.well_id;
            opt.textContent = `${w.well_id} - ${w.name} (${w.village} - ${w.total_depth_m}m total)`;
            guardSelect.appendChild(opt);
        });
        if (wells.some(w => w.well_id === prev)) guardSelect.value = prev;
    }
}

// -----------------------------------------------------------------------------
// 2. DUAL-HORIZON AI FORECASTER (CHART.JS)
// -----------------------------------------------------------------------------
let _fcRequestSeq = 0;

async function loadForecast(wellId) {
    if (!wellId) {
        const fcSelect = document.getElementById("forecast-well-select");
        wellId = (fcSelect && fcSelect.value) ? fcSelect.value : (wellsData[0] ? wellsData[0].well_id : "RJGW_7948");
    }
    const fcSelect = document.getElementById("forecast-well-select");
    if (fcSelect && fcSelect.value !== wellId) fcSelect.value = wellId;

    const reqId = ++_fcRequestSeq;
    try {
        const serverData = await fetchJsonStrict(`/api/forecast?well_id=${encodeURIComponent(wellId)}&_t=${Date.now()}`);
        if (reqId !== _fcRequestSeq) return;
        if (serverData && serverData.dates && serverData.pred_60d) {
            applyForecastToUI(serverData);
            return;
        }
    } catch (err) {
        console.warn("Falling back to static verified forecast JSON:", err.message);
    }

    try {
        if (!forecastsCache) {
            forecastsCache = await fetchJsonStrict(`/static/data/marvi_real_forecasts.json?_t=${Date.now()}`);
        }
        if (reqId !== _fcRequestSeq) return;
        const entry = forecastsCache[wellId];
        if (entry) applyForecastToUI(entry);
    } catch (err2) {
        console.error("Unable to load forecast dataset:", err2);
    }
}

function applyForecastToUI(data) {
    const metaEl = document.getElementById("forecast-well-meta");
    if (metaEl) {
        const cadenceLabel = data.kind === "DW" ? "Bi-Annual Dug Well" : "6-Hourly DWLR";
        metaEl.innerHTML = `
            <div><strong>${data.village}</strong> &bull; ${cadenceLabel}</div>
            <div>Latest Obs (${data.latest_obs_date || "--"}): <strong>${data.current_depth_m}m bgl</strong> / Total: ${data.total_depth_m}m</div>
            <span class="status-badge status-${data.status.toLowerCase()}">${data.status}</span>
        `;
    }

    const isDW = data.kind === "DW";
    const pred60 = data.latest_pred_60d;
    const true60 = data.latest_true_60d;
    const pred90 = data.latest_pred_90d;
    const true90 = data.latest_true_90d;

    const noteEl = document.getElementById("forecast-station-note");
    if (noteEl) {
        if (isDW) {
            noteEl.className = "alert-box alert-info";
            noteEl.innerHTML = `<strong>Bi-Annual Open Dug Well (Strictly 60d &amp; 90d Forecasts Shown):</strong> Rajasthan GWD logs these wells in Nov &amp; May only (no Jan/Feb actual measurements exist). Displaying verified <strong>Observed Post-Monsoon (Nov)</strong> alongside AI <strong>60-Day (Jan)</strong> &amp; <strong>90-Day (Feb)</strong> flowering projections with calibrated 80% confidence bands.`;
        } else {
            noteEl.className = "alert-box alert-green";
            noteEl.innerHTML = `<strong>Automated 6-Hourly DWLR Piezometer:</strong> Continuous weekly median telemetry trained with zero test leakage (14-week purge embargo before unseen 2025&ndash;2026 verification). Shaded ribbon shows the station-calibrated <strong>80% Confidence Band (P10&ndash;P90)</strong>.`;
        }
    }

    const b60 = document.getElementById("btn-horizon-60d");
    const b90 = document.getElementById("btn-horizon-90d");
    const bDual = document.getElementById("btn-horizon-dual");
    if (b60) b60.innerText = "60-Day Horizon";
    if (b90) b90.innerText = "90-Day Horizon";
    if (bDual) bDual.innerText = "Dual View (Comparison)";

    const kpi60Label = document.getElementById("kpi-60d-label");
    if (kpi60Label) kpi60Label.innerText = isDW ? "60-Day Horizon Forecast (Jan Gate)" : `60-Day Forward Forecast (From ${data.latest_obs_date || "Latest"})`;
    const kpi90Label = document.getElementById("kpi-90d-label");
    if (kpi90Label) kpi90Label.innerText = isDW ? "90-Day Horizon Forecast (Flowering Gate)" : `90-Day Forward Forecast (From ${data.latest_obs_date || "Latest"})`;

    const kpiPred60 = document.getElementById("kpi-60d-pred");
    if (kpiPred60) kpiPred60.innerText = `${pred60} m`;
    const kpi60TruthLbl = document.getElementById("kpi-60d-truth-label");
    if (kpi60TruthLbl) kpi60TruthLbl.innerText = isDW ? "GWD Cadence" : `Verified (${data.latest_verified_date_60d || "Latest"})`;
    const kpiTrue60 = document.getElementById("kpi-60d-true");
    if (kpiTrue60) {
        const vp60 = data.latest_verified_pred_60d != null ? data.latest_verified_pred_60d : pred60;
        kpiTrue60.innerText = (true60 != null) ? `${true60} m vs AI ${vp60} m` : "Nov/May only (No Jan obs)";
    }
    const kpiDiff60 = document.getElementById("kpi-60d-diff");
    if (kpiDiff60) {
        const vp60 = data.latest_verified_pred_60d != null ? data.latest_verified_pred_60d : pred60;
        kpiDiff60.innerText = (true60 != null) ? `Δ ${Math.abs(vp60 - true60).toFixed(2)} m` : "CGWB 30-Yr 60d Prior";
    }
    const kpiR2_60 = document.getElementById("kpi-60d-r2");
    if (kpiR2_60) {
        const r2v = data.model_r2_60d_pooled != null ? data.model_r2_60d_pooled : data.r2_60d;
        kpiR2_60.innerText = isDW ? `CGWB R² = ${data.r2_60d}` : `Pooled Test R² = ${r2v}`;
    }

    const kpiPred90 = document.getElementById("kpi-90d-pred");
    if (kpiPred90) kpiPred90.innerText = `${pred90} m`;
    const kpi90TruthLbl = document.getElementById("kpi-90d-truth-label");
    if (kpi90TruthLbl) kpi90TruthLbl.innerText = isDW ? "GWD Cadence" : `Verified (${data.latest_verified_date_90d || "Latest"})`;
    const kpiTrue90 = document.getElementById("kpi-90d-true");
    if (kpiTrue90) {
        const vp90 = data.latest_verified_pred_90d != null ? data.latest_verified_pred_90d : pred90;
        kpiTrue90.innerText = (true90 != null) ? `${true90} m vs AI ${vp90} m` : "Nov/May only (No Feb obs)";
    }
    const kpiDiff90 = document.getElementById("kpi-90d-diff");
    if (kpiDiff90) {
        if (isDW) {
            kpiDiff90.innerText = "60d/90d Flowering Model";
        } else {
            const vp90 = data.latest_verified_pred_90d != null ? data.latest_verified_pred_90d : pred90;
            kpiDiff90.innerText = (true90 != null) ? `Δ ${Math.abs(vp90 - true90).toFixed(2)} m` : "Awaiting +90d Truth";
        }
    }
    const kpiR2_90 = document.getElementById("kpi-90d-r2");
    if (kpiR2_90) {
        const r2v90 = data.model_r2_90d_pooled != null ? data.model_r2_90d_pooled : data.r2_90d;
        kpiR2_90.innerText = isDW ? `92-Village Rabi R² = ${data.r2_90d}` : `Pooled Test R² = ${r2v90}`;
    }

    currentForecastData = data;
    renderForecastChart(data);
}

window.setHorizonMode = function(mode) {
    currentHorizonMode = mode;
    const btnDual = document.getElementById("btn-horizon-dual");
    const btn60 = document.getElementById("btn-horizon-60d");
    const btn90 = document.getElementById("btn-horizon-90d");

    [btnDual, btn60, btn90].forEach(b => {
        if (b) {
            b.className = "btn btn-outline";
            b.style.background = "white";
            b.style.color = "var(--text)";
        }
    });

    const activeBtn = mode === "DUAL" ? btnDual : (mode === "60D" ? btn60 : btn90);
    if (activeBtn) {
        activeBtn.className = "btn";
        activeBtn.style.background = "var(--primary)";
        activeBtn.style.color = "white";
    }

    if (currentForecastData) renderForecastChart(currentForecastData);
};

function _computePairedMaeStr(preds, trues) {
    let sumErr = 0, n = 0;
    for (let i = 0; i < Math.min(preds.length, trues.length); i++) {
        if (preds[i] != null && trues[i] != null) {
            sumErr += Math.abs(preds[i] - trues[i]);
            n++;
        }
    }
    return n > 0 ? `Mean Abs Error: ${(sumErr / n).toFixed(2)} m (n=${n})` : "Verified Forward Trajectory";
}

function _makeBandPair(lowArr, highArr, fillColor, label) {
    if (!lowArr || !highArr || lowArr.length === 0) return [];
    return [
        {
            label: `_upper_${label}`,
            data: highArr,
            borderColor: "transparent",
            backgroundColor: "transparent",
            pointRadius: 0,
            pointHoverRadius: 0,
            borderWidth: 0,
            tension: 0.2,
            isBand: true
        },
        {
            label: label,
            data: lowArr,
            borderColor: "transparent",
            backgroundColor: fillColor,
            fill: "-1",
            pointRadius: 0,
            pointHoverRadius: 0,
            borderWidth: 0,
            tension: 0.2,
            isBand: true
        }
    ];
}

window._redrawForecast = function() {
    if (currentForecastData) renderForecastChart(currentForecastData);
};

function renderForecastChart(data) {
    const canvas = document.getElementById("forecastCanvas");
    if (!canvas || typeof Chart === "undefined") return;
    const ctx = canvas.getContext("2d");
    if (forecastChart) forecastChart.destroy();

    const chkBand = document.getElementById("chk-show-band");
    const showBand = chkBand ? chkBand.checked : true;
    const isDW = data.kind === "DW";
    let datasets = [];
    let chartTitle = "";

    if (isDW) {
        if (currentHorizonMode === "60D") {
            chartTitle = `60-Day Horizon Projection (${data.well_name}) • Observed Nov Baseline vs AI Jan Forecast`;
            if (showBand) {
                datasets.push(..._makeBandPair(data.pred_60d_low, data.pred_60d_high, "rgba(37, 99, 235, 0.13)", "80% Forecast Confidence Cone (P10–P90)"));
            }
            datasets.push(
                {
                    label: "Observed Post-Monsoon Nov Depth (GWD)",
                    data: data.observed_current,
                    borderColor: "#0f172a",
                    backgroundColor: "#0f172a",
                    borderWidth: 2.2,
                    pointRadius: 4,
                    tension: 0.1
                },
                {
                    label: `60-Day AI Forecast (${data.well_id})`,
                    data: data.pred_60d,
                    borderColor: "#2563eb",
                    borderDash: [5, 5],
                    borderWidth: 2.5,
                    pointRadius: 4,
                    tension: 0.2
                }
            );
        } else if (currentHorizonMode === "90D") {
            chartTitle = `90-Day Horizon Projection (${data.well_name}) • Observed Nov Baseline vs AI Feb Flowering Forecast`;
            if (showBand) {
                datasets.push(..._makeBandPair(data.pred_90d_low, data.pred_90d_high, "rgba(124, 58, 237, 0.14)", "80% Forecast Confidence Cone (P10–P90)"));
            }
            datasets.push(
                {
                    label: "Observed Post-Monsoon Nov Depth (GWD)",
                    data: data.observed_current,
                    borderColor: "#0f172a",
                    backgroundColor: "#0f172a",
                    borderWidth: 2.2,
                    pointRadius: 4,
                    tension: 0.1
                },
                {
                    label: `90-Day AI Forecast (${data.well_id})`,
                    data: data.pred_90d,
                    borderColor: "#7c3aed",
                    borderDash: [5, 5],
                    borderWidth: 2.5,
                    pointRadius: 4,
                    tension: 0.2
                }
            );
        } else {
            chartTitle = `Dual Horizon Projection (60d & 90d from Nov Observations, ${data.well_name})`;
            if (showBand) {
                datasets.push(..._makeBandPair(data.pred_90d_low, data.pred_90d_high, "rgba(124, 58, 237, 0.11)", "80% 90d Confidence Cone (P10–P90)"));
            }
            datasets.push(
                {
                    label: "Observed Post-Monsoon Nov Depth (GWD)",
                    data: data.observed_current,
                    borderColor: "#0f172a",
                    backgroundColor: "#0f172a",
                    borderWidth: 2.2,
                    pointRadius: 3.5,
                    tension: 0.1
                },
                {
                    label: `60-Day AI Forecast (${data.well_id})`,
                    data: data.pred_60d,
                    borderColor: "#2563eb",
                    borderDash: [5, 5],
                    borderWidth: 2.4,
                    pointRadius: 3.5,
                    tension: 0.2
                },
                {
                    label: `90-Day AI Forecast (${data.well_id})`,
                    data: data.pred_90d,
                    borderColor: "#7c3aed",
                    borderWidth: 2.4,
                    pointRadius: 3.5,
                    tension: 0.2
                }
            );
        }
    } else {
        if (currentHorizonMode === "60D") {
            const mae60 = _computePairedMaeStr(data.pred_60d, data.true_60d);
            chartTitle = `60-Day Horizon Mode (${data.well_name}) • ${mae60}`;
            if (showBand) {
                datasets.push(..._makeBandPair(data.pred_60d_low, data.pred_60d_high, "rgba(37, 99, 235, 0.13)", "80% Forecast Confidence Cone (P10–P90)"));
            }
            datasets.push(
                {
                    label: `Actual 60-Day Depth (${data.well_name})`,
                    data: data.true_60d,
                    borderColor: "#0f172a",
                    backgroundColor: "#0f172a",
                    borderWidth: 2.4,
                    pointRadius: 3.5,
                    tension: 0.1
                },
                {
                    label: `60-Day AI Forecast (${data.well_id})`,
                    data: data.pred_60d,
                    borderColor: "#2563eb",
                    borderWidth: 2.5,
                    borderDash: [5, 5],
                    pointRadius: 3.5,
                    tension: 0.2
                }
            );
        } else if (currentHorizonMode === "90D") {
            const mae90 = _computePairedMaeStr(data.pred_90d, data.true_90d);
            chartTitle = `90-Day Horizon Mode (${data.well_name}) • ${mae90}`;
            if (showBand) {
                datasets.push(..._makeBandPair(data.pred_90d_low, data.pred_90d_high, "rgba(124, 58, 237, 0.14)", "80% Forecast Confidence Cone (P10–P90)"));
            }
            datasets.push(
                {
                    label: `Actual 90-Day Depth (${data.well_name})`,
                    data: data.true_90d,
                    borderColor: "#0f172a",
                    backgroundColor: "#0f172a",
                    borderWidth: 2.4,
                    pointRadius: 3.5,
                    tension: 0.1
                },
                {
                    label: `90-Day AI Forecast (${data.well_id})`,
                    data: data.pred_90d,
                    borderColor: "#7c3aed",
                    borderWidth: 2.5,
                    borderDash: [5, 5],
                    pointRadius: 3.5,
                    tension: 0.2
                }
            );
        } else {
            const mae60 = _computePairedMaeStr(data.pred_60d, data.true_60d);
            const mae90 = _computePairedMaeStr(data.pred_90d, data.true_90d);
            chartTitle = `Dual Horizon Comparison (${data.well_name}) • 60d ${mae60} | 90d ${mae90}`;
            if (showBand) {
                datasets.push(..._makeBandPair(data.pred_90d_low, data.pred_90d_high, "rgba(124, 58, 237, 0.10)", "80% 90d Confidence Cone (P10–P90)"));
            }
            datasets.push(
                {
                    label: `Actual 60-Day Depth (${data.well_name})`,
                    data: data.true_60d,
                    borderColor: "#0f172a",
                    backgroundColor: "#0f172a",
                    borderWidth: 2.2,
                    pointRadius: 3,
                    tension: 0.1
                },
                {
                    label: `60-Day AI Forecast (${data.well_id})`,
                    data: data.pred_60d,
                    borderColor: "#2563eb",
                    borderWidth: 2.5,
                    borderDash: [5, 5],
                    pointRadius: 3,
                    tension: 0.2
                },
                {
                    label: `Actual 90-Day Depth (${data.well_name})`,
                    data: data.true_90d,
                    borderColor: "#475569",
                    borderWidth: 1.8,
                    borderDash: [2, 2],
                    pointRadius: 2,
                    tension: 0.1
                },
                {
                    label: `90-Day AI Forecast (${data.well_id})`,
                    data: data.pred_90d,
                    borderColor: "#7c3aed",
                    borderWidth: 2.2,
                    pointRadius: 2.5,
                    tension: 0.2
                }
            );
        }
    }

    const isMobile = typeof window !== "undefined" && window.innerWidth <= 640;

    forecastChart = new Chart(ctx, {
        type: "line",
        data: {
            labels: data.dates,
            datasets: datasets.map(ds => ({
                ...ds,
                pointRadius: ds.isBand ? 0 : (isMobile ? Math.max(1.5, (ds.pointRadius || 3) - 1.2) : ds.pointRadius),
                borderWidth: ds.isBand ? 0 : (isMobile ? Math.max(1.5, (ds.borderWidth || 2) - 0.4) : ds.borderWidth)
            }))
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                y: {
                    reverse: true,
                    title: {
                        display: true,
                        text: isMobile ? "Depth (m bgl - Inverted)" : "Depth to Water Table (meters bgl - Inverted Axis)",
                        font: { weight: "bold", size: isMobile ? 10 : 12 }
                    },
                    ticks: { font: { size: isMobile ? 10 : 11 } },
                    grid: { color: "#e2e8f0" }
                },
                x: {
                    title: {
                        display: true,
                        text: isDW ? "Rabi Sowing Anchor Date (Nov)" : (isMobile ? "Forecast Issue Date (Weekly)" : "Forecast Issue Date (Weekly Sunday DWLR; trailing points await future realization)"),
                        font: { weight: "bold", size: isMobile ? 10 : 11.5 }
                    },
                    ticks: { maxRotation: isMobile ? 45 : 0, font: { size: isMobile ? 9 : 11 } },
                    grid: { color: "#f8fafc" }
                }
            },
            plugins: {
                title: {
                    display: true,
                    text: chartTitle,
                    font: { size: isMobile ? 11 : 13, weight: "bold" },
                    color: "#1e3a8a"
                },
                legend: {
                    position: "top",
                    labels: {
                        boxWidth: isMobile ? 12 : 28,
                        padding: isMobile ? 6 : 10,
                        font: { size: isMobile ? 10 : 11 },
                        filter: (item) => !item.text.startsWith("_upper_")
                    }
                },
                tooltip: {
                    filter: (item) => !item.dataset.label.startsWith("_upper_"),
                    callbacks: {
                        label: (context) => {
                            if (context.dataset.isBand && context.datasetIndex > 0) {
                                const upperDs = context.chart.data.datasets[context.datasetIndex - 1];
                                const hiVal = upperDs && upperDs.data ? upperDs.data[context.dataIndex] : null;
                                if (hiVal != null && context.raw != null) {
                                    return `${context.dataset.label}: ${context.raw} – ${hiVal} m bgl`;
                                }
                            }
                            return context.raw == null ? `${context.dataset.label}: Awaiting Future Observation` : `${context.dataset.label}: ${context.raw} m bgl`;
                        }
                    }
                }
            }
        }
    });
}

window.selectWellForForecast = function(wellId) {
    if (forecastStationFilter !== "ALL") {
        filterForecastStations("ALL");
    }
    const fcSelect = document.getElementById("forecast-well-select");
    if (fcSelect) fcSelect.value = wellId;
    const tabForecast = document.querySelector('[data-tab="tab-forecast"]');
    if (tabForecast) tabForecast.click();
    loadForecast(wellId);
};

window.selectWellForSimulator = function(wellId) {
    const tabSim = document.querySelector('[data-tab="tab-simulator"]');
    if (tabSim) tabSim.click();
    const simSelect = document.getElementById("sim-well-select");
    if (simSelect) {
        simSelect.value = wellId;
        const well = wellsData.find(w => w.well_id === wellId);
        if (well) loadWellIntoSimulator(well);
    }
};

// -----------------------------------------------------------------------------
// 3. AGRONOMIC SIMULATOR (SERVER-AUTHORITATIVE FROM REAL MODEL COEFFICIENTS)
// -----------------------------------------------------------------------------
function initSimulator() {
    const depthSlider = document.getElementById("sim-depth");
    const diamSlider = document.getElementById("sim-diam");
    const totalSlider = document.getElementById("sim-total");
    const areaSlider = document.getElementById("sim-area");
    const simSelect = document.getElementById("sim-well-select");

    if (!depthSlider || !diamSlider || !totalSlider || !areaSlider) return;

    const updateSim = async () => {
        const depth = parseFloat(depthSlider.value);
        const diam = parseFloat(diamSlider.value);
        const total = parseFloat(totalSlider.value);
        const area = parseFloat(areaSlider.value);

        const valDepth = document.getElementById("val-depth");
        if (valDepth) valDepth.innerText = `${depth.toFixed(1)} m`;
        const valDiam = document.getElementById("val-diam");
        if (valDiam) valDiam.innerText = `${diam.toFixed(1)} m`;
        const valTotal = document.getElementById("val-total");
        if (valTotal) valTotal.innerText = `${total.toFixed(1)} m`;
        const valArea = document.getElementById("val-area");
        if (valArea) valArea.innerText = `${area.toFixed(1)} ha (${(area * 4).toFixed(0)} Bighas)`;

        const diagDepth = document.getElementById("diagram-water-depth");
        if (diagDepth) diagDepth.innerText = `${depth.toFixed(1)}m bgl`;
        const diagTotal = document.getElementById("diagram-total-depth");
        if (diagTotal) diagTotal.innerText = `${total.toFixed(1)}m`;

        try {
            const data = await fetch("/api/advisory", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    well_id: selectedSimWellId,
                    depth_m: depth,
                    diameter_m: diam,
                    total_depth_m: total,
                    area_ha: area
                })
            }).then(r => {
                if (!r.ok) throw new Error(`HTTP ${r.status}`);
                return r.json();
            });
            data.total = total;
            applySimulatorToUI(data);
        } catch (err) {
            // Physical deterministic hydrology mirror matching AgronomicAdvisor if server unavailable
            const waterCol = Math.max(0, +(total - depth).toFixed(2));
            const radius = diam / 2;
            const usableCol = Math.max(0, waterCol - 1.5);
            const usableStorageLitres = Math.round(Math.PI * radius * radius * usableCol * 1000);
            let status = "GREEN", wheatPct = 75, mustardPct = 25, chickpeaPct = 0, fallowPct = 0;
            let summary = "Aquifer storage is robust (≥4.5m). Safe for 75% Wheat + 25% Mustard hedge.";
            if (waterCol < 2.5) {
                status = "RED"; wheatPct = 0; mustardPct = 0; chickpeaPct = 50; fallowPct = 50;
                summary = "Critical drought risk (<2.5m). Avoid Wheat; protect domestic water with 50% Chickpea + 50% Fallow.";
            } else if (waterCol < 4.5) {
                status = "AMBER"; wheatPct = 0; mustardPct = 80; chickpeaPct = 20; fallowPct = 0;
                summary = "Moderate water reserve (2.5-4.5m). Shift to 80% Mustard + 20% Chickpea.";
            }
            applySimulatorToUI({
                water_column_m: waterCol,
                usable_storage_litres: usableStorageLitres,
                status, summary,
                wheat_pct: wheatPct, mustard_pct: mustardPct, chickpea_pct: chickpeaPct, fallow_pct: fallowPct,
                total
            });
        }
    };

    [depthSlider, diamSlider, totalSlider, areaSlider].forEach(slider => {
        slider.addEventListener("input", () => {
            if (slider === depthSlider || slider === totalSlider) {
                const matched = selectedSimWellId ? wellsData.find(w => w.well_id === selectedSimWellId) : null;
                if (matched && Math.abs(parseFloat(depthSlider.value) - matched.current_depth_m) > 0.15) {
                    selectedSimWellId = null;
                    if (simSelect) simSelect.value = "";
                }
            }
            updateSim();
        });
    });

    if (simSelect) {
        simSelect.addEventListener("change", (e) => {
            const wellId = e.target.value;
            selectedSimWellId = wellId || null;
            if (wellId) {
                const well = wellsData.find(w => w.well_id === wellId);
                if (well) loadWellIntoSimulator(well);
            }
        });
    }

    updateSim();
}

function applySimulatorToUI(data) {
    const waterHeightPct = Math.min(100, Math.max(0, (data.water_column_m / (data.total || 18.0)) * 100));
    const waterBody = document.getElementById("water-level-body");
    if (waterBody) waterBody.style.height = `${waterHeightPct}%`;

    const waterLabel = document.getElementById("water-col-label");
    if (waterLabel) waterLabel.innerText = `${data.water_column_m}m Active`;

    const resLitres = document.getElementById("res-usable-litres");
    if (resLitres) resLitres.innerText = `${data.usable_storage_litres.toLocaleString()} L`;

    const resCol = document.getElementById("res-water-col");
    if (resCol) resCol.innerText = `${data.water_column_m} m`;

    const statusEl = document.getElementById("res-status-badge");
    if (statusEl) {
        statusEl.className = `status-badge status-${data.status.toLowerCase()}`;
        statusEl.innerText = data.status;
    }

    const alertEl = document.getElementById("sim-alert-box");
    if (alertEl) {
        alertEl.className = `alert-box alert-${data.status.toLowerCase()}`;
        const fcNote = data.pred_90d_depth_m != null ? ` (60d: ${data.pred_60d_depth_m}m / 90d Forecast: ${data.pred_90d_depth_m}m)` : "";
        alertEl.innerHTML = `<strong>Advisory Recommendation${fcNote}:</strong> ${data.summary}`;
    }

    const setPctBar = (pctId, barId, val) => {
        const p = document.getElementById(pctId);
        if (p) p.innerText = `${val}%`;
        const b = document.getElementById(barId);
        if (b) b.style.width = `${val}%`;
    };
    setPctBar("pct-wheat", "bar-wheat", data.wheat_pct);
    setPctBar("pct-mustard", "bar-mustard", data.mustard_pct);
    setPctBar("pct-chickpea", "bar-chickpea", data.chickpea_pct);
    setPctBar("pct-fallow", "bar-fallow", data.fallow_pct);

    const depthSlider = document.getElementById("sim-depth");
    const areaSlider = document.getElementById("sim-area");
    const depthVal = depthSlider ? parseFloat(depthSlider.value) : 9.6;
    const areaHa = areaSlider ? parseFloat(areaSlider.value) : 1.0;
    const areaBighas = areaHa * 4.0;

    const econ = data.economic_metrics;
    let totalCost, grossRev, netProfit, pumpSurcharge, waterConsumedM3, ewp, pwp, effLiftM, dailyRecup;
    if (econ) {
        totalCost = econ.cultivation_cost_inr;
        grossRev = econ.gross_revenue_inr;
        netProfit = econ.net_profit_inr;
        pumpSurcharge = econ.pumping_surcharge_inr;
        waterConsumedM3 = econ.water_consumed_m3;
        ewp = econ.economic_water_productivity_inr_m3;
        pwp = econ.physical_water_productivity_kg_m3;
        effLiftM = econ.effective_lift_depth_m != null ? econ.effective_lift_depth_m : depthVal;
        dailyRecup = econ.daily_recuperation_needed_m3_day != null ? econ.daily_recuperation_needed_m3_day : (waterConsumedM3 / 120.0);
    } else {
        const p1 = (data.wheat_pct || 0) / 100.0;
        const p2 = (data.mustard_pct || 0) / 100.0;
        const p3 = (data.chickpea_pct || 0) / 100.0;
        const wB = areaBighas * p1, mB = areaBighas * p2, cB = areaBighas * p3;
        const baseCost = (wB * 7000) + (mB * 4500) + (cB * 3500);
        grossRev = (wB * 18500) + (mB * 14500) + (cB * 12000);
        waterConsumedM3 = (wB * 1125) + (mB * 600) + (cB * 450);
        const totalYieldKg = (wB * 875) + (mB * 400) + (cB * 325);
        effLiftM = data.pred_90d_depth_m != null ? (depthVal + data.pred_90d_depth_m) / 2.0 : depthVal;
        pumpSurcharge = effLiftM > 10.0 ? Math.round(baseCost * ((effLiftM - 10.0) * 0.025)) : 0;
        totalCost = Math.round(baseCost + pumpSurcharge);
        netProfit = Math.round(grossRev - totalCost);
        ewp = waterConsumedM3 > 0 ? (netProfit / waterConsumedM3) : 0;
        pwp = waterConsumedM3 > 0 ? (totalYieldKg / waterConsumedM3) : 0;
        dailyRecup = waterConsumedM3 / 120.0;
    }

    const costEl = document.getElementById("econ-cost");
    if (costEl) costEl.innerText = `₹${Math.round(totalCost).toLocaleString()}`;
    const revEl = document.getElementById("econ-rev");
    if (revEl) revEl.innerText = `₹${Math.round(grossRev).toLocaleString()}`;
    const profitEl = document.getElementById("econ-profit");
    if (profitEl) {
        profitEl.innerText = `₹${Math.round(netProfit).toLocaleString()}`;
        profitEl.style.color = netProfit >= 0 ? "#2563eb" : "#dc2626";
    }
    const ewpEl = document.getElementById("econ-ewp");
    if (ewpEl) ewpEl.innerText = `₹${Number(ewp).toFixed(2)} / m³`;
    const ewpSubEl = document.getElementById("econ-ewp-sub");
    if (ewpSubEl) {
        if (econ && Array.isArray(econ.per_crop_breakdown) && econ.per_crop_breakdown.length > 0) {
            ewpSubEl.innerText = econ.per_crop_breakdown.map(c => `${c.crop_type.split(" ")[0]}: ₹${c.ewp_inr_m3.toFixed(1)}/m³`).join(" • ");
        } else {
            ewpSubEl.innerText = "Rupees earned per m³ groundwater";
        }
    }
    const pwpEl = document.getElementById("econ-pwp");
    if (pwpEl) pwpEl.innerText = `${Number(pwp).toFixed(2)} kg/m³`;
    const waterTotEl = document.getElementById("econ-water-total");
    if (waterTotEl) waterTotEl.innerText = `${Math.round(waterConsumedM3).toLocaleString()} m³ seasonal (${Number(dailyRecup).toFixed(1)} m³/day inflow over 120d)`;

    const pumpEl = document.getElementById("econ-pump-surcharge");
    if (pumpEl) {
        if (pumpSurcharge > 0) {
            const pct = ((effLiftM - 10.0) * 2.5).toFixed(1);
            pumpEl.innerHTML = `<span style="color:#b91c1c; font-weight:600;">+₹${pumpSurcharge.toLocaleString()} (+${pct}% lift penalty @ ${Number(effLiftM).toFixed(1)}m seasonal lift)</span>`;
        } else {
            pumpEl.innerHTML = `<span style="color:#15803d; font-weight:600;">Baseline (Seasonal lift ${Number(effLiftM).toFixed(1)}m &le; 10m)</span>`;
        }
    }

    const riskBox = document.getElementById("econ-risk-box");
    const riskMsg = document.getElementById("econ-risk-msg");
    if (riskBox && riskMsg) {
        if (data.status === "AMBER" || data.status === "RED") {
            const fallbackPct = data.status === "RED" ? 0.75 : 0.35;
            const potentialLoss = data.value_at_risk_inr || (econ && econ.value_at_risk_inr) || Math.round(areaBighas * 7000 * fallbackPct);
            riskBox.style.display = "block";
            riskBox.className = `alert-box alert-${data.status.toLowerCase()}`;
            riskMsg.innerHTML = data.downside_risk_warning || `Unhedged wheat sowing risks <strong>₹${potentialLoss.toLocaleString()}</strong> in lost yield and pumping inputs.`;
        } else {
            riskBox.style.display = "none";
        }
    }
}

function loadWellIntoSimulator(well) {
    selectedSimWellId = well.well_id;
    const depthEl = document.getElementById("sim-depth");
    const diamEl = document.getElementById("sim-diam");
    const totalEl = document.getElementById("sim-total");
    const areaEl = document.getElementById("sim-area");

    if (totalEl) {
        totalEl.max = Math.max(25.0, Math.ceil(well.total_depth_m));
        totalEl.value = well.total_depth_m;
    }
    if (depthEl) {
        depthEl.max = Math.max(25.0, Math.ceil(well.total_depth_m));
        depthEl.value = well.current_depth_m;
    }
    if (diamEl) diamEl.value = Math.min(5.0, Math.max(0.15, well.diameter_m || 2.5));
    if (areaEl) areaEl.value = 1.0;

    if (depthEl) depthEl.dispatchEvent(new Event("input"));
}

window.applySeasonPreset = function(type) {
    selectedSimWellId = null;
    const simSelect = document.getElementById("sim-well-select");
    if (simSelect) simSelect.value = "";
    const depthSlider = document.getElementById("sim-depth");
    const diamSlider = document.getElementById("sim-diam");
    const totalSlider = document.getElementById("sim-total");
    const areaSlider = document.getElementById("sim-area");
    if (!depthSlider || !diamSlider || !totalSlider || !areaSlider) return;

    if (type === "GOOD") {
        depthSlider.value = 6.5; diamSlider.value = 2.5; totalSlider.value = 18.0; areaSlider.value = 1.0;
    } else if (type === "NORMAL") {
        depthSlider.value = 10.5; diamSlider.value = 2.5; totalSlider.value = 18.0; areaSlider.value = 1.0;
    } else if (type === "DROUGHT") {
        depthSlider.value = 15.5; diamSlider.value = 2.5; totalSlider.value = 18.0; areaSlider.value = 1.0;
    }
    depthSlider.dispatchEvent(new Event("input"));
};

// -----------------------------------------------------------------------------
// 4. SMART DATA GUARD (EKF VALIDATION)
// -----------------------------------------------------------------------------
function initGuard() {
    const btn = document.getElementById("btn-validate-guard");
    const wellSel = document.getElementById("guard-well");
    if (!btn) return;

    if (wellSel) {
        wellSel.addEventListener("change", () => {
            const w = wellsData.find(x => x.well_id === wellSel.value);
            const depthEl = document.getElementById("guard-depth");
            if (w && depthEl) depthEl.value = w.current_depth_m;
        });
    }

    btn.addEventListener("click", async () => {
        const wellId = wellSel ? wellSel.value : (wellsData[0] ? wellsData[0].well_id : "RJGW_7948");
        const depthEl = document.getElementById("guard-depth");
        const pumpingEl = document.getElementById("guard-pumping");
        const depth = depthEl ? parseFloat(depthEl.value) : 5.3;
        const isPumping = pumpingEl ? pumpingEl.checked : false;

        try {
            const res = await fetch("/api/guard/validate", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ well_id: wellId, depth_m: depth, is_pumping: isPumping })
            });
            const data = await res.json();
            applyGuardToUI(data);
        } catch (err) {
            applyGuardToUI({
                status: depth < 0 ? "REJECTED" : "FLAGGED",
                explanation: `Validation endpoint unreachable (${err.message}). Verify local backend server.`,
                ekf_predicted_depth: null,
                ekf_velocity: null,
                ekf_z_score: null,
                suggested_correction: null
            });
        }
    });
}

function applyGuardToUI(data) {
    const statusEl = document.getElementById("guard-res-status");
    if (statusEl) {
        statusEl.className = `status-badge status-${data.status === "ACCEPTED" ? "green" : (data.status === "FLAGGED" ? "amber" : "red")}`;
        statusEl.innerText = data.status;
    }

    const explEl = document.getElementById("guard-res-expl");
    if (explEl) explEl.innerText = data.explanation;

    const ekfEl = document.getElementById("guard-res-ekf");
    if (ekfEl) ekfEl.innerText = data.ekf_predicted_depth !== null ? `${data.ekf_predicted_depth} m` : "N/A";

    const velEl = document.getElementById("guard-res-vel");
    if (velEl) velEl.innerText = data.ekf_velocity !== null ? `${data.ekf_velocity} m/day` : "N/A";

    const zEl = document.getElementById("guard-res-z");
    if (zEl) zEl.innerText = data.ekf_z_score !== null ? data.ekf_z_score : "N/A";

    const corrEl = document.getElementById("guard-res-corr");
    if (corrEl) {
        if (data.suggested_correction !== null && data.suggested_correction !== undefined) {
            corrEl.style.display = "block";
            corrEl.innerText = `Suggested Correction: ${data.suggested_correction} m`;
        } else {
            corrEl.style.display = "none";
        }
    }
}

window.setGuardPreset = function(depth, isPumping) {
    const depthEl = document.getElementById("guard-depth");
    const pumpingEl = document.getElementById("guard-pumping");
    const wellSel = document.getElementById("guard-well");
    const btn = document.getElementById("btn-validate-guard");

    let targetDepth = depth;
    if (!isPumping && Math.abs(depth - 5.3) < 0.01 && wellSel && wellsData.length > 0) {
        const w = wellsData.find(x => x.well_id === wellSel.value);
        if (w) targetDepth = w.current_depth_m;
    }
    if (depthEl) depthEl.value = targetDepth;
    if (pumpingEl) pumpingEl.checked = isPumping;
    if (btn) btn.click();
};

// -----------------------------------------------------------------------------
// 5. SCIENTIFIC DRAWER & LIVE OURWATER BRIDGE MODAL
// -----------------------------------------------------------------------------
window.toggleMathDrawer = function() {
    const d = document.getElementById("math-validation-drawer");
    if (!d) return;
    const isHidden = (d.style.display === "none" || !d.style.display);
    d.style.display = isHidden ? "block" : "none";
    if (isHidden) d.scrollIntoView({ behavior: "smooth", block: "nearest" });
};

window.openOurWaterModal = function() {
    const m = document.getElementById("ourwater-modal");
    if (m) {
        m.style.display = "flex";
        document.body.style.overflow = "hidden";
    }
};

window.closeOurWaterModal = function() {
    const m = document.getElementById("ourwater-modal");
    if (m) {
        m.style.display = "none";
        document.body.style.overflow = "";
    }
};

window.pingOurWaterBridge = async function() {
    const out = document.getElementById("ourwater-live-output");
    if (!out) return;
    out.textContent = "Calling GET /api/v1/ourwater/readings and POST /api/v1/advisory/village ...";
    try {
        const feed = await fetchJsonStrict("/api/v1/ourwater/readings");
        const sampleWell = (feed.readings && feed.readings.find(r => r.advisory_status === "AMBER")) || (feed.readings ? feed.readings[0] : null);
        const adv = await fetch("/api/v1/advisory/village", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                well_id: sampleWell ? sampleWell.well_id : "RJGW_WARNI",
                depth_m: sampleWell ? sampleWell.depth_to_water_m : 17.4,
                is_pumping: false,
                area_ha: 1.0
            })
        }).then(r => r.json());
        out.textContent = JSON.stringify({
            ourwater_feed_count: feed.count,
            tested_station: adv.well_id,
            village: adv.village,
            guard_verdict: adv.guard_verdict.status,
            advisory_withheld: adv.advisory_withheld,
            status: adv.advisory ? adv.advisory.status : "WITHHELD",
            wheat_pct: adv.advisory ? adv.advisory.wheat_pct : null,
            mustard_pct: adv.advisory ? adv.advisory.mustard_pct : null,
            chickpea_pct: adv.advisory ? adv.advisory.chickpea_pct : null,
            fallow_pct: adv.advisory ? adv.advisory.fallow_pct : null,
            net_profit_inr: adv.advisory ? adv.advisory.economic_metrics.net_profit_inr : null,
            effective_lift_depth_m: adv.advisory ? adv.advisory.economic_metrics.effective_lift_depth_m : null,
            ewp_inr_m3: adv.advisory ? adv.advisory.economic_metrics.economic_water_productivity_inr_m3 : null,
            daily_recuperation_m3_day: adv.advisory ? adv.advisory.economic_metrics.daily_recuperation_needed_m3_day : null
        }, null, 2);
    } catch (err) {
        out.textContent = `OurWater bridge error: ${err.message}`;
    }
};
