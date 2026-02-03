console.log('>>> main.js LOADED <<<');

const APP_EL = document.getElementById('app');
const PAGE_TITLE = document.getElementById('page-title');

let GLOBAL_DATA = null;
let CURRENT_SORT = 'date-desc'; // date-desc, date-asc, name-asc, name-desc

// EARLY GLOBAL STUBS - will be replaced with real implementations later
// This ensures onclick handlers in HTML can find these functions
window.openFile = function (path) { console.log('openFile stub:', path); };
window.renderInsightView = function (name) { console.log('renderInsightView stub:', name); };
window.renderDashboard = function () { console.log('renderDashboard stub'); };
window.renderCategory = function (cat) { console.log('renderCategory stub:', cat); };
window.updateContext = function (v) { console.log('updateContext stub:', v); };

async function init() {
    try {
        const res = await fetch('/data.json');
        if (!res.ok) throw new Error("Failed to load data.json");
        GLOBAL_DATA = await res.json();

        updateSidebarCounts();
        updateSidebarCounts();

        // Check for deep link
        const path = window.location.pathname;
        if (path && path.length > 1 && !path.endsWith('/index.html')) {
            // Remove leading slash
            const relPath = path.substring(1);
            if (relPath.endsWith('.md')) {
                console.log("Restoring deep link:", relPath);
                openFile(relPath);
            } else {
                // Folder logic? Harder without routing mapping. 
                // For now, default to dashboard but maybe try to open it if logic existed.
                renderDashboard();
            }
        } else {
            renderDashboard();
        }

    } catch (e) {
        console.error(e);
        APP_EL.innerHTML = `<div style="color:red">Error loading Knowledge Base data: ${e.message}</div>`;
    }
}

function updateSidebarCounts() {
    if (!GLOBAL_DATA) return;
    const s = GLOBAL_DATA.stats.para_breakdown;
    document.getElementById('count-projects').textContent = s.projects || 0;
    document.getElementById('count-areas').textContent = s.areas || 0;
    document.getElementById('count-resources').textContent = s.resources || 0;
    document.getElementById('count-archives').textContent = s.archives || 0;
}

function renderDashboard() {
    PAGE_TITLE.textContent = "Dashboard";
    const { stats, native_projects } = GLOBAL_DATA;

    const nativeProjList = Object.entries(native_projects || {}).map(([id, data]) => ({ id, ...data }));
    const topProjects = nativeProjList.sort((a, b) => b.chat_count - a.chat_count).slice(0, 15);

    let html = `
    <div class="stats-grid">
        <div class="stat-card">
            <div class="stat-value">${stats.total_files}</div>
            <div class="stat-label">Total Conversations</div>
        </div>
        <div class="stat-card" style="background: linear-gradient(135deg, #6C5DD3, #8B5CF6); color: white;">
            <div class="stat-value" style="color: white">${nativeProjList.length}</div>
            <div class="stat-label" style="color: rgba(255,255,255,0.8)">Active Projects</div>
            <style>.stat-card:nth-child(2)::after{background:none !important}</style>
        </div>
        <div class="stat-card">
            <div class="stat-value">${stats.para_breakdown.projects}</div>
            <div class="stat-label">Project Folders</div>
        </div>
    </div>

    <div style="display: grid; grid-template-columns: 2fr 1fr; gap: 24px; margin-bottom: 30px;">
        <!-- Chart Section -->
        <div style="background: white; padding: 24px; border-radius: 16px; box-shadow: var(--card-shadow); display: flex; flex-direction: column;">
             <div style="margin-bottom: 12px; font-weight: 600; font-size: 1rem; color: var(--text-primary); font-family: 'Outfit', sans-serif;">Chat Trends</div>
             <div style="flex: 1; min-height: 200px; position: relative;">
                <canvas id="dashboardChart"></canvas>
             </div>
        </div>

        <!-- Quick Categories -->
        <div class="quick-cats-grid">
            <div class="quick-cat-card" style="background: #EEF2FF; color: #4338CA;" onclick="renderCategory('projects')">
                <div>
                    <div class="quick-cat-title">📂 Projects</div>
                    <div class="quick-cat-meta">${stats.para_breakdown.projects} Folders</div>
                </div>
                <div style="font-size: 1.2rem; opacity: 0.5;">›</div>
            </div>
            <div class="quick-cat-card" style="background: #FDF4FF; color: #A21CAF;" onclick="renderCategory('areas')">
                <div>
                    <div class="quick-cat-title">🏢 Areas</div>
                    <div class="quick-cat-meta">${stats.para_breakdown.areas} Folders</div>
                </div>
                <div style="font-size: 1.2rem; opacity: 0.5;">›</div>
            </div>
            <div class="quick-cat-card" style="background: #ECFDF5; color: #047857;" onclick="renderCategory('resources')">
                <div>
                    <div class="quick-cat-title">📚 Resources</div>
                    <div class="quick-cat-meta">${stats.para_breakdown.resources} Folders</div>
                </div>
                <div style="font-size: 1.2rem; opacity: 0.5;">›</div>
            </div>
        </div>
    </div>

    <div class="section-title">Top Identified Projects</div>
    <div class="projects-grid">
        ${topProjects.map(p => `
            <div class="project-card" onclick="renderProject('${p.id}')">
                <div class="project-header">
                    <div class="project-icon">${p.name.substring(0, 2)}</div>
                    <div style="text-align:right">
                        <div style="font-weight:bold; color:var(--accent-color)">${p.chat_count}</div>
                        <div style="font-size:0.75rem; color:var(--text-secondary)">Chats</div>
                    </div>
                </div>
                <div class="project-title" style="white-space: nowrap; overflow: hidden; text-overflow: ellipsis;">${p.name}</div>
                <div class="project-meta">${p.files ? p.files.length : 0} Linked Files</div>
            </div>
        `).join('')}
    </div>
    
    <!-- Old Categories (Removed/Replaced by Quick Categories above) -->
    `;

    APP_EL.innerHTML = html;

    // Load and render chart
    loadDashboardChart();

    // Hide context sidebar on dashboard
    const sb = document.getElementById('context-sidebar');
    if (sb) sb.classList.add('hidden');
}

