# ChatGPT Archive Knowledge Base

A comprehensive system for converting, organizing, and exploring ChatGPT conversation exports using the PARA method (Projects, Areas, Resources, Archives).

## 🎯 Project Purpose

This project transforms raw ChatGPT JSON exports into a structured, searchable knowledge base with:

- **Markdown Conversion**: Converts `conversations.json` to readable `.md` files
- **PARA Organization**: Categorizes conversations into Projects, Areas, Resources, Archives
- **Meta Analysis**: Extracts patterns, decisions, cross-references, and summaries
- **Interactive Dashboard**: Web-based explorer for browsing and viewing content

## 📁 Project Structure

```
chatgpt-archiv/
├── archiv.2026 02 02/          # Raw ChatGPT export data
│   └── conversations.json      # Original export file
│
├── converter/                   # Markdown conversion tool (external)
│   ├── chatgpt_json_to_markdown.py
│   ├── config.json
│   └── ...
│
├── scripts/                     # Python automation scripts
│   ├── categorize_para.py       # PARA categorization logic
│   ├── build_indexes.py         # Chronological & topic indexes
│   ├── generate_summaries.py    # AI-generated summaries
│   ├── extract_decisions.py     # Decision extraction
│   ├── extract_patterns.py      # Pattern/tutorial detection
│   ├── find_cross_refs.py       # Cross-reference analysis
│   ├── analyze_collaboration.py # Collaboration style analysis
│   ├── generate_gizmo_mapping.py# GPT project identification
│   ├── generate_dashboard_data.py# Dashboard data generation
│   └── build_search_index.py    # SQLite FTS5 search index ⚡ NEW
│
├── api/                          # FastAPI Backend ⚡ NEW
│   └── search_api.py             # Search & file endpoints
│
├── knowledge-base/              # Organized output
│   ├── 1-Projects/              # Active project conversations
│   ├── 2-Areas/                 # Ongoing area discussions
│   ├── 3-Resources/             # Reference material
│   ├── 4-Archives/              # Completed/inactive
│   ├── _meta/                   # Generated metadata
│   │   ├── chronological.md     # Time-sorted index
│   │   ├── topic-index.md       # Topic-based index
│   │   ├── decision-log.md      # Extracted decisions
│   │   ├── patterns.md          # Tutorials & patterns
│   │   ├── cross-references.md  # Inter-project links
│   │   ├── summaries.md         # AI summaries
│   │   ├── stats.md             # Statistics
│   │   ├── project-mapping.json # GPT project mapping
│   │   └── search.db            # SQLite FTS5 index ⚡ NEW
│   ├── _raw/                    # Uncategorized raw markdown
│   └── dashboard/               # Interactive web dashboard
│       ├── src/
│       │   ├── main.js          # Dashboard logic
│       │   └── style.css        # Styling
│       ├── public/
│       │   ├── data.json        # Dashboard data
│       │   └── content/         # Symlink to knowledge-base
│       └── index.html
│
├── venv/                        # Python virtual environment
│
├── run_conversion.ps1           # Conversion workflow script
├── run_categorization.ps1       # PARA categorization script
├── run_phase2.ps1               # Meta-analysis script
├── run_indexing.ps1             # Index generation script
├── run_search.ps1               # Search API starter ⚡ NEW
├── setup.ps1                    # Environment setup
│
├── .gitignore
└── AGENT.md                     # AI agent instructions
```

## ⚙️ Phase 1: Conversion & Categorization Assumptions

This section documents all decisions and assumptions made during the initial data processing. **Important for future exports!**

### Converter Configuration (`converter/config.json`)

| Setting | Value | Description |
|---------|-------|-------------|
| `input_mode` | `directory` | Reads entire export folder |
| `organization_mode` | `hybrid` | Combines date + starred/archived folders |
| `use_frontmatter` | `true` | Adds YAML metadata to each .md file |
| `file_name_format` | `{title}` | Files named by conversation title |
| `date_format` | `%Y-%m-%d %H:%M:%S` | Timestamp format in frontmatter |
| `use_obsidian_callouts` | `true` | Obsidian-compatible formatting |
| `skip_empty_messages` | `true` | Ignores empty user/assistant turns |
| `separate_assets_by_type` | `true` | Images/files in separate folders |

**Output Path:** `knowledge-base/_raw/` (before PARA categorization)

### PARA Categorization Rules (`scripts/categorize_para.py`)

The script uses **keyword matching** to assign each conversation to a category. Keywords are matched against:
1. Conversation title (weighted 3x)
2. First 5000 characters of content

#### Keyword Mapping

