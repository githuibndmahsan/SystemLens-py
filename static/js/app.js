let scanData = null;
let currentLevel = "overview";

const steps = [
    "Initializing scan engine",
    "Detecting system identity",
    "Reading CPU and memory",
    "Inspecting storage and SMART status",
    "Checking battery and display data",
    "Preparing enterprise report"
];

async function runScan() {
    const scanSteps = document.getElementById("scanSteps");
    document.getElementById("subtitle").innerText = "Scanning live hardware data...";

    for (let i = 0; i < steps.length; i++) {
        scanSteps.innerHTML = `<span class="active-step">${steps[i]}...</span>`;
        await wait(350);
    }

    const response = await fetch("/api/scan");
    scanData = await response.json();

    scanSteps.innerHTML = `<span class="success-step">Scan completed successfully</span>`;
    updateDashboard(scanData);
    switchLevel(currentLevel);
    document.getElementById("subtitle").innerText = buildSubtitle(scanData);
}

function wait(ms) {
    return new Promise(resolve => setTimeout(resolve, ms));
}

async function exportJson() {
    const response = await fetch("/api/export/json");
    const data = await response.json();
    alert(data.exported || data.error);
}

async function exportPdf() {
    const response = await fetch("/api/export/pdf");
    const data = await response.json();
    alert(data.exported || data.error);
}

function value(v) {
    if (v === null || v === undefined || v === "") return "Not Available";
    if (typeof v === "object") return JSON.stringify(v, null, 2);
    return v;
}

function cleanSmart(smart) {
    smart = String(smart || "Not Available");
    if (smart.toLowerCase().includes("verified")) return "Verified";
    if (smart.toLowerCase().includes("ok")) return "OK";
    if (smart.toLowerCase().includes("healthy")) return "Healthy";
    return smart;
}

function buildSubtitle(data) {
    const m = data?.system?.manufacturer || "Unknown";
    const model = data?.system?.model || data?.system?.model_identifier || "Unknown Model";
    return `Verified hardware intelligence report — ${m} ${model}`;
}

function updateDashboard(data) {
    const score = data?.health_score?.overall_score || "--";
    const status = data?.health_score?.status || "Unknown";

    document.getElementById("overallScore").innerText = score;
    document.getElementById("ringScore").innerText = score;
    document.getElementById("overallStatus").innerText = status;
    document.getElementById("healthText").innerText = status;

    document.getElementById("storageStatus").innerText = cleanSmart(data?.storage?.smart_status);
    document.getElementById("ramUsage").innerText = data?.ram?.ram_usage_percent !== undefined ? `${data.ram.ram_usage_percent}%` : "--";
    document.getElementById("cpuUsage").innerText = data?.cpu?.cpu_usage_percent !== undefined ? `${data.cpu.cpu_usage_percent}%` : "--";

    renderDeviceSummary(data);
    renderComponentCards(data);
}

function renderDeviceSummary(data) {
    const s = data.system || {};

    document.getElementById("deviceSummary").classList.remove("empty");
    document.getElementById("deviceSummary").innerHTML = `
        ${mini("Device", s.device_name)}
        ${mini("Manufacturer", s.manufacturer)}
        ${mini("Model", s.model || s.model_identifier)}
        ${mini("Serial", s.serial_number)}
        ${mini("Operating System", `${value(s.operating_system)} ${value(s.os_version)}`)}
        ${mini("Architecture", s.architecture)}
    `;
}

function mini(label, val) {
    return `
        <div class="mini">
            <label>${label}</label>
            <strong>${value(val)}</strong>
        </div>
    `;
}