async function loadDashboardChart() {
    try {
        // reuse evolution data
        const res = await fetch('/content/_meta/evolution.json');
        if (!res.ok) return;
        const data = await res.json();

        // Wait for element
        const canvas = document.getElementById('dashboardChart');
        if (!canvas) return;

        // Wait for global Chart
        if (typeof Chart === 'undefined') {
            setTimeout(loadDashboardChart, 500);
            return;
        }

        const ctx = canvas.getContext('2d');
        const timeline = data.timeline || [];

        // Global font
        Chart.defaults.font.family = "'Inter', sans-serif";

        // Simplify for dashboard (last 10 quarters or similar)
        const recent = timeline.slice(-12);

        new Chart(ctx, {
            type: 'bar',
            data: {
                labels: recent.map(t => t.quarter),
                datasets: [
                    {
                        label: 'Avg Response Length',
                        data: recent.map(t => t.avg_ai_len),
                        backgroundColor: '#6C5DD3',
                        borderRadius: 6,
                        barThickness: 12
                    },
                    {
                        label: 'User Msg Length',
                        data: recent.map(t => t.avg_user_len),
                        backgroundColor: '#FF754C',
                        borderRadius: 6,
                        barThickness: 12
                    }
                ]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { display: true, position: 'top', align: 'end', labels: { boxWidth: 10, usePointStyle: true } },
                },
                scales: {
                    y: { display: false, grid: { display: false } },
                    x: { grid: { display: false }, ticks: { font: { size: 10 } } }
                },
                layout: { padding: 0 }
            }
        });

    } catch (e) {
        console.error("Chart load failed", e);
    }
}

function getSortControls(currentView, args) {
    return `
    <div style="margin-bottom: 20px; display:flex; gap:10px; align-items:center;">
        <span style="color:var(--text-secondary)">Sort by:</span>
        <select onchange="changeSort(this.value, '${currentView}', '${args}')" style="padding:8px; border-radius:8px; border:1px solid #ddd;">
            <option value="date-desc" ${CURRENT_SORT === 'date-desc' ? 'selected' : ''}>Newest First</option>
            <option value="date-asc" ${CURRENT_SORT === 'date-asc' ? 'selected' : ''}>Oldest First</option>
            <option value="name-asc" ${CURRENT_SORT === 'name-asc' ? 'selected' : ''}>Name (A-Z)</option>
        </select>
    </div>`;
}

const SEARCH_API_URL = 'http://localhost:8000/api/search';
let searchTimeout = null;