**1-Projects** (Active work with defined outcomes):
| Subfolder | Keywords |
|-----------|----------|
| Smoobu-App | smoobu, booking, guest, reservation, turnover, calendar, cloudflare, hono, d1, ssr, pms |
| MRI-Explorer | mri, dicom, viewer, usb, medical, image, series, study, patient |
| Kita-de | kita, amazon, affiliate, revenue, einnahmen |
| Coding-General | python, typescript, react, code, function, class, git, script, api |

**2-Areas** (Ongoing responsibilities):
| Subfolder | Keywords |
|-----------|----------|
| Business | steuer, finance, invest, gmbh, umsatz, invoice, rechnung, business, money, cost |
| Health | blutwerte, arzt, medizin, krank, schmerzen, diagnosis, health, doctor, pain, symptom |
| Personal | reise, urlaub, einkauf, haus, garten, hund, katze, personal, travel, home, garden |
| Learning | learn, study, tutorial, howto, guide, course, education, book, read |

**3-Resources** (Reference material):
| Subfolder | Keywords |
|-----------|----------|
| AI-Prompts | prompt, system message, instruction, llm, gpt |
| Tools | tool, software, app, utility |
| Research | research, paper, study, analysis, data |

**4-Archives** (Fallback):
- Conversations with no keyword matches go to `4-Archives/Unsorted`

### File Naming

- Filename = Conversation title, sanitized (spaces → `_`, special chars removed)
- Duplicate titles: Appended with counter (e.g., `Title_42.md`)
- Frontmatter is updated with `para_category` and `para_topic` fields

### Frontmatter Structure

Each converted file contains:
```yaml
---
title: "Conversation Title"
created: 2026-01-15 14:30:00
updated: 2026-01-15 16:45:00
model: gpt-4
para_category: "1-Projects/Coding-General"
para_topic: "Coding-General"
---
```

### GPT Project Detection (`scripts/generate_gizmo_mapping.py`)

- Extracts `gizmo_id` from each conversation (identifies custom GPTs)
- Groups conversations by GPT project
- Stored in `_meta/project-mapping.json`

### Adding New Exports

When processing a new ChatGPT export:

1. **Update paths** in `converter/config.json`:
   - `input_path`: Point to new export folder
   - `output_directory`: Keep as `knowledge-base/_raw`

2. **Run conversion**:
   ```powershell
   .\run_conversion.ps1
   ```

3. **Re-run categorization** (will process only new files in `_raw`):
   ```powershell
   .\run_categorization.ps1
   ```

4. **Regenerate dashboard data**:
   ```powershell
   python scripts\generate_dashboard_data.py
   ```

5. **Optional**: Adjust keywords in `categorize_para.py` if new topics emerge

## 🔍 Data Sources & Insight Generation

This section documents how the various insights and meta-data files are generated and where they are displayed in the dashboard.

### Insight Generation Pipeline

| Insight View | Source Script | Output File | Description |
|--------------|---------------|-------------|-------------|
| **Best Prompts** | `scripts/extract_prompts.py` | `_meta/best-prompts.md` | Extracts frequently used system prompts and frameworks. |
| **Evolution** | `scripts/analyze_evolution.py` | `_meta/evolution.json` | Tracks message length and complexity over quarters. |
| **Topic Frequency** | `scripts/analyze_topics.py` | `_meta/topic-frequency.json` | NLP-based keyword frequency analysis (Word Cloud). |
| **Decision Patterns**| `scripts/analyze_decision_patterns.py`| `_meta/decision-patterns.json`| Classification of decision-making styles. |
| **Thinking Style** | `scripts/analyze_thinking.py` | `_meta/thinking-evolution.json` | Evolution of strategic vs. technical thinking. |
| **Collaboration** | `scripts/analyze_collaboration.py` | `_meta/collaboration-analysis.json`| Analysis of user-AI interaction styles (Partner, Mentor, Tool). |
| **Cross Refs** | `scripts/find_cross_refs.py` | `_meta/cross-references.md` | Identifies links between different projects. |
| **Decision Log** | `scripts/extract_decisions.py` | `_meta/decision-log.md` | Consolidated list of key decisions extracted from chats. |
| **Patterns** | `scripts/extract_patterns.py` | `_meta/patterns.md` | Recognized tutorials and recurring best practices. |

## 🔧 Technical Environment

| Component | Technology |
|-----------|------------|
| Language | Python 3.x |
| Dashboard | Vite + Vanilla JS |
| Markdown Parsing | marked.js (CDN) |
| Styling | Custom CSS (Soft UI theme) |
| Data Format | JSON, Markdown (YAML frontmatter) |
| OS | Windows (PowerShell scripts) |

