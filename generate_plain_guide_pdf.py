#!/usr/bin/env python3
"""Generate clean, beginner-friendly Smart MARVI Complete Plain-English PDF via Chrome Headless."""
import os
import shutil
import subprocess

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


HTML_CONTENT = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Smart MARVI — Complete Plain-English Guide</title>
<style>
  @page { size: A4; margin: 9.5mm 11mm; }
  * { box-sizing: border-box; }
  body {
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
    color: #0f172a;
    line-height: 1.38;
    font-size: 8.9pt;
    margin: 0;
  }
  .hero {
    background: linear-gradient(135deg, #0f172a 0%, #1d4ed8 100%);
    color: #ffffff;
    padding: 13px 18px;
    border-radius: 9px;
    margin-bottom: 10px;
  }
  .hero h1 { margin: 0 0 4px 0; font-size: 16pt; letter-spacing: -0.02em; }
  .hero p { margin: 0; color: #dbeafe; font-size: 8.9pt; }
  h2 {
    font-size: 11pt;
    color: #1e3a8a;
    border-bottom: 2px solid #cbd5e1;
    padding-bottom: 2px;
    margin: 10px 0 6px 0;
    page-break-after: avoid;
  }
  h3 {
    font-size: 9.6pt;
    color: #0f172a;
    margin: 2px 0 4px 0;
    page-break-after: avoid;
  }
  p, ul { margin: 4px 0; }
  ul { padding-left: 16px; }
  li { margin-bottom: 2px; }
  .keep-together { page-break-inside: avoid; }
  .cards-2 { display: grid; grid-template-columns: 1fr 1fr; gap: 9px; margin: 6px 0; page-break-inside: avoid; }
  .box {
    border: 1px solid #cbd5e1;
    border-radius: 7px;
    padding: 8px 10px;
    background: #f8fafc;
  }
  .box-green { border-left: 4px solid #16a34a; background: #f0fdf4; }
  .box-blue { border-left: 4px solid #2563eb; background: #eff6ff; }
  .callout {
    border-left: 4px solid #1d4ed8;
    background: #eff6ff;
    padding: 7px 10px;
    border-radius: 0 7px 7px 0;
    margin: 6px 0;
    page-break-inside: avoid;
  }
  table { width: 100%; border-collapse: collapse; margin: 6px 0; font-size: 8.4pt; page-break-inside: avoid; }
  th, td { border: 1px solid #cbd5e1; padding: 5px 6px; text-align: left; vertical-align: top; }
  th { background: #eff6ff; color: #1e3a8a; font-weight: 700; }
  tr:nth-child(even) td { background: #f8fafc; }
  .badge { display: inline-block; padding: 1.5px 6px; border-radius: 999px; font-weight: 700; font-size: 7.5pt; }
  .g { background: #dcfce7; color: #166534; }
  .a { background: #fef3c7; color: #92400e; }
  .r { background: #fee2e2; color: #991b1b; }
  .page-break { page-break-before: always; }
  .flow-strip {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 8px;
    margin-top: 10px;
    page-break-inside: avoid;
  }
  .flow-step {
    border: 1px solid #cbd5e1;
    border-top: 3px solid #1d4ed8;
    border-radius: 6px;
    padding: 7px 8px;
    background: #f8fafc;
    font-size: 8.1pt;
  }
  .flow-step strong { display: block; color: #1e3a8a; margin-bottom: 2px; font-size: 8.4pt; }
  .eq-card {
    border: 1px solid #cbd5e1;
    border-left: 4px solid #0f766e;
    background: #f8fafc;
    border-radius: 0 7px 7px 0;
    padding: 7px 11px;
    margin-bottom: 7px;
    page-break-inside: avoid;
  }
  .eq-name { font-weight: 700; color: #0f766e; font-size: 9.2pt; margin: 0 0 3px 0; }
  .eq-math {
    font-family: "SFMono-Regular", Consolas, Menlo, monospace;
    background: #ffffff;
    border: 1px solid #cbd5e1;
    padding: 3.5px 7px;
    border-radius: 4px;
    font-size: 8.1pt;
    color: #0f172a;
    margin: 3px 0;
  }
  .eq-desc { font-size: 8.4pt; color: #334155; margin: 2px 0 0 0; }
  .faq-card {
    border: 1px solid #e2e8f0;
    border-left: 4px solid #1e3a8a;
    background: #f8fafc;
    border-radius: 0 7px 7px 0;
    padding: 7px 11px;
    margin-bottom: 7px;
    page-break-inside: avoid;
  }
  .faq-q { font-weight: 700; color: #1e3a8a; margin: 0 0 2.5px 0; font-size: 9.2pt; }
  .faq-a { margin: 0; font-size: 8.65pt; color: #1e293b; }
  .footer {
    margin-top: 10px;
    border-top: 1px solid #cbd5e1;
    padding-top: 6px;
    text-align: center;
    font-size: 8pt;
    color: #475569;
  }
</style>
</head>
<body>

  <div class="hero">
    <h1>Smart MARVI — Complete Plain-English Guide</h1>
    <p>Everything explained clearly from scratch &bull; Dharta, Bhinder &amp; Udaipur Watershed, Rajasthan &bull; 100% Real Data Edition</p>
  </div>

  <h2>1. The Simple Story: What Problem Does Smart MARVI Solve?</h2>
  <p>Every October&ndash;November, right after monsoon rains finish, farmers in southern Rajasthan (<strong>Dharta, Bhinder, Vallabhnagar, Mavli, Kurabad, and Badgaon</strong>) must make a one-time planting choice for the winter (<em>Rabi</em>) season:</p>
  <ul>
    <li><strong>Wheat (<em>Gehun</em>):</strong> Earns high income, but <strong>needs 4&ndash;5 heavy irrigations (~450 mm)</strong>.</li>
    <li><strong>Mustard (<em>Sarson</em>):</strong> Earns steady income, and <strong>needs about half as much water (~240 mm)</strong>.</li>
    <li><strong>Chickpea (<em>Chana</em>):</strong> Drought-hardy, <strong>survives on ~180 mm</strong>.</li>
    <li><strong>Fallow / Fodder:</strong> Leaves part of a field resting so village drinking wells do not go dry.</li>
  </ul>
  <p><strong>The Risk:</strong> Once seeds are planted in October/November, farmers cannot switch crops mid-winter. If too much Wheat is planted and well water drops below the pump pipe in January or February (when crops flower), the crop dries up and the farmer loses their entire input investment.</p>
  <p><strong>Smart MARVI solves this before seeds are bought:</strong> It looks at real Government of India well measurements, weather satellites, and soil moisture to predict where the water level will be in <strong>60 days (December/January)</strong> and <strong>90 days (February flowering gate)</strong>&mdash;and turns water depth directly into <strong>usable Litres</strong>, <strong>safe crop mixes (%)</strong>, and <strong>Net Profit in Rupees (&#8377;)</strong>.</p>

  <h2>2. Traditional MARVI vs. Upgraded Smart MARVI</h2>
  <table>
    <thead><tr><th style="width:20%;">Area</th><th style="width:36%;">Traditional MARVI</th><th style="width:44%;">New Smart MARVI (100% Real Data)</th></tr></thead>
    <tbody>
      <tr><td><strong>Time Focus</strong></td><td>Looked backward ("how deep was the well last month?").</td><td>Looks <strong>60 &amp; 90 days forward</strong> to guide safe planting choices early.</td></tr>
      <tr><td><strong>Data Quality</strong></td><td>Manual notes; older demo versions used placeholder sample curves.</td><td><strong>100% Real Official Records:</strong> 18 verified GoI NWDP wells/sensors, 92 village histories, European weather/soil (ERA5), NASA weather, 3D elevation, &amp; 342 satellite scenes.</td></tr>
      <tr><td><strong>Error Catching</strong></td><td>Typos (like typing <code>124m</code> instead of <code>12.4m</code>) or readings taken while pumps ran could slip in.</td><td><strong>Smart Data Guard:</strong> Automatically blocks impossible entries, suggests 10&times; typo corrections, and flags measurements taken while a motor pump is running.</td></tr>
      <tr><td><strong>Farmer Output</strong></td><td>Water depth in meters only (hard to turn into farm budgets).</td><td>Usable storage in <strong>Litres</strong>, safe <strong>Wheat/Mustard/Chickpea %</strong>, cultivation cost, profit in <strong>&#8377;</strong>, extra pumping costs, and water value per 1,000 L.</td></tr>
    </tbody>
  </table>

  <h2>3. Two Different Types of Wells on the Map (Key to Reading Charts!)</h2>
  <p>The dashboard monitors <strong>18 real government stations</strong> across two very different measurement systems:</p>
  <div class="cards-2">
    <div class="box box-green">
      <h3>Type A: 6 Automated 24/7 Sensors (Piezometers)</h3>
      <p style="font-size:8.6pt;"><strong>Stations:</strong> Bhatewer North (<code>RJGW_7948</code>), Bhinder CGWB, Gadoli, Mavli, Kurabad, Badgaon.</p>
      <p style="font-size:8.6pt;"><strong>How measured:</strong> Electronic sensors take readings automatically <strong>every 6 hours</strong> (2021&ndash;Nov 2026).</p>
      <p style="font-size:8.6pt;"><strong>Why "Actual" vs "AI" lines both appear:</strong> Because the sensor measured real water in Jan (60d) and Feb (90d), you can see both lines side by side! At Bhatewer North, the 90-day prediction stays within <strong>0.31&ndash;0.55 m (~1&ndash;1.8 ft)</strong> of reality.</p>
    </div>
    <div class="box box-blue">
      <h3>Type B: 12 Village Open Dug Wells (GWD Manual)</h3>
      <p style="font-size:8.6pt;"><strong>Stations:</strong> Bhatewer Core, Rundera, Menar, Mavli Dangiyan, Modi, Nawaniya, Neemri, Puriya Kheri, Warni, Vallabhnagar, Lalpura, Bhinder.</p>
      <p style="font-size:8.6pt;"><strong>How measured:</strong> Government officers visit farmer wells <strong>only twice a year</strong>&mdash;around <strong>Nov 10</strong> and <strong>May 30</strong>. Nobody measures them in Jan or Feb.</p>
      <p style="font-size:8.6pt;"><strong>Why no "Actual 90d" line appears:</strong> Because no February observation exists in the archive! We refuse to fake Jan/Feb lines, so charts show <strong>Observed Nov (Black)</strong> + AI <strong>60d (Blue)</strong> &amp; <strong>90d (Purple)</strong> forecasts.</p>
    </div>
  </div>

  <div class="page-break"></div>

  <h2>4. Explaining 3 Common Questions About the Forecast Graphs</h2>
  <div class="callout">
    <h3>Why does <code>0 m</code> sit at the TOP of the chart and <code>20 m</code> at the BOTTOM?</h3>
    <p>Well depth is measured <strong>downward from the ground surface</strong>. <code>2 m</code> means water is high up near the top of the well; <code>18 m</code> means water has sunk deep underground. Flipping the vertical axis makes the graph intuitive: <strong>lines going up = water rising; lines going down = water dropping</strong>.</p>
  </div>
  <div class="callout">
    <h3>Why is there a wide vertical gap between Black (Nov) and Purple (90d) on wells like Modi?</h3>
    <p>That space is <strong>not an error</strong>&mdash;it is <strong>3 months of real underground drawdown</strong>! Dharta/Bhinder sits on tight fractured hard rock where a little pumping drops the water table fast. Historical government records prove Modi regularly drops <strong>10 to 16 meters</strong> over the dry season (e.g. <code>5.25 m</code> in Nov &rarr; <code>15.20 m</code> in May), so dropping <strong>~4.7 m in 90 days</strong> (<code>8.45 m &rarr; 13.17 m</code>) is completely normal for Modi. <em>(Note: clicking a legend label crosses out &amp; hides that line; click again to restore it.)</em></p>
  </div>
  <div class="callout">
    <h3>Why is the shaded purple ribbon ("80% Confidence Cone") wide on Dug Wells?</h3>
    <p>That shaded area shows honest <strong>winter weather and pumping wiggle room</strong> calculated from past Rajasthan winters. Without weekly winter readings in between Nov and Feb, unexpected dry heat (like Spring 2022 with only <code>8 mm</code> rain) or surprise winter storms (like Spring 2023 with <code>100 mm</code>) create roughly <strong>&plusmn;2&ndash;3 m</strong> natural spread on dug wells. On 24/7 automated sensors, live weekly momentum shrinks that spread dramatically. <em>(Uncheck "Show 80% Climate Confidence Band" anytime to hide the shading.)</em></p>
  </div>

  <h2>5. Tour of All 4 Dashboard Tabs</h2>
  <table>
    <thead><tr><th style="width:22%;">Tab</th><th style="width:78%;">What It Does in Everyday Terms</th></tr></thead>
    <tbody>
      <tr>
        <td><strong>1. Watershed Map</strong></td>
        <td>Displays all <strong>18 real wells at exact village locations</strong> across Dharta/Bhinder/Udaipur. Colors follow the predicted <strong>90-day remaining water column</strong>:<br>
        <span class="badge g">GREEN (16 stations)</span> &ge; 4.5 m left &rarr; Safe for <strong>75% Wheat + 25% Mustard</strong> (25% Mustard acts as built-in insurance).<br>
        <span class="badge a">AMBER (2 stations: Warni, Lalpura)</span> 2.5&ndash;4.5 m left &rarr; <strong>Zero Wheat!</strong> Switch to <strong>80% Mustard + 20% Chickpea</strong>.<br>
        <span class="badge r">RED (&lt; 2.5 m left, testable in Simulator)</span> Drought risk &rarr; <strong>50% Chickpea + 50% Fallow</strong> to keep drinking water safe.</td>
      </tr>
      <tr>
        <td><strong>2. AI Forecaster</strong></td>
        <td>Filter between <code>All Verified (18)</code>, <code>6-Hourly Sensors (6)</code>, or <code>Bi-Annual Dug Wells (12)</code>. Inspect <strong>60-Day</strong>, <strong>90-Day</strong>, or <strong>Dual View</strong> forecasts with optional 80% confidence cones.</td>
      </tr>
      <tr>
        <td><strong>3. Agronomic Simulator</strong></td>
        <td>Move sliders (Water Depth, Well Width, Total Well Depth, Farm Area where <code>1 ha = 4 Bighas</code>) or load any real well. Excludes a <strong>1.5 m pump buffer</strong> at the bottom so pumps never suck air, and calculates <strong>Usable Litres</strong>, safe crop bars, <strong>Cultivation Cost</strong>, <strong>Harvest Income</strong>, <strong>Net Profit (&#8377;)</strong>, and extra energy lift cost below 10 m depth.</td>
      </tr>
      <tr>
        <td><strong>4. Smart Data Guard &amp; OurWater Bridge</strong></td>
        <td>Runs 3 safety checks on volunteer measurements: (1) rejects negative or below-bottom depths while catching 10&times; typos (<code>124 m &rarr; 12.4 m</code>), (2) flags active pump drawdown, and (3) checks neighbor wells within 2 km. The <strong>OurWater Bridge</strong> modal lets anyone test live JSON endpoints (<code>GET /api/v1/ourwater/readings</code> &amp; <code>POST /api/v1/advisory/village</code>).</td>
      </tr>
    </tbody>
  </table>

  <div class="flow-strip">
    <div class="flow-step"><strong>1. Measure Real Wells</strong>6-hourly sensors + Nov/May village dug wells verified with Smart Data Guard.</div>
    <div class="flow-step"><strong>2. Project 60d &amp; 90d</strong>AI + weather satellites predict January &amp; February flowering water depths.</div>
    <div class="flow-step"><strong>3. Protect 1.5 m Cushion</strong>Excludes dead bottom water &amp; checks remaining column (&ge;4.5 m / 2.5 m).</div>
    <div class="flow-step"><strong>4. Pick Safe Crop Mix</strong>Turns Litres directly into safe Wheat/Mustard/Chickpea % &amp; Net Profit (&#8377;).</div>
  </div>

  <div class="page-break"></div>

  <h2>6. Inside the Calculator: Named Equations Explained Simply</h2>
  <p>Every crop mix, water volume, profit number, and safety alert comes from <strong>6 transparent formulas</strong> verified across all modules:</p>

  <div class="eq-card">
    <p class="eq-name">1. Hydraulic Water Column &amp; Cylinder Storage Equations (How Much Fits in the Well)</p>
    <div class="eq-math">Active Column: h_col = max(0, Well_Depth &minus; 90d_Depth) &nbsp;|&nbsp; Usable Litres: V_usable = &pi; &times; r&sup2; &times; max(0, h_col &minus; 1.5 m) &times; 1,000</div>
    <p class="eq-desc">Measures how deep the water column stays in February (<code>h_col</code>) and sets aside a mandatory <strong>1.5 m pump buffer</strong> at the bottom so motors never suck air or mud. Traffic-light gates check <code>h_col</code>: <strong>GREEN (&ge; 4.5 m)</strong>, <strong>AMBER (2.5&ndash;4.5 m)</strong>, <strong>RED (&lt; 2.5 m)</strong>.</p>
  </div>

  <div class="eq-card">
    <p class="eq-name">2. Rabi Aquifer Recuperation Turnover Ratio (Why Litres Can Water a Whole Farm)</p>
    <div class="eq-math">Daily Inflow Needed: q_daily = V_seasonal / 120 days &nbsp;|&nbsp; Well Refill Cycles: N_cycles = V_seasonal / V_usable</div>
    <p class="eq-desc">An open dug well does not hold 4 million litres at one moment&mdash;it refills slowly from cracks in hard rock throughout winter. On 1 ha (4 Bighas) of <strong>75% Wheat + 25% Mustard</strong>, crops need <strong>3,975 m&sup3;</strong> over 120 days (<strong>33.1 m&sup3;/day</strong> inflow); switching to <strong>80% Mustard + 20% Chickpea</strong> lowers demand to <strong>2,280 m&sup3;</strong> (<strong>19.0 m&sup3;/day</strong>).</p>
  </div>

  <div class="eq-card">
    <p class="eq-name">3. Effective Seasonal Lift &amp; Pumping Surcharge Equation (Deep-Well Energy Cost)</p>
    <div class="eq-math">Seasonal Mean Lift: D_eff = (D_now + D_90d) / 2 &nbsp;|&nbsp; Extra Pump Penalty: C_pump = Base_Cost &times; max(0, (D_eff &minus; 10.0 m) &times; 2.5%)</div>
    <p class="eq-desc">Pumping gets more expensive once winter water depth drops past <strong>10 m</strong>. Instead of only using today's depth, Smart MARVI averages today and the 90-day prediction: <strong>Bhatewer DW</strong> (5.89 m mean lift) pays <strong>&#8377;0</strong> penalty; <strong>Puriya Kheri</strong> (10.88 m lift) pays <strong>+&#8377;561</strong>; <strong>Warni</strong> (17.48 m lift) pays <strong>+&#8377;3,216</strong>.</p>
  </div>

  <div class="eq-card">
    <p class="eq-name">4. ICAR Net Farm Profit &amp; Drought Value-at-Risk Equations</p>
    <div class="eq-math">Net Profit (&#8377;) = Gross_Harvest_Revenue &minus; (Seed_Fertilizer_Cost + C_pump) &nbsp;|&nbsp; VaR = Sunk_Wheat_Risk_% &times; Wheat_Input_Cost</div>
    <p class="eq-desc">Uses regional ICAR benchmarks (Wheat &#8377;7,000 cost / &#8377;18,500 gross; Mustard &#8377;4,500 / &#8377;14,500; Chickpea &#8377;3,500 / &#8377;12,000 per Bigha). <strong>Value-at-Risk (VaR)</strong> warns how much cash a farmer risks wasting if they gamble on unhedged Wheat during <strong>AMBER (35%, &#8377;9,800/ha)</strong> or <strong>RED (75%, &#8377;21,000/ha)</strong> stress.</p>
  </div>

  <div class="eq-card">
    <p class="eq-name">5. Physical &amp; Economic Water Productivity Equations (Crop &amp; Rupees Per Drop)</p>
    <div class="eq-math">PWP = Total Grain Harvest (kg) / Water Used (m&sup3;) &nbsp;|&nbsp; EWP = Net Farm Profit (&#8377;) / Water Used (m&sup3;)</div>
    <p class="eq-desc">Measures how efficiently every 1,000 L (1 m&sup3;) creates food and income. In scarce winters, shifting from thirsty Wheat (<strong>&#8377;10.22/m&sup3;</strong>) to Mustard (<strong>&#8377;16.67/m&sup3;</strong>) or Chickpea (<strong>&#8377;18.89/m&sup3;</strong>) earns <strong>nearly double the Rupees per drop</strong> while saving the village well! (On 1 ha: Puriya Kheri GREEN earns <strong>&#8377;11.05/m&sup3;</strong> vs Warni AMBER <strong>&#8377;15.61/m&sup3;</strong>.)</p>
  </div>

  <div class="eq-card">
    <p class="eq-name">6. Smart Data Guard Equations (EKF Z-Score, 10&times; Typo Check &amp; OurWater Safety Lock)</p>
    <div class="eq-math">Kalman Innovation Z-Score: Z = |Observed_Depth &minus; Predicted_Depth| / Uncertainty_Band &nbsp;|&nbsp; Neighbor Check: 2 km Haversine Median</div>
    <p class="eq-desc">Layer 1 rejects impossible values and detects <code>10&times;</code> typing slips (<code>124.0 m &rarr; 12.4 m</code>). Layer 2 flags surprises (<code>Z &gt; 2.0&sigma;</code>) and <strong>always flags running motor pumps even after multi-month (&gt;45 day) measurement gaps</strong>. Layer 3 compares neighbors within 2 km. In <strong>OurWater</strong> (<code>POST /api/v1/advisory/village</code>), rejected unphysical inputs automatically withhold crop advice (<code>advisory_withheld: true</code>) instead of scoring bad data.</p>
  </div>

  <div class="page-break"></div>

  <h2>7. How We Fetch Real Data &mdash; &amp; What Changes With MARVI Team Data</h2>
  <p>Right now Smart MARVI runs on verified government &amp; satellite portals. Here is how data enters the platform and what improves immediately once the MARVI team connects its own village records or uses it in the field:</p>

  <div class="cards-2">
    <div class="box box-blue">
      <h3>A. Built-In Public &amp; Satellite Portals</h3>
      <p style="font-size:8.35pt;"><strong>1. GoI Water Telemetry:</strong> <code>marvi_pipeline/nwdp_fetcher.py</code> streams official CGWB 6-hourly sensors and rainfall files straight from <code>nwdp.nwic.gov.in</code>.</p>
      <p style="font-size:8.35pt;"><strong>2. Weather &amp; Soil Satellites:</strong> <code>weather_fetcher.py</code> downloads daily climate data from NASA POWER (<code>power.larc.nasa.gov</code>) alongside ECMWF ERA5-Land rainfall, <em>ET</em><sub>0</sub>, and soil moisture.</p>
      <p style="font-size:8.35pt;"><strong>3. Land &amp; SHA-256 Audit:</strong> <code>ingest_real_marvi.py</code> merges Rajasthan GWD dug wells, 30 m terrain elevation, and Sentinel-2 crop maps with tamper-proof hashes before <code>train_model.py</code> trains the AI.</p>
    </div>
    <div class="box box-green">
      <h3>B. Connecting MARVI / <em>Bhujal Jankaar</em> Data</h3>
      <p style="font-size:8.35pt;"><strong>Path 1 &mdash; Past Village Registers (CSV / Excel):</strong> Export MARVI/MyWell field sheets (<code>well_id</code>, <code>date</code>, depth reading, well width, total depth, GPS) into <code>ingest_real_marvi.py</code> and retrain <code>train_model.py</code> to calibrate the AI directly to specific farmer wells.</p>
      <p style="font-size:8.35pt;"><strong>Path 2 &mdash; Weekly Mobile Sync (OurWater API):</strong> Field apps push live weekly tape measurements straight to <code>POST /api/v1/advisory/village</code> to receive instant guard checks, forecasts, safe crop mixes, and Net Profit (&#8377;).</p>
    </div>
  </div>

  <h3>What Changes If the MARVI Team Shares Data or Adopts Smart MARVI?</h3>
  <table>
    <thead><tr><th style="width:22%;">Area</th><th style="width:36%;">Current Public-Only State (18 GoI Wells)</th><th style="width:42%;">After MARVI Team Shares Data &amp; Uses App</th></tr></thead>
    <tbody>
      <tr>
        <td><strong>Jan / Feb Actual Charts</strong></td>
        <td>Government dug wells only measure <strong>Nov 10 &amp; May 30</strong>&mdash;so no real Jan/Feb comparison line exists yet.</td>
        <td>Weekly/fortnightly <em>Bhujal Jankaar</em> logs fill winter gaps, showing real <strong>Observed vs. AI 60d &amp; 90d</strong> verification on every village well!</td>
      </tr>
      <tr>
        <td><strong>Forecast Tightness</strong></td>
        <td>Without winter weekly readings, dug-well confidence cones spread <strong>&plusmn;2&ndash;3 m</strong> for weather uncertainty.</td>
        <td>Live winter depth momentum shrinks prediction uncertainty sharply toward sensor accuracy (<strong>~0.4&ndash;0.9 m</strong>).</td>
      </tr>
      <tr>
        <td><strong>Village Scale &amp; Data Guard</strong></td>
        <td>Monitors 18 basin wells; long Nov&rarr;May gaps reset velocity checks (&gt;45d cold trail).</td>
        <td>Scales to <strong>hundreds of farmer wells</strong> with exact diameters; weekly logs keep <strong>EKF velocity + 2 km neighbor typo checks</strong> active all winter.</td>
      </tr>
      <tr>
        <td><strong>On-Farm Action &amp; Income</strong></td>
        <td>Uses regional ICAR benchmark costs/yields as a decision demo across representative stations.</td>
        <td>Tailors Oct crop mix hedges (<strong>75/25</strong> vs <strong>80/20</strong>) &amp; seasonal pump lift costs to individual farmer wells, preventing burned pumps and dry crops.</td>
      </tr>
    </tbody>
  </table>

  <div class="callout" style="margin-top:8px;">
    <strong>Bottom Line for the MARVI Team &amp; Maitri Proposal:</strong> Smart MARVI is <em>ready today</em> as a zero-synthetic decision layer on official government data&mdash;and every weekly village record the MARVI team feeds in makes it tighter, more local, and directly actionable before seeds are planted.
  </div>

  <div class="page-break"></div>

  <h2>8. Frequently Asked Questions (Plain-English Q&amp;A)</h2>

  <div class="faq-card">
    <p class="faq-q">Q: Is any part of the new dashboard fake or made-up?</p>
    <p class="faq-a"><strong>No.</strong> Every synthetic generator and made-up well was deleted. All 16 official government, weather, and satellite files carry SHA-256 verification checksums in <code>/api/provenance</code>, and models are tested strictly on future years they never saw during training (<code>6-hourly 60d R&sup2; = 0.8928, 90d R&sup2; = 0.7831; 92-village Rabi R&sup2; = 0.7612</code>).</p>
  </div>

  <div class="faq-card">
    <p class="faq-q">Q: Why can't automated AI get 100% accuracy 3 months ahead?</p>
    <p class="faq-a">Because groundwater 90 days in the future depends partly on farmers turning irrigation pumps on/off and unexpected rain or heatwaves—things nobody knows in advance without cheating. Having <code>~0.3&ndash;1.3 m</code> real-world accuracy plus an honest confidence cone gives villagers far safer advice than fake smoothed lines.</p>
  </div>

  <div class="faq-card">
    <p class="faq-q">Q: What happens when a well shows AMBER (like Warni or Lalpura) or RED?</p>
    <p class="faq-a"><strong>AMBER (2.5&ndash;4.5 m column left at 90 days)</strong> recommends <strong>Zero Wheat</strong> and switches acreage to <strong>80% Mustard + 20% Chickpea</strong>, cutting water demand roughly in half. <strong>RED (&lt; 2.5 m left)</strong> triggers drought protection (<strong>50% Chickpea + 50% Fallow</strong>) to keep village drinking water safe.</p>
  </div>

  <div class="faq-card">
    <p class="faq-q">Q: Why does Smart MARVI never recommend 100% Wheat even on safe GREEN wells?</p>
    <p class="faq-a">Even when 90-day water reserve looks safe (&ge; 4.5 m, <strong>GREEN</strong>), planting 100% thirsty Wheat across neighboring farms causes heavy synchronized pumping that can crash fractured hard-rock aquifers if spring heat arrives early. Locking <strong>75% Wheat + 25% Mustard</strong> builds automatic village drought insurance.</p>
  </div>

  <div class="faq-card">
    <p class="faq-q">Q: Why does the Simulator exclude the bottom 1.5 m of water in every well?</p>
    <p class="faq-a">That <strong>1.5 m safety buffer</strong> (dead storage) protects pump intakes and village water quality. Trying to suck water from the bottom 1.5 m pulls mud and air, risks burning out motors, and leaves cattle troughs and household taps dry.</p>
  </div>

  <div class="faq-card">
    <p class="faq-q">Q: Why does farmer profit drop faster when average winter water depth sinks below 10 m?</p>
    <p class="faq-a">Lifting water from deeper than <strong>10 m seasonal lift</strong> (averaged from sowing to 90 days) demands longer diesel/electric pump hours and higher energy bills (adding <code>2.5%</code> extra cost per meter below 10 m via the <strong>Pumping Surcharge Equation</strong>).</p>
  </div>

  <div class="faq-card">
    <p class="faq-q">Q: What happens if a Bhujal Jankaar (village volunteer) enters a wrong depth reading?</p>
    <p class="faq-a"><strong>Smart Data Guard</strong> automatically screens every reading across 3 layers: it catches <code>10&times;</code> typos (<code>124.0 m &rarr; 12.4 m</code>), rejects negative or deeper-than-bottom values, flags running pumps even across long gaps, and cross-checks neighbor wells within 2 km.</p>
  </div>

  <div class="faq-card">
    <p class="faq-q">Q: Can village field apps like OurWater connect safely to Smart MARVI?</p>
    <p class="faq-a"><strong>Yes.</strong> Phone apps can fetch live logs via <code>GET /api/v1/ourwater/readings</code> and submit readings to <code>POST /api/v1/advisory/village</code> to receive guard validation, 60d/90d depth forecasts, safe crop mixes, Net Profit (<code>&#8377;</code>), and EWP/PWP&mdash;with a strict safety lock that withholds advice on rejected invalid inputs.</p>
  </div>

  <div class="footer">
    Smart MARVI Plain-English Reference Guide &bull; C.R.E.A.T.E. Lab, IIIT Kottayam &bull; 100% Real-Data Edition
  </div>

</body>
</html>
"""


def main():
    html_path = os.path.join(BASE_DIR, "scratch_plain_guide.html")
    pdf_repo = os.path.join(BASE_DIR, "MARVI_Beginners_Complete_Guide.pdf")
    pdf_dl = os.path.expanduser("~/Downloads/MARVI Complete Plain English Guide (Updated).pdf")

    with open(html_path, "w", encoding="utf-8") as f:
        f.write(HTML_CONTENT)

    cmd = [
        "google-chrome",
        "--headless",
        "--disable-gpu",
        "--no-sandbox",
        "--no-pdf-header-footer",
        f"--print-to-pdf={pdf_repo}",
        f"file://{html_path}",
    ]
    subprocess.run(cmd, capture_output=True, text=True, check=True)
    if os.path.exists(html_path):
        os.remove(html_path)
    shutil.copy2(pdf_repo, pdf_dl)
    print(f"Generated plain-English PDF -> {pdf_repo} ({os.path.getsize(pdf_repo):,} bytes)")
    print(f"Copied to Downloads -> {pdf_dl}")


if __name__ == "__main__":
    main()
