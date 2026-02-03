"""
analyze_decision_patterns.py - Decision Pattern Analyse

Analysiert wie Entscheidungen getroffen werden:
- Iteration (mehrere Nachrichten)
- Delegation (an AI)
- Vergleich (Optionen abwägen)
"""

import json
import random
import re
from pathlib import Path
from datetime import datetime
from collections import Counter

BASE_DIR = Path(r"e:\code\chatgpt-archiv\knowledge-base")
META_DIR = BASE_DIR / "_meta"
INPUT_JSON = Path(r"e:\code\chatgpt-archiv\archiv.2026 02 02\conversations.json")

SAMPLE_SIZE = 300

# Patterns für Entscheidungsstile
DELEGATION_PATTERNS = [
    r"was (empfiehlst|schlägst|würdest|meinst) du",
    r"(mach|entscheide) du",
    r"what (do you|would you) (suggest|recommend)",
    r"(you decide|your call|your choice)",
    r"wie würdest du",
    r"kannst du (das|es) (machen|entscheiden)",
]

COMPARISON_PATTERNS = [
    r"(option|variante) (a|b|1|2)",
    r"(vor|nach)teil",
    r"(pro|con|vorteil|nachteil)",
    r"(besser|schlechter|lieber)",
    r"(vergleich|comparison|versus|vs\.?)",
    r"(either|oder|oder)",
    r"(alternative|option)",
]

ITERATION_PATTERNS = [
    r"(nochmal|noch mal|again|retry)",
    r"(anders|different|change)",
    r"(korrigier|fix|adjust)",
    r"(nicht ganz|not quite|almost)",
    r"(überarbeite|revise|update)",
]


def extract_text_from_message(message: dict) -> str:
    """Extrahiert Text aus einer Message."""
    if not message:
        return ""
    content = message.get("content", {})
    parts = content.get("parts", [])
    return " ".join([str(p) for p in parts if isinstance(p, str)])


def analyze_conversation(conv: dict) -> dict:
    """Analysiert Entscheidungsmuster in einer Konversation."""
    title = conv.get("title", "Untitled")
    
    mapping = conv.get("mapping", {})
    
    delegation_regex = re.compile("|".join(DELEGATION_PATTERNS), re.IGNORECASE)
    comparison_regex = re.compile("|".join(COMPARISON_PATTERNS), re.IGNORECASE)
    iteration_regex = re.compile("|".join(ITERATION_PATTERNS), re.IGNORECASE)
    
    scores = {
        "delegation": 0,
        "comparison": 0,
        "iteration": 0
    }
    
    user_messages = []
    
    for node_id, node in mapping.items():
        message = node.get("message")
        if not message:
            continue
            
        role = message.get("author", {}).get("role", "")
        text = extract_text_from_message(message)
        
        if role == "user" and len(text) > 10:
            user_messages.append(text)
            
            if delegation_regex.search(text):
                scores["delegation"] += 1
            if comparison_regex.search(text):
                scores["comparison"] += 1
            if iteration_regex.search(text):
                scores["iteration"] += 1
    
    # Bestimme dominanten Stil
    total = sum(scores.values())
    if total == 0:
        dominant = "Direkt/Instrumental"
    else:
        dominant = max(scores.keys(), key=lambda k: scores[k])
        dominant = {
            "delegation": "Delegator",
            "comparison": "Analyzer",
            "iteration": "Iterator"
        }.get(dominant, "Direkt")
    
    return {
        "title": title,
        "msg_count": len(user_messages),
        "scores": scores,
        "dominant_style": dominant
    }


def main():
    print("=" * 50)
    print("Decision Pattern Analyse")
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
    
    analyses = []
    style_counts = Counter()
    
    for i, conv in enumerate(sample):
        if (i + 1) % 100 == 0:
            print(f"  Fortschritt: {i+1}/{sample_size}")
        
        result = analyze_conversation(conv)
        analyses.append(result)
        style_counts[result["dominant_style"]] += 1
    
    # Berechne Gesamtstatistiken
    total_delegation = sum(a["scores"]["delegation"] for a in analyses)
    total_comparison = sum(a["scores"]["comparison"] for a in analyses)
    total_iteration = sum(a["scores"]["iteration"] for a in analyses)
    
    # Define output files
    output_file = META_DIR / "decision-patterns.md"
    json_file = META_DIR / "decision-patterns.json"
    
    # JSON Export
    json_data = {
        "style_counts": dict(style_counts),
        "patterns": {
            "delegation": total_delegation,
            "comparison": total_comparison,
            "iteration": total_iteration
        }
    }
    
    with open(json_file, 'w', encoding='utf-8') as f:
        json.dump(json_data, f, indent=2)
        
    print(f"✓ JSON-Daten gespeichert: {json_file}")
    
    # Generiere Markdown
    content = "# Decision Patterns\n\n"
    content += f"> Analyse von {sample_size} Konversationen (Sample)\n"
    content += f"> Generiert: {datetime.now().strftime('%Y-%m-%d %H:%M')}\n\n"
    content += "---\n\n"
    
    content += "## 📊 Entscheidungsstil-Verteilung\n\n"
    
    for style, count in style_counts.most_common():
        pct = count / sample_size * 100
        bar = "█" * int(pct / 5)
        content += f"- **{style}**: {count} ({pct:.1f}%) {bar}\n"
    
    content += "\n---\n\n"
    
    content += "## 🎯 Stil-Definitionen\n\n"
    content += "| Stil | Bedeutung | Indikatoren |\n"
    content += "|------|-----------|-------------|\n"
    content += "| **Delegator** | Ueberlaesst Entscheidungen der AI | Was empfiehlst du?, Mach du |\n"
    content += "| **Analyzer** | Waegt Optionen ab | Option A vs B, Vor-/Nachteile |\n"
    content += "| **Iterator** | Verfeinert schrittweise | Nochmal, Anders, Korrigiere |\n"
    content += "| **Direkt** | Klare Aufgaben ohne Diskussion | Kurze, aufgabenbasierte Anfragen |\n"
    
    content += "\n---\n\n"
    
    content += "## 📈 Pattern-Häufigkeit\n\n"
    content += f"- **Delegation-Signale**: {total_delegation} erkannt\n"
    content += f"- **Vergleichs-Signale**: {total_comparison} erkannt\n"
    content += f"- **Iterations-Signale**: {total_iteration} erkannt\n"
    
    content += "\n---\n\n"
    
    # Top Beispiele
    content += "## 📝 Beispiel-Konversationen nach Stil\n\n"
    
    for style in ["Delegator", "Analyzer", "Iterator"]:
        examples = [a for a in analyses if a["dominant_style"] == style][:3]
        if examples:
            content += f"### {style}\n"
            for ex in examples:
                content += f"- {ex['title']} ({ex['msg_count']} Nachrichten)\n"
            content += "\n"
    
    # Schreibe Markdown Output
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print(f"\n✓ {len(style_counts)} Entscheidungsstile identifiziert")
    print(f"✓ Gespeichert in: {output_file}")


if __name__ == "__main__":
    main()
