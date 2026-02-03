"""
analyze_thinking.py - Thinking Evolution Analyse

Analysiert die Veraenderung des Denkstils ueber Zeit:
- Technisch vs. Strategisch vs. Kreativ
"""

import json
import random
import re
from pathlib import Path
from datetime import datetime
from collections import defaultdict

BASE_DIR = Path(r"e:\code\chatgpt-archiv\knowledge-base")
META_DIR = BASE_DIR / "_meta"
INPUT_JSON = Path(r"e:\code\chatgpt-archiv\archiv.2026 02 02\conversations.json")

SAMPLE_SIZE = 400

# Denkstil-Kategorien mit Keywords
THINKING_STYLES = {
    "Technisch": [
        r"code", r"function", r"api", r"implementation", r"bug", r"error",
        r"typescript", r"python", r"react", r"database", r"deploy",
        r"script", r"terminal", r"git", r"server", r"debug"
    ],
    "Strategisch": [
        r"business", r"strategy", r"plan", r"goal", r"revenue", r"market",
        r"growth", r"vision", r"decision", r"risk", r"opportunity",
        r"gmbh", r"invest", r"steuer", r"umsatz"
    ],
    "Kreativ": [
        r"design", r"idea", r"creative", r"style", r"concept", r"visual",
        r"image", r"video", r"prompt", r"content", r"story", r"brand"
    ],
    "Analytisch": [
        r"analyze", r"research", r"data", r"compare", r"evaluate",
        r"understand", r"explain", r"learn", r"study", r"review"
    ]
}


def get_quarter(timestamp: float) -> str:
    """Konvertiert Timestamp zu Quartal-String."""
    if not timestamp:
        return "Unknown"
    dt = datetime.fromtimestamp(timestamp)
    quarter = (dt.month - 1) // 3 + 1
    return f"Q{quarter} {dt.year}"


def extract_text_from_message(message: dict) -> str:
    """Extrahiert Text aus einer Message."""
    if not message:
        return ""
    content = message.get("content", {})
    parts = content.get("parts", [])
    return " ".join([str(p) for p in parts if isinstance(p, str)])


def categorize_thinking_style(text: str) -> str:
    """Kategorisiert den Denkstil basierend auf Keywords."""
    text = text.lower()
    scores = {}
    
    for style, keywords in THINKING_STYLES.items():
        pattern = "|".join(keywords)
        matches = re.findall(pattern, text)
        scores[style] = len(matches)
    
    if sum(scores.values()) == 0:
        return "Allgemein"
    
    return max(scores.keys(), key=lambda k: scores[k])


def main():
    print("=" * 50)
    print("Thinking Evolution Analyse")
    print("=" * 50)
    
    # Lade Konversationen
    print(f"\nLade {INPUT_JSON}...")
    try:
        with open(INPUT_JSON, 'r', encoding='utf-8') as f:
            all_convs = json.load(f)
    except FileNotFoundError:
        print("ERROR: conversations.json nicht gefunden!")
        return
    
    total = len(all_convs)
    sample_size = min(SAMPLE_SIZE, total)
    sample = random.sample(all_convs, sample_size)
    
    print(f"Analysiere {sample_size} von {total} Konversationen...\n")
    
    # Analysiere pro Quartal
    by_quarter = defaultdict(lambda: defaultdict(int))
    total_styles = defaultdict(int)
    
    for i, conv in enumerate(sample):
        if (i + 1) % 100 == 0:
            print(f"  Fortschritt: {i+1}/{sample_size}")
        
        created = conv.get("create_time", 0)
        quarter = get_quarter(created)
        
        # Sammle alle User-Nachrichten
        mapping = conv.get("mapping", {})
        user_text = ""
        
        for node in mapping.values():
            message = node.get("message")
            if message and message.get("author", {}).get("role") == "user":
                user_text += " " + extract_text_from_message(message)
        
        if len(user_text) > 50:
            style = categorize_thinking_style(user_text)
            by_quarter[quarter][style] += 1
            total_styles[style] += 1
    
    # Sortiere Quartale
    def quarter_sort_key(q):
        if q == "Unknown":
            return (0, 0)
        parts = q.split()
        return (int(parts[1]), int(parts[0][1]))
    
    sorted_quarters = sorted(by_quarter.keys(), key=quarter_sort_key)
    
    # Define output files
    output_file = META_DIR / "thinking-evolution.md"
    json_file = META_DIR / "thinking-evolution.json"
    
    # JSON Data Export
    json_data = {
        "timeline": [],
        "overall": dict(total_styles)
    }
    
    for q in sorted_quarters:
        json_data["timeline"].append({
            "quarter": q,
            "styles": dict(by_quarter[q])
        })
        
    with open(json_file, 'w', encoding='utf-8') as f:
        json.dump(json_data, f, indent=2)
        
    print(f"✓ JSON-Daten gespeichert: {json_file}")
    
    # Generiere Markdown
    content = "# Thinking Evolution\n\n"
    content += f"> Analyse von {sample_size} Konversationen\n"
    content += f"> Generiert: {datetime.now().strftime('%Y-%m-%d %H:%M')}\n\n"
    content += "---\n\n"
    
    content += "## Gesamt-Verteilung\n\n"
    
    for style, count in sorted(total_styles.items(), key=lambda x: -x[1]):
        pct = count / sample_size * 100
        bar = "█" * int(pct / 3)
        content += f"- **{style}**: {count} ({pct:.1f}%) {bar}\n"
    
    content += "\n---\n\n"
    
    content += "## Evolution ueber Zeit\n\n"
    content += "| Zeitraum | Technisch | Strategisch | Kreativ | Analytisch | Allgemein |\n"
    content += "|----------|-----------|-------------|---------|------------|----------|\n"
    
    for q in sorted_quarters:
        styles = by_quarter[q]
        tech = styles.get("Technisch", 0)
        strat = styles.get("Strategisch", 0)
        creat = styles.get("Kreativ", 0)
        analy = styles.get("Analytisch", 0)
        allg = styles.get("Allgemein", 0)
        content += f"| {q} | {tech} | {strat} | {creat} | {analy} | {allg} |\n"
    
    content += "\n---\n\n"
    
    # Trend-Erkennung
    content += "## Erkannte Trends\n\n"
    
    if len(sorted_quarters) >= 4:
        # Vergleiche erste und letzte Haelfte
        mid = len(sorted_quarters) // 2
        early_quarters = sorted_quarters[:mid]
        late_quarters = sorted_quarters[mid:]
        
        early_styles = defaultdict(int)
        late_styles = defaultdict(int)
        
        for q in early_quarters:
            for style, count in by_quarter[q].items():
                early_styles[style] += count
        
        for q in late_quarters:
            for style, count in by_quarter[q].items():
                late_styles[style] += count
        
        for style in ["Technisch", "Strategisch", "Kreativ", "Analytisch"]:
            early = early_styles.get(style, 0)
            late = late_styles.get(style, 0)
            
            if late > early * 1.5:
                content += f"- 📈 **{style}**: Zunahme (+{int((late-early)/max(1,early)*100)}%)\n"
            elif late < early * 0.6:
                content += f"- 📉 **{style}**: Abnahme\n"
    
    # Schreibe Markdown Output
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print(f"\n✓ Denkstil-Evolution analysiert fuer {len(sorted_quarters)} Zeitraeume")
    print(f"✓ Gespeichert in: {output_file}")


if __name__ == "__main__":
    main()