function renderComponentCards(data) {
    const cpu = data.cpu || {};
    const ram = data.ram || {};
    const storage = data.storage || {};
    const battery = data.battery || {};
    const st = storage.main_storage_summary || {};

    const cards = [
        {
            title: "CPU",
            badge: "Live Load",
            main: cpu.cpu_usage_percent !== undefined ? `${cpu.cpu_usage_percent}% Usage` : "Not Available",
            line1: `${value(cpu.physical_cores)} cores / ${value(cpu.logical_threads)} threads`,
            line2: cpu.current_frequency_mhz ? `${cpu.current_frequency_mhz} MHz current frequency` : "Frequency not available",
            note: cpu.cpu_name || cpu.chip || "Processor details not available"
        },
        {
            title: "RAM",
            badge: "Memory",
            main: ram.ram_usage_percent !== undefined ? `${ram.ram_usage_percent}% Used` : "Not Available",
            line1: `${value(ram.used_ram_gb)} GB used / ${value(ram.total_ram_gb)} GB total`,
            line2: `${value(ram.available_ram_gb)} GB available`,
            note: "Live memory utilization"
        },
        {
            title: "Storage",
            badge: "SMART",
            main: st.usage_percent !== undefined ? `${st.usage_percent}% Used` : "Not Available",
            line1: `${value(st.used_storage_gb)} GB used / ${value(st.total_storage_gb)} GB total`,
            line2: `${value(st.free_storage_gb)} GB free`,
            note: `SMART health: ${cleanSmart(storage.smart_status)}`
        },
        {
            title: "Battery",
            badge: "Power",
            main: battery.battery_percent !== "Not Available" ? `${battery.battery_percent}%` : "Not Available",
            line1: `Charging: ${battery.charging === true ? "Yes" : battery.charging === false ? "No" : "Not Available"}`,
            line2: battery.seconds_left && battery.seconds_left > 0 ? `Time left: ${battery.seconds_left}s` : "Time estimate not available",
            note: battery.battery_health_details !== "Not Available" ? "Battery health data available" : "Battery health data limited"
        }
    ];

    document.getElementById("componentGrid").innerHTML = cards.map(c => `
        <div class="component-card glass">
            <div class="card-top">
                <h4>${c.title}</h4>
                <span>${c.badge}</span>
            </div>
            <strong>${c.main}</strong>
            <p>${c.line1}</p>
            <p>${c.line2}</p>
            <div class="note">${c.note}</div>
        </div>
    `).join("");
}

function switchLevel(level) {
    currentLevel = level;

    document.querySelectorAll(".tabs button").forEach(btn => btn.classList.remove("active"));
    const activeTab = document.getElementById(`tab-${level}`);
    if (activeTab) activeTab.classList.add("active");

    if (!scanData) {
        document.getElementById("levelContent").innerHTML = `<div class="empty-state">Run a new scan to view this level.</div>`;
        return;
    }

    if (level === "overview") renderOverview();
    if (level === "basic") renderBasic();
    if (level === "advanced") renderAdvanced();
    if (level === "health") renderHealth();
}

function renderOverview() {
    document.getElementById("levelContent").innerHTML = `
        <div class="data-grid">
            ${systemCard(scanData.system)}
            ${cpuCard(scanData.cpu)}
            ${ramCard(scanData.ram)}
            ${healthCard(scanData.health_score)}
        </div>
    `;
}

function renderBasic() {
    document.getElementById("levelContent").innerHTML = `
        <div class="data-grid">
            ${systemCard(scanData.system)}
            ${cpuCard(scanData.cpu)}
            ${ramCard(scanData.ram)}
            ${storageCard(scanData.storage)}
            ${batteryCard(scanData.battery)}
        </div>
    `;
}

function renderAdvanced() {
    document.getElementById("levelContent").innerHTML = `
        <div class="data-grid">
            ${advancedCard("GPU / Display", scanData.gpu_display)}
            ${advancedCard("Motherboard / BIOS", scanData.motherboard_bios)}
            ${networkCard(scanData.network)}
            ${storageAdvancedCard(scanData.storage)}
            ${advancedCard("Accuracy Rule", scanData.accuracy_rule)}
        </div>
    `;
}

function renderHealth() {
    document.getElementById("levelContent").innerHTML = `
        <div class="data-grid">
            ${healthCard(scanData.health_score)}
            ${storageHealthCard(scanData.storage)}
            ${batteryCard(scanData.battery)}
            ${advancedCard("Known Limitations", {
                motherboard: "Repair or replacement history cannot be confirmed by software.",
                display: "Panel originality, dead pixels, and bleeding require visual/manual testing.",
                battery: "Cycle count and design capacity depend on what the OS exposes.",
                storage: "SMART detail may require permissions or vendor support."
            })}
        </div>
    `;
}

function metric(label, val) {
    return `
        <div class="metric">
            <span>${label}</span>
            <strong>${value(val)}</strong>
        </div>
    `;
}

function systemCard(system) {
    return `
        <div class="data-card">
            <h4>System Identity</h4>
            <div class="metric-grid">
                ${metric("Device", system?.device_name)}
                ${metric("Manufacturer", system?.manufacturer)}
                ${metric("Model", system?.model || system?.model_identifier)}
                ${metric("Serial", system?.serial_number)}
                ${metric("OS", `${value(system?.operating_system)} ${value(system?.os_version)}`)}
                ${metric("Architecture", system?.architecture)}
            </div>
        </div>
    `;
}