async function handleSearch(e) {
    const query = e.target.value;
    if (searchTimeout) clearTimeout(searchTimeout);

    if (query.length < 2) {
        if (query.length === 0) renderDashboard();
        return;
    }

    searchTimeout = setTimeout(() => searchConversations(query), 300);
}

async function searchConversations(query) {
    if (!query) return;

    APP_EL.innerHTML = `<div class="loading">Searching for "${query}"...</div>`;

    try {
        const res = await fetch(`${SEARCH_API_URL}?q=${encodeURIComponent(query)}`);
        if (!res.ok) throw new Error("Search API error");
        const results = await res.json();
        renderSearchResults(results, query);
    } catch (e) {
        console.error(e);
        // Fallback or error message
        APP_EL.innerHTML = `<div style="color:red; padding:20px">
            Search backend not reachable. Make sure api/search_api.py is running.<br>
            <code>python api/search_api.py</code>
        </div>`;
    }
}

function renderSearchResults(results, query) {
    PAGE_TITLE.textContent = `Search: "${query}"`;

    if (results.length === 0) {
        APP_EL.innerHTML = `<div style="padding:20px">No results found for "${query}"</div>
        <button onclick="renderDashboard()" class="back-btn">Back to Dashboard</button>`;
        return;
    }

    let html = `<div class="file-list">`;
    results.forEach(item => {
        // Highlight query in snippet if possible (FTS5 already does this with <mark>)
        html += `
        <div class="file-item" onclick="openFile('${safeStr(item.path)}')">
            <span class="file-icon">🔍</span>
            <div style="flex:1">
                <div class="file-name">${item.title}</div>
                <div style="font-size:0.8rem; color:#666; margin-top:4px">${item.snippet}</div>
                <div style="font-size:0.75rem; color:var(--text-secondary); margin-top:4px">
                    ${item.date || ''} • ${item.category}
                </div>
            </div>
        </div>`;
    });
    html += `</div>`;
    html += `<button onclick="renderDashboard()" class="back-btn">← Clear Search</button>`;

    APP_EL.innerHTML = html;
}

// Global expose
window.changeSort = (val, view, args) => {
    CURRENT_SORT = val;
    if (view === 'category') renderCategory(args);
    if (view === 'folder') {
        const [cat, fol] = args.split('|');
        renderFolder(cat, fol);
    }
    if (view === 'project') renderProject(args);
};

function sortFiles(files) {
    return files.sort((a, b) => {
        if (CURRENT_SORT === 'name-asc') return a.name.localeCompare(b.name);
        if (CURRENT_SORT === 'date-desc') {
            const dA = a.date ? new Date(a.date) : new Date(0);
            const dB = b.date ? new Date(b.date) : new Date(0);
            return dB - dA;
        }
        if (CURRENT_SORT === 'date-asc') {
            const dA = a.date ? new Date(a.date) : new Date(0);
            const dB = b.date ? new Date(b.date) : new Date(0);
            return dA - dB;
        }
        return 0;
    });
}

function renderProject(projectId) {
    const project = GLOBAL_DATA.native_projects[projectId];
    if (!project) return;

    PAGE_TITLE.textContent = project.name;

    const files = sortFiles(project.files || []);

    let html = getSortControls('project', projectId);

    if (files.length === 0) {
        html += `<div>No linked markdown files found for this project.</div>`;
    } else {
        html += `<div class="file-list">`;
        files.forEach(file => {
            html += `
            <div class="file-item" onclick="openFile('${safeStr(file.path)}')">
                <span class="file-icon">📄</span>
                <div style="flex:1">
                    <div class="file-name">${file.name}</div>
                    <div style="font-size:0.8rem; color:var(--text-secondary)">${file.date || '-'}</div>
                </div>
            </div>`;
        });
        html += `</div>`;
    }

    html += `<button onclick="renderDashboard()" class="back-btn">← Back to Dashboard</button>`;
    APP_EL.innerHTML = html;
}

function safeStr(str) {
    if (!str) return '';
    return str.replace(/'/g, "\\'").replace(/"/g, '&quot;');
}