## 🚀 Current Status

### ✅ Completed
- **Phase 1**: JSON to Markdown conversion (1040 conversations)
- **Phase 2**: PARA categorization with AI-assisted classification
- **Phase 3**: Meta-analysis (summaries, patterns, decisions, cross-refs)
- **Phase 3b**: Extended Analysis
  - Best Prompts & Frameworks extraction (`best-prompts.md`)
  - Evolution Timeline by quarter (`evolution.md`)
- **Phase 4**: Pattern Analysis
  - Topic Frequency ranking (`topic-frequency.md`)
  - Decision Patterns analysis (`decision-patterns.md`)
  - Thinking Evolution over time (`thinking-evolution.md`)
  - AI Collaboration Style (`collaboration-analysis.md`)
- **Phase 5**: Interactive Dashboard V2
  - Inline Markdown viewer
  - GPT project drill-down (top 15 projects)
  - Sorting (date/name)
  - PARA structure navigation
  - Insights section in sidebar
- **Phase 6**: Search & Performance ⚡ NEW
  - **Volltextsuche** mit SQLite FTS5 (instant, lokal)
  - **Search API** (`api/search_api.py`) auf Port 8000
  - **Schnelles Datei-Loading** via `/api/file` Endpoint (statt Filesystem)
  - Suchfeld im Dashboard aktiviert

### 📊 Statistics
- **Total Conversations**: 1040 (indexed in SQLite FTS5)
- **Projects**: 4 folders
- **Areas**: 4 folders
- **Resources**: 3 folders
- **Archives**: 1 folder
- **Identified GPT Projects**: 30+

## 🔮 Future Optimizations (Backlog)

Die folgenden Optimierungen sind für zukünftige Versionen geplant:

### Pre-Build Static Bundle
- Bei `generate_dashboard_data.py` ein komprimiertes Bundle erstellen (`dashboard-bundle.json`)
- Alle Insights inline (gzip komprimiert) oder SQLite/IndexedDB für lokale Suche
- Vite Build-Prozess erweitern: `npm run build` erzeugt optimierte, chunked Assets
- **Vorteil:** Einmaliges Laden beim Start (~200KB statt viele kleine Requests), Offline-fähig

### Inkrementelle Verarbeitung mit Caching
- **Cache-Manifest** einführen: `_meta/cache.json` speichert Hashes aller verarbeiteten Dateien
- Bei neuen Exports: Nur neue/geänderte Conversations verarbeiten
- Dynamisches Dashboard: Basisstruktur aus Cache laden (sofort sichtbar), neue Daten im Hintergrund nachladen
- **Vorteil:** Neue Exports in Sekunden integriert, perfekt für 10.000+ Conversations

## 🛠️ Usage

### Initial Setup
```powershell
# Create virtual environment
.\setup.ps1

# Activate environment
.\venv\Scripts\Activate
```

### Run Conversion Pipeline
```powershell
# 1. Convert JSON to Markdown
.\run_conversion.ps1

# 2. Categorize into PARA structure
.\run_categorization.ps1

# 3. Generate meta-analysis
.\run_phase2.ps1

# 4. Build indexes
.\run_indexing.ps1
```

### Run Dashboard
```powershell
cd knowledge-base\dashboard
npm install
npm run dev
```
Access at: http://localhost:5173

### Run Dashboard with Search (Recommended)
```powershell
# Terminal 1: Start Search API
.\run_search.ps1
# → API runs on http://localhost:8000

# Terminal 2: Start Dashboard
cd knowledge-base\dashboard
npm run dev
# → Dashboard runs on http://localhost:5173
```

### Regenerate Search Index
When adding new exports, rebuild the search index:
```powershell
python scripts\build_search_index.py
```

### Regenerate Dashboard Data
```powershell
python scripts\generate_dashboard_data.py
```

## 📝 Key Files

| File | Purpose |
|------|---------|
| `converter/config.json` | Conversion settings (output path, format) |
| `scripts/categorize_para.py` | PARA classification rules |
| `knowledge-base/dashboard/public/data.json` | Dashboard manifest |
| `knowledge-base/_meta/project-mapping.json` | GPT project → chat mapping |

## 🔗 Dependencies

### Python
- `pyyaml` – YAML parsing
- `tqdm` – Progress bars
- `fastapi` – Search API backend ⚡ NEW
- `uvicorn` – ASGI server ⚡ NEW

### Dashboard
- `vite` – Dev server & build tool
- `marked.js` – Markdown rendering (CDN)
- `chart.js` – Charts für Insights (CDN)

## 📄 License

Private project for personal knowledge management.

---

*Last updated: 2026-02-03*