function cpuCard(cpu) {
    return `
        <div class="data-card">
            <h4>Processor</h4>
            <div class="metric-grid">
                ${metric("CPU Name", cpu?.cpu_name)}
                ${metric("Chip", cpu?.chip)}
                ${metric("Physical Cores", cpu?.physical_cores)}
                ${metric("Threads", cpu?.logical_threads)}
                ${metric("Frequency", cpu?.current_frequency_mhz ? `${cpu.current_frequency_mhz} MHz` : "Not Available")}
                ${metric("Usage", cpu?.cpu_usage_percent !== undefined ? `${cpu.cpu_usage_percent}%` : "Not Available")}
            </div>
        </div>
    `;
}

function ramCard(ram) {
    return `
        <div class="data-card">
            <h4>Memory</h4>
            <div class="metric-grid">
                ${metric("Total", ram?.total_ram_gb ? `${ram.total_ram_gb} GB` : "Not Available")}
                ${metric("Used", ram?.used_ram_gb ? `${ram.used_ram_gb} GB` : "Not Available")}
                ${metric("Available", ram?.available_ram_gb ? `${ram.available_ram_gb} GB` : "Not Available")}
                ${metric("Usage", ram?.ram_usage_percent !== undefined ? `${ram.ram_usage_percent}%` : "Not Available")}
            </div>
            <details>
                <summary>Advanced Memory Evidence</summary>
                <pre>${value(ram?.deep_ram_details)}</pre>
            </details>
        </div>
    `;
}

function storageCard(storage) {
    const s = storage?.main_storage_summary || {};

    return `
        <div class="data-card">
            <h4>Storage</h4>
            <div class="metric-grid">
                ${metric("Total", s.total_storage_gb ? `${s.total_storage_gb} GB` : "Not Available")}
                ${metric("Used", s.used_storage_gb ? `${s.used_storage_gb} GB` : "Not Available")}
                ${metric("Free", s.free_storage_gb ? `${s.free_storage_gb} GB` : "Not Available")}
                ${metric("Usage", s.usage_percent !== undefined ? `${s.usage_percent}%` : "Not Available")}
                ${metric("SMART", cleanSmart(storage?.smart_status))}
                ${metric("Primary Volume", s.primary_volume)}
            </div>
        </div>
    `;
}

function storageAdvancedCard(storage) {
    return `
        <div class="data-card wide">
            <h4>Storage Advanced Evidence</h4>
            ${storageCard(storage)}
            <details>
                <summary>Physical Disk Details</summary>
                <pre>${value(storage?.physical_disk_details)}</pre>
            </details>
            <details>
                <summary>Advanced Partitions Table</summary>
                ${partitionTable(storage?.advanced_partitions)}
            </details>
            <details>
                <summary>Raw Deep Storage Evidence</summary>
                <pre>${value(storage?.deep_storage_details)}</pre>
            </details>
        </div>
    `;
}

function partitionTable(partitions) {
    if (!Array.isArray(partitions)) return `<pre>${value(partitions)}</pre>`;

    return `
        <div class="table-wrap">
            <table>
                <thead>
                    <tr>
                        <th>Device</th>
                        <th>Mount</th>
                        <th>FS</th>
                        <th>Total</th>
                        <th>Used</th>
                        <th>Free</th>
                        <th>Usage</th>
                    </tr>
                </thead>
                <tbody>
                    ${partitions.map(p => `
                        <tr>
                            <td>${value(p.device)}</td>
                            <td>${value(p.mountpoint)}</td>
                            <td>${value(p.filesystem)}</td>
                            <td>${value(p.total_gb)} GB</td>
                            <td>${value(p.used_gb)} GB</td>
                            <td>${value(p.free_gb)} GB</td>
                            <td>${value(p.usage_percent)}%</td>
                        </tr>
                    `).join("")}
                </tbody>
            </table>
        </div>
    `;
}

function batteryCard(battery) {
    return `
        <div class="data-card">
            <h4>Battery</h4>
            <div class="metric-grid">
                ${metric("Percentage", battery?.battery_percent !== "Not Available" ? `${battery?.battery_percent}%` : "Not Available")}
                ${metric("Charging", battery?.charging)}
                ${metric("Seconds Left", battery?.seconds_left)}
                ${metric("Source", battery?.source)}
            </div>
            <details>
                <summary>Battery Health Evidence</summary>
                <pre>${value(battery?.battery_health_details)}</pre>
            </details>
        </div>
    `;
}