function renderCategory(categoryKey) {
    const items = GLOBAL_DATA.structure[categoryKey];
    PAGE_TITLE.textContent = categoryKey.charAt(0).toUpperCase() + categoryKey.slice(1);

    let html = `<div class="projects-grid">`;

    items.forEach(item => {
        if (item.type === 'folder') {
            html += `
            <div class="project-card" onclick="renderFolder('${categoryKey}', '${safeStr(item.name)}')">
                <div class="project-title">${item.name}</div>
                <div class="project-meta">${item.count} Files - Click to browse</div>
            </div>
            `;
        } else {
            html += `
            <div class="project-card" onclick="openFile('${safeStr(item.path)}')">
                <div class="project-title">${item.name}</div>
                <div class="project-meta">Single File</div>
            </div>
            `;
        }
    });

    html += `</div>`;
    html += `<button onclick="renderDashboard()" class="back-btn">← Back to Dashboard</button>`;

    APP_EL.innerHTML = html;

    // Update context sidebar
    if (typeof updateContext === 'function') updateContext(categoryKey);
}

function renderFolder(categoryKey, folderName) {
    const items = GLOBAL_DATA.structure[categoryKey];
    const folder = items.find(i => i.name === folderName);

    if (!folder || !folder.files) return;

    PAGE_TITLE.textContent = folderName;

    const files = sortFiles(folder.files || []);

    let html = getSortControls('folder', `${categoryKey}|${safeStr(folderName)}`);
    html += `<div class="file-list">`;

    files.forEach(file => {
        html += `
        <div class="file-item" onclick="openFile('${safeStr(file.path)}')">
            <span class="file-icon">📄</span>
            <div style="flex:1">
                <div class="file-name">${file.name}</div>
                <div style="font-size:0.8rem; color:var(--text-secondary)">${file.date || ''}</div>
            </div>
        </div>
        `;
    });

    html += `</div>`;
    html += `<button onclick="renderCategory('${categoryKey}')" class="back-btn">← Back to ${categoryKey}</button>`;
    html += `<button onclick="renderDashboard()" class="back-btn" style="margin-left:10px">← Dashboard</button>`;

    APP_EL.innerHTML = html;

    // Update context sidebar
    if (typeof updateContext === 'function') updateContext(categoryKey);
}

async function openFile(relativePath) {
    // Show loading
    APP_EL.innerHTML = `<div class="loading">Loading file...</div>`;

    let text = null;

    // Strategy 1: Try Fast SQLite API
    try {
        const apiUrl = 'http://localhost:8000/api/file'; // Direct API
        const res = await fetch(`${apiUrl}?path=${encodeURIComponent(relativePath)}`);
        if (res.ok) {
            const data = await res.json();
            if (data.content) {
                console.log("Loaded via Multi-Threaded SQLite API ⚡");
                text = data.content;
            }
        }
    } catch (e) {
        console.warn("API load failed, falling back to static fetch", e);
    }

    // Strategy 2: Static File Fetch (Fallback)
    if (!text) {
        const url = '/content/' + relativePath;
        try {
            console.log("Loading via Static Fetch...");
            const res = await fetch(url);

            // Check for HTML fallback (SPA issue)
            const cType = res.headers.get('content-type');
            if (cType && cType.includes('text/html')) {
                throw new Error("File not found (received HTML fallback)");
            }

            if (!res.ok) throw new Error(`File not found (${res.status})`);
            text = await res.text();

            // Double check for doctype just in case
            if (text.trim().toLowerCase().startsWith('<!doctype html')) {
                throw new Error("File not found (received HTML content)");
            }

        } catch (e) {
            console.error(e);
            APP_EL.innerHTML = `<div style="color:red; padding:20px">
                <h3>Error loading file</h3>
                <p>${e.message}</p>
                <small>URL tried: ${url}</small>
            </div>
            <button onclick="renderDashboard()" class="back-btn" style="margin:20px">Back to Dashboard</button>`;
            return;
        }
    }

    // Render Markdown
    renderMarkdownView(relativePath, text);
}

