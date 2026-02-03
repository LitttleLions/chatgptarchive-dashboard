# Nächste Aufgabe: Context-Sidebar Hilfetext Enrichment

## Aufgabe
Aktualisiere die Hilfetexte in der rechten Sidebar des Dashboards. Jeder Text soll erklären:
1. Was wird angezeigt
2. Woher kommen die Daten
3. Welches Script erzeugt sie

## Zu ändernde Datei
`e:\code\chatgpt-archiv\knowledge-base\dashboard\src\main.js`

Suche die Funktion `updateContext()` (ca. Zeile 820). Dort ist das Mapping für alle Hilfetexte.

## Datenquellen-Referenz

### PARA Kategorien
| Seite | Quelle | Text-Vorschlag |
|-------|--------|----------------|
| Projects | `1-Projects/` + `project-mapping.json` | "Aktive Projekte mit Ziel. Verknüpft mit ChatGPT Custom-GPTs (Gizmos)." |
| Areas | `2-Areas/` | "Laufende Verantwortungsbereiche ohne feste Deadline." |
| Resources | `3-Resources/` | "Referenzmaterialien, Anleitungen und Werkzeuge." |
| Archives | `4-Archives/` | "Abgeschlossene oder inaktive Projekte." |

### Insights
| Seite | Script → Output | Text-Vorschlag |
|-------|-----------------|----------------|
| Best Prompts | `extract_prompts.py` → `best-prompts.json` | "Effektive Prompt-Muster, automatisch aus Chats extrahiert." |
| Evolution | `analyze_evolution.py` → `evolution.json` | "Zeitliche Entwicklung: Nachrichtenlänge, Themenverschiebung." |
| Topic Frequency | `analyze_topics.py` → `topic-frequency.json` | "Häufigkeitsanalyse der Gesprächsthemen per NLP." |
| Decision Patterns | `analyze_decision_patterns.py` → `decision-patterns.json` | "Muster in getroffenen Entscheidungen." |
| Thinking Evolution | `analyze_thinking.py` → `thinking-evolution.json` | "Entwicklung des Denk- und Fragestils über Zeit." |
| AI Collab | `analyze_collaboration.py` → `collaboration-analysis.json` | "Analyse des Zusammenarbeitsstils mit der KI." |

### Meta Data (Markdown-Views)
| Seite | Script → Output |
|-------|-----------------|
| Decision Log | `extract_decisions.py` → `decision-log.md` |
| Cross-Refs | `find_cross_refs.py` → `cross-references.md` |
| Patterns | `extract_patterns.py` → `patterns.md` |

## Beispiel-Code für updateContext
```javascript
if (vLower.includes('project')) {
    title = 'Active Projects';
    icon = '🚀';
    text = 'Aktive Projekte mit konkretem Ziel. Verknüpft mit ChatGPT Gizmos.';
    source = '1-Projects/ + project-mapping.json';
} else if (vLower.includes('evolution')) {
    title = 'Evolution Timeline';
    icon = '📈';
    text = 'Zeitliche Entwicklung deiner ChatGPT-Nutzung (Länge, Themen).';
    source = 'analyze_evolution.py → evolution.json';
}
```

## Bonus (optional)
Auch README.md mit "Data Sources" Abschnitt erweitern.