function storageHealthCard(storage) {
    return `
        <div class="data-card">
            <h4>Storage Health</h4>
            <div class="metric-grid">
                ${metric("SMART Status", cleanSmart(storage?.smart_status))}
                ${metric("Meaning", cleanSmart(storage?.smart_status) === "Verified" ? "Storage reports healthy status" : "Needs review")}
                ${metric("Source", storage?.source)}
                ${metric("Limitation", storage?.limitation)}
            </div>
        </div>
    `;
}

function healthCard(health) {
    return `
        <div class="data-card">
            <h4>Health Assessment</h4>
            <div class="health-box">
                <strong>${value(health?.overall_score)}</strong>
                <span>${value(health?.status)}</span>
            </div>
            <div class="metric-grid">
                ${metric("Issues", Array.isArray(health?.issues) ? health.issues.join(", ") : health?.issues)}
                ${metric("Accuracy", health?.accuracy_note)}
            </div>
        </div>
    `;
}


function networkCard(network) {
    const primary = network?.primary_network || {};
    const clean = network?.clean_network_interfaces || [];

    return `
        <div class="data-card wide">
            <h4>Network</h4>

            <div class="metric-grid">
                ${metric("Primary Interface", primary.interface)}
                ${metric("IPv4 Address", primary.ipv4_address)}
                ${metric("MAC Address", primary.mac_address)}
                ${metric("Status", primary.status)}
                ${metric("Source", network?.source)}
                ${metric("Confidence", network?.confidence)}
            </div>

            <h4 class="subheading">Useful Network Interfaces</h4>
            ${networkInterfaceTable(clean)}

            <details>
                <summary>Wi-Fi / Hardware Port Evidence</summary>
                <pre>${value(network?.wifi_details)}</pre>
            </details>

            <details>
                <summary>Advanced Network Interfaces</summary>
                ${advancedNetworkTable(network?.advanced_network_interfaces)}
            </details>

            <details>
                <summary>Raw Deep Network Evidence</summary>
                <pre>${value(network?.deep_network_details)}</pre>
            </details>

            <div class="note">${value(network?.note)}</div>
            <div class="note warning-note">${value(network?.limitation)}</div>
        </div>
    `;
}

function networkInterfaceTable(items) {
    if (!Array.isArray(items)) {
        return `<pre>${value(items)}</pre>`;
    }

    if (items.length === 0) {
        return `<div class="empty-state">No useful active network interface detected.</div>`;
    }

    return `
        <div class="table-wrap">
            <table>
                <thead>
                    <tr>
                        <th>Interface</th>
                        <th>Status</th>
                        <th>IPv4</th>
                        <th>IPv6</th>
                        <th>MAC</th>
                    </tr>
                </thead>
                <tbody>
                    ${items.map(i => `
                        <tr>
                            <td>${value(i.interface)}</td>
                            <td>${value(i.status)}</td>
                            <td>${value(i.ipv4_address)}</td>
                            <td>${value(i.ipv6_address)}</td>
                            <td>${value(i.mac_address)}</td>
                        </tr>
                    `).join("")}
                </tbody>
            </table>
        </div>
    `;
}

function advancedNetworkTable(items) {
    if (!Array.isArray(items)) {
        return `<pre>${value(items)}</pre>`;
    }

    return `
        <div class="table-wrap">
            <table>
                <thead>
                    <tr>
                        <th>Interface</th>
                        <th>Status</th>
                        <th>Addresses</th>
                    </tr>
                </thead>
                <tbody>
                    ${items.map(i => `
                        <tr>
                            <td>${value(i.interface)}</td>
                            <td>${value(i.status)}</td>
                            <td>${Array.isArray(i.addresses)
                                ? i.addresses.map(a => `${a.family}: ${a.address}`).join("<br>")
                                : value(i.addresses)}
                            </td>
                        </tr>
                    `).join("")}
                </tbody>
            </table>
        </div>
    `;
}


function advancedCard(title, obj) {
    return `
        <div class="data-card">
            <h4>${title}</h4>
            <div class="metric-grid">
                ${Object.entries(obj || {}).filter(([k]) => !String(k).includes("details")).map(([k, v]) => metric(k, v)).join("")}
            </div>
            ${Object.entries(obj || {}).filter(([k]) => String(k).includes("details") || String(k).includes("interfaces")).map(([k, v]) => `
                <details>
                    <summary>${k.replaceAll("_", " ")}</summary>
                    <pre>${value(v)}</pre>
                </details>
            `).join("")}
        </div>
    `;
}