function renderMarkdownView(path, markdown) {
    // Extract filename for title
    const filename = path.split('/').pop().replace('.md', '').replace(/_/g, ' ');
    PAGE_TITLE.textContent = filename;

    // Simple frontmatter stripping (optional, marked usually handles it ok but cleaner to remove)
    const cleanMarkdown = markdown.replace(/^---[\s\S]*?---\n/, '');

    const htmlContent = marked.parse(cleanMarkdown);

    let backBtn = `<button onclick="renderDashboard()" class="back-btn">← Back to Dashboard</button>`;

    // Try to provide a better back button if we know context?
    // Hard without routing stack. Default to Dashboard is safe.

    APP_EL.innerHTML = `
        <div class="markdown-container">
            <div class="markdown-content">
                ${htmlContent}
            </div>
            ${backBtn}
        </div>
    `;

    // Intercept internal links to fix relative path resolution
    const links = APP_EL.querySelectorAll('.markdown-content a');
    links.forEach(link => {
        const href = link.getAttribute('href');
        if (!href) return;
        if (!href.match(/^(http|https|mailto:|#)/)) {
            link.onclick = (e) => {
                e.preventDefault();
                console.log("Intercepted internal link:", href);
                const target = href.startsWith('/') ? href.substring(1) : href;
                openFile(target);
            };
        }
    });

    // Scroll to top
    document.querySelector('.main-content').scrollTop = 0;

    // Update context sidebar
    if (typeof updateContext === 'function') updateContext(path);
}

// NEW: Insight View with Charts + Lazy Loading
let currentMarkdownLines = [];
let currentMarkdownIndex = 0;

async function renderInsightView(name) {
    PAGE_TITLE.textContent = name.replace(/-/g, ' ').replace(/\b\w/g, l => l.toUpperCase());

    APP_EL.innerHTML = `<div class="loading">Loading insight data...</div>`;

    try {
        // Load JSON data
        const jsonRes = await fetch(`/content/_meta/${name}.json`);

        if (!jsonRes.ok) {
            // No JSON found → graceful degradation to raw Markdown
            console.warn(`No JSON for ${name}, loading markdown details directly.`);
            await loadInsightDetails(name);
            // Add fallback back button since the one inside renderInsightView won't be rendered
            const fallbackBackBtn = document.createElement('button');
            fallbackBackBtn.className = 'back-btn';
            fallbackBackBtn.textContent = '← Back to Dashboard';
            fallbackBackBtn.onclick = renderDashboard;
            fallbackBackBtn.style.marginTop = '20px';

            // Check if we are in details container or root
            const detailsParams = document.getElementById('detailsContainer');
            if (detailsParams) {
                APP_EL.appendChild(fallbackBackBtn);
            } else {
                // If loadInsightDetails replaced APP_EL content (it doesn't, it fills #detailsContainer, wait..)
                // loadInsightDetails expects #detailsContainer to exist. 
                // The current implementation of loadInsightDetails EXPECTS #detailsContainer to be in the DOM.
                // So we must render the container first if we fallback!

                APP_EL.innerHTML = `
                <div class="section-title">${PAGE_TITLE.textContent} (Detail View)</div>
                <div id="detailsContainer"></div>
                `;
                await loadInsightDetails(name);
                APP_EL.innerHTML += `<button onclick="renderDashboard()" class="back-btn" style="margin-top:20px">← Back to Dashboard</button>`;
            }
            return;
        }

        const data = await jsonRes.json();

        // Render chart based on insight type
        let chartHtml = '<canvas id="insightChart" style="max-height: 400px; margin: 20px 0;"></canvas>';

        let html = `
            <div style="background: white; padding: 20px; border-radius: 12px; margin-bottom: 20px;">
                ${chartHtml}
            </div>
            <button onclick="loadInsightDetails('${name}')" class="back-btn" style="margin-bottom: 20px;">
                📄 Details anzeigen
            </button>
            <div id="detailsContainer"></div>
            <button onclick="renderDashboard()" class="back-btn">← Back to Dashboard</button>
        `;

        APP_EL.innerHTML = html;

        // Render appropriate chart
        const canvas = document.getElementById('insightChart');
        const ctx = canvas.getContext('2d');

        if (name === 'collaboration-analysis') {
            new Chart(ctx, {
                type: 'doughnut',
                data: {
                    labels: Object.keys(data.style_counts),
                    datasets: [{
                        data: Object.values(data.style_counts),
                        backgroundColor: ['#FF6384', '#36A2EB', '#FFCE56', '#4BC0C0', '#9966FF']
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        title: { display: true, text: 'AI Collaboration Styles' }
                    }
                }
            });
        } else if (name === 'evolution' || name === 'thinking-evolution') {
            const timeline = data.timeline || [];
            new Chart(ctx, {
                type: 'line',
                data: {
                    labels: timeline.map(t => t.quarter),
                    datasets: name === 'evolution' ? [
                        {
                            label: 'User Message Length',
                            data: timeline.map(t => t.avg_user_len),
                            borderColor: '#36A2EB',
                            tension: 0.3
                        },
                        {
                            label: 'AI Response Length',
                            data: timeline.map(t => t.avg_ai_len),
                            borderColor: '#FF6384',
                            tension: 0.3
                        }
                    ] : [
                        {
                            label: 'Technisch',
                            data: timeline.map(t => t.styles?.Technisch || 0),
                            borderColor: '#36A2EB',
                            tension: 0.3
                        },
                        {
                            label: 'Strategisch',
                            data: timeline.map(t => t.styles?.Strategisch || 0),
                            borderColor: '#FF6384',
                            tension: 0.3
                        },
                        {
                            label: 'Kreativ',
                            data: timeline.map(t => t.styles?.Kreativ || 0),
                            borderColor: '#FFCE56',
                            tension: 0.3
                        }
                    ]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        title: { display: true, text: name === 'evolution' ? 'Message Length Evolution' : 'Thinking Style Evolution' }
                    }
                }
            });
        } else if (name === 'decision-patterns') {
            new Chart(ctx, {
                type: 'pie',
                data: {
                    labels: Object.keys(data.style_counts),
                    datasets: [{
                        data: Object.values(data.style_counts),
                        backgroundColor: ['#FF6384', '#36A2EB', '#FFCE56', '#4BC0C0']
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        title: { display: true, text: 'Decision Patterns Distribution' }
                    }
                }
            });
        } else {
            // Fallback: Just show summary stats
            canvas.remove();
        }

    } catch (e) {
        console.error(e);
        APP_EL.innerHTML = `<div style="color:red; padding:20px">Error loading insight: ${e.message}</div>
            <button onclick="renderDashboard()" class="back-btn">Back to Dashboard</button>`;
        return;
    }

    // Update context sidebar
    if (typeof updateContext === 'function') updateContext(name);
}

// Lazy load full markdown details
async function loadInsightDetails(name) {
    const container = document.getElementById('detailsContainer');
    container.innerHTML = '<div class="loading">Loading details...</div>';

    try {
        const res = await fetch(`/content/_meta/${name}.md`);
        if (!res.ok) throw new Error(`Markdown not found: ${res.status}`);

        const text = await res.text();
        const cleanMarkdown = text.replace(/^---[\s\S]*?---\n/, '');

        // Split into lines for pagination
        currentMarkdownLines = cleanMarkdown.split('\n');
        currentMarkdownIndex = 0;

        renderMarkdownChunk(container);

    } catch (e) {
        console.error(e);
        container.innerHTML = `<div style="color:red">Error loading details: ${e.message}</div>`;
    }
}

// Render markdown in chunks (200 lines at a time)
function renderMarkdownChunk(container) {
    const chunkSize = 200;
    const end = Math.min(currentMarkdownIndex + chunkSize, currentMarkdownLines.length);
    const chunk = currentMarkdownLines.slice(currentMarkdownIndex, end).join('\n');

    const htmlContent = marked.parse(chunk);

    if (currentMarkdownIndex === 0) {
        container.innerHTML = `<div class="markdown-content">${htmlContent}</div>`;
    } else {
        container.querySelector('.markdown-content').innerHTML += htmlContent;
    }

    currentMarkdownIndex = end;

    // Add "Load More" button if needed
    const existingBtn = container.querySelector('.load-more-btn');
    if (existingBtn) existingBtn.remove();

    if (currentMarkdownIndex < currentMarkdownLines.length) {
        const remaining = currentMarkdownLines.length - currentMarkdownIndex;
        const btn = document.createElement('button');
        btn.className = 'back-btn load-more-btn';
        btn.textContent = `📄 ${remaining} weitere Zeilen laden...`;
        btn.onclick = () => renderMarkdownChunk(container);
        container.appendChild(btn);
    }
}

// --- Context / Help System ---


function updateContext(viewId) {
    try {
        console.log('[Context] called with:', viewId);

        const sidebar = document.getElementById('context-sidebar');
        const elTitle = document.getElementById('ctx-title');
        const elText = document.getElementById('context-text');
        const elIcon = document.getElementById('ctx-icon');
        const elSource = document.getElementById('ctx-source');

        if (!sidebar || !elTitle || !elText || !elIcon) {
            // console.log('[Context] Missing elements');
            return;
        }

        // Dashboard: hide sidebar
        if (viewId === 'dashboard') {
            sidebar.classList.add('hidden');
            return;
        }

        // All other views: show sidebar
        sidebar.classList.remove('hidden');

        // Simple mapping
        const vLower = (viewId || '').toLowerCase();
        let title = 'Knowledge Base';
        let icon = '💡';
        let text = 'Navigate through your AI interactions.';
        let source = '';

        if (vLower.includes('project')) {
            title = 'Active Projects';
            icon = '🚀';
            text = 'Hier finden Sie alle <b>laufenden Projekte</b>, die ein konkretes Ziel und eine Deadline haben.<br><br>Diese Ordner sind oft direkt mit <b>Custom-GPTs (Gizmos)</b> verknüpft, um spezifische Aufgaben zu unterstützen.';
            source = '1-Projects/ + project-mapping.json';
        } else if (vLower.includes('area')) {
            title = 'Areas of Responsibility';
            icon = '🏗️';
            text = 'Dies sind Ihre <b>permanenten Verantwortungsbereiche</b> wie Gesundheit, Finanzen oder Haushalt.<br><br>Im Gegensatz zu Projekten haben sie kein Enddatum, sondern erfordern kontinuierliche Aufmerksamkeit.';
            source = 'Folders in 2-Areas/';
        } else if (vLower.includes('resource')) {
            title = 'Resource Library';
            icon = '📚';
            text = 'Eine Sammlung von nützlichem <b>Referenzmaterial</b>, Anleitungen, Code-Snippets und Tools.<br><br>Hier speichern Sie Wissen, das projektübergreifend relevant ist und langfristig aufbewahrt werden soll.';
            source = 'Folders in 3-Resources/';
        } else if (vLower.includes('archive')) {
            title = 'Archives';
            icon = '📦';
            text = 'Das Archiv enthält <b>abgeschlossene Projekte</b> und inaktive Themen.<br><br>Es dient als historisches Gedächtnis, auf das Sie jederzeit zurückgreifen können, ohne die aktive Ansicht zu überladen.';
            source = 'Folders in 4-Archives/';
        } else if (vLower.includes('prompt')) {
            title = 'Best Prompts';
            icon = '✨';
            text = 'Diese Ansicht zeigt Ihre <b>effektivsten System-Prompts</b> und Frameworks.<br><br>Ein Script scannt Ihre Chats nach häufig genutzten Anweisungen, damit Sie erfolgreiche Muster wiederverwenden können.';
            source = 'extract_prompts.py → best-prompts.json';
        } else if (vLower.includes('evolution')) {
            title = 'Evolution Timeline';
            icon = '📈';
            text = 'Visualisierung Ihrer <b>Nutzungsstatistiken</b> über die Zeit.<br><br>Die Grafik zeigt, wie sich die Länge Ihrer Anfragen und der KI-Antworten verändert hat – ein Indikator für komplexere Aufgabenstellungen.';
            source = 'analyze_evolution.py → evolution.json';
        } else if (vLower.includes('topic')) {
            title = 'Topic Frequency';
            icon = '☁️';
            text = 'Eine <b>Word-Cloud-Analyse</b> Ihrer häufigsten Gesprächsthemen.<br><br>Basierend auf NLP-Algorithmen, die Schlüsselwörter aus allen Konversationen extrahieren, gewichten und visualisieren.';
            source = 'analyze_topics.py → topic-frequency.json';
        } else if (vLower.includes('decision-pattern')) {
            title = 'Decision Patterns';
            icon = '⚖️';
            text = 'Eine automatisierte Klassifizierung Ihrer <b>Entscheidungsfindung</b>.<br><br>Das System erkennt, ob Sie eher strategisch, analytisch oder intuitiv entscheiden, und visualisiert diese Verteilung als Chart.';
            source = 'analyze_decision_patterns.py → decision-patterns.json';
        } else if (vLower.includes('decision')) {
            title = 'Decision Log';
            icon = '⚖️';
            text = 'Konsolidierte Liste aller <b>extrahierten Entscheidungen</b> aus Ihren Chats.<br><br>Dient als schnelles Nachschlagewerk für getroffene Beschlüsse und deren Begründungen.';
            source = 'extract_decisions.py → decision-log.md';
        } else if (vLower.includes('thinking')) {
            title = 'Thinking Evolution';
            icon = '🧠';
            text = 'Analyse Ihres <b>Denk- und Fragestils</b> im Zeitverlauf.<br><br>Beobachten Sie, wie sich Ihre Interaktion von rein technischen Fragen hin zu strategischer Planung oder kreativem Brainstorming entwickelt hat.';
            source = 'analyze_thinking.py → thinking-evolution.json';
        } else if (vLower.includes('collaboration') || vLower.includes('collab')) {
            title = 'AI Collaboration';
            icon = '🤝';
            text = 'Wie arbeiten Sie mit der KI zusammen?<br><br>Diese Analyse unterscheidet zwischen verschiedenen Rollen der KI: Als <b>Werkzeug</b> (Ausführer), als <b>Sparringspartner</b> (Diskussion) oder als <b>Mentor</b> (Lehrer).';
            source = 'analyze_collaboration.py → collaboration-analysis.json';
        } else if (vLower.includes('cross-ref')) {
            title = 'Cross References';
            icon = '🔗';
            text = 'Ein Netzwerk-Graph Ihrer Projekte: Welche Dateien und Ordner <b>erwähnen sich gegenseitig</b>?<br><br>Hilft dabei, verborgene Zusammenhänge und Abhängigkeiten zwischen verschiedenen Themen zu erkennen.';
            source = 'find_cross_refs.py → cross-references.md';
        } else if (vLower.includes('pattern')) {
            title = 'Patterns';
            icon = '🧩';
            text = 'Erkannte <b>wiederkehrende Muster</b> in Ihrer Arbeit.<br><br>Das System identifiziert implizite Tutorials, Best Practices und Routinen, die sich aus Ihren wiederholten Anfragen ergeben.';
            source = 'extract_patterns.py → patterns.md';
        } else if (vLower.endsWith('.md')) {
            title = 'Conversation View';
            icon = '📄';
            text = 'Detailansicht einer <b>einzelnen ChatGPT-Konversation</b>.<br><br>Der Inhalt wurde aus dem ursprünglichen JSON-Export in lesbares Markdown konvertiert und lokal gespeichert.';
            source = 'Original .md Datei aus Knowledge Base';
        }

        // Apply
        elTitle.textContent = title;
        elIcon.textContent = icon;
        elText.innerHTML = text; // Changed to innerHTML to support <br> and <b>
        if (elSource) {
            elSource.textContent = source ? 'Source: ' + source : '';
            elSource.style.display = source ? 'block' : 'none';
        }

        console.log('[Context] Updated to:', title);
    } catch (err) {
        console.error('[Context] Error:', err);
    }
}

// Global expose with Context Hooks (NO RECURSION)
window.renderDashboard = () => {
    renderDashboard();
    updateContext('dashboard');
};
window.renderCategory = (cat) => {
    renderCategory(cat);
    updateContext(cat);
};
window.renderFolder = (cat, fol) => {
    // Adapter for 2 arguments
    renderFolder(cat, fol);

    // Guess context from category
    if (cat) {
        if (cat.toLowerCase().includes('project')) updateContext('projects');
        else if (cat.toLowerCase().includes('area')) updateContext('areas');
        else updateContext('default');
    } else {
        updateContext('default');
    }
};
window.renderProject = (gId) => {
    renderProject(gId);
    updateContext('projects');
};
window.openFile = (path) => {
    openFile(path);
    updateContext(path);
};
window.renderInsightView = (view) => {
    renderInsightView(view);
    updateContext(view);
};
window.loadInsightDetails = loadInsightDetails;
window.handleSearch = handleSearch;
window.updateContext = updateContext;

// Initial Context
updateContext('dashboard');

// Search listener
const searchInput = document.querySelector('.search-bar');
if (searchInput) {
    searchInput.addEventListener('keyup', handleSearch);
    searchInput.removeAttribute('disabled');
    searchInput.placeholder = "Search 1000+ chats...";
}

// Nav listeners
document.querySelectorAll('.nav-item[data-view]').forEach(el => {
    el.addEventListener('click', (e) => {
        e.preventDefault();
        const view = el.getAttribute('data-view');

        document.querySelectorAll('.nav-item').forEach(n => n.classList.remove('active'));
        el.classList.add('active');

        if (view === 'dashboard') window.renderDashboard();
        else window.renderCategory(view);
    });
});

init();
