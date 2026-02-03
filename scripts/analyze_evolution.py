"""
analyze_evolution.py - Evolution Timeline Generator

Analysiert wie sich Themen und Gesprächsstile über Zeit verändert haben.
Erstellt eine Timeline mit Zeitabschnitten.
"""

import json
import random
from pathlib import Path
from datetime import datetime
from collections import defaultdict

BASE_DIR = Path(r"e:\code\chatgpt-archiv\knowledge-base")
META_DIR = BASE_DIR / "_meta"
INPUT_JSON = Path(r"e:\code\chatgpt-archiv\archiv.2026 02 02\conversations.json")

SAMPLE_SIZE = 400  # Größeres Sample für bessere Trends


def get_quarter(timestamp: float) -> str:
    """Konvertiert Timestamp zu Quartal-String (z.B. 'Q1 2025')."""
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


def categorize_topic(title: str, first_message: str) -> str:
    """Einfache Themen-Kategorisierung basierend auf Keywords."""
    text = (title + " " + first_message).lower()
    
    if any(k in text for k in ["code", "python", "typescript", "react", "api", "function", "script"]):
        return "Technisch/Coding"
    elif any(k in text for k in ["business", "gmbh", "steuer", "invoice", "money", "umsatz"]):
        return "Business/Finanzen"
    elif any(k in text for k in ["prompt", "gpt", "ai", "llm", "model", "generate"]):
        return "AI/Prompting"
    elif any(k in text for k in ["design", "image", "video", "creative", "kunst"]):
        return "Kreativ/Design"
    elif any(k in text for k in ["learn", "tutorial", "how", "explain", "was ist"]):
        return "Lernen/Fragen"
    else:
        return "Allgemein"


def analyze_conversation(conv: dict) -> dict:
    """Analysiert eine einzelne Konversation."""
    title = conv.get("title", "")
    created = conv.get("create_time", 0)
    
    mapping = conv.get("mapping", {})
    
    user_msgs = []
    ai_msgs = []
    first_user_msg = ""
    
    for node_id, node in mapping.items():
        message = node.get("message")
        if not message:
            continue
            
        role = message.get("author", {}).get("role", "")
        text = extract_text_from_message(message)
        
        if role == "user":
            user_msgs.append(len(text))
            if not first_user_msg and len(text) > 20:
                first_user_msg = text[:500]
        elif role == "assistant":
            ai_msgs.append(len(text))
    
    return {
        "quarter": get_quarter(created),
        "timestamp": created,
        "title": title,
        "topic": categorize_topic(title, first_user_msg),
        "user_msg_count": len(user_msgs),
        "ai_msg_count": len(ai_msgs),
        "avg_user_len": sum(user_msgs) / len(user_msgs) if user_msgs else 0,
        "avg_ai_len": sum(ai_msgs) / len(ai_msgs) if ai_msgs else 0,
    }


def main():
    print("=" * 50)
    print("Evolution Timeline Generator")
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
    
    # Analysiere jede Konversation
    analyses = []
    for i, conv in enumerate(sample):
        if (i + 1) % 100 == 0:
            print(f"  Fortschritt: {i+1}/{sample_size}")
        analyses.append(analyze_conversation(conv))
    
    # Gruppiere nach Quartal
    by_quarter = defaultdict(list)
    for a in analyses:
        by_quarter[a["quarter"]].append(a)
    
    # Sortiere Quartale chronologisch
    def quarter_sort_key(q):
        if q == "Unknown":
            return (0, 0)
        parts = q.split()
        return (int(parts[1]), int(parts[0][1]))
    
    sorted_quarters = sorted(by_quarter.keys(), key=quarter_sort_key)
    
    # Define output files
    output_file = META_DIR / "evolution.md"
    json_file = META_DIR / "evolution.json"
    
    # JSON Data Preparation
    json_data = {
        "timeline": []
    }
    
    content = "# Evolution Timeline\n\n"
    content += f"> Analyse von {sample_size} Konversationen (Sample)\n"
    content += f"> Generiert: {datetime.now().strftime('%Y-%m-%d %H:%M')}\n\n"
    content += "---\n\n"
    
    content += "## Übersicht nach Zeitabschnitt\n\n"
    content += "Diese Tabelle zeigt die grobe Entwicklung. 'Ø User-Länge' ist ein Indikator fuer die Komplexitaet deiner Prompts.\n\n"
    content += "| Zeitraum | Anzahl | Top-Thema | Ø User-Länge | Ø AI-Länge |\n"
    content += "|----------|--------|-----------|--------------|------------|\n"
    
    for q in sorted_quarters:
        items = by_quarter[q]
        count = len(items)
        if count == 0: continue
        
        # Stats per Quarter
        topic_counts = defaultdict(int)
        for item in items:
            topic_counts[item["topic"]] += 1
        top_topic = max(topic_counts.keys(), key=lambda x: topic_counts[x])
        
        avg_user = sum(i["avg_user_len"] for i in items) / count
        avg_ai = sum(i["avg_ai_len"] for i in items) / count
        
        # Add to JSON
        json_data["timeline"].append({
            "quarter": q,
            "count": count,
            "top_topic": top_topic,
            "topic_counts": dict(topic_counts),
            "avg_user_len": int(avg_user),
            "avg_ai_len": int(avg_ai)
        })
        
        content += f"| {q} | {count} | {top_topic} | {int(avg_user)} | {int(avg_ai)} |\n"
    
    content += "\n---\n\n"
    
    # Save JSON
    with open(json_file, 'w', encoding='utf-8') as f:
        json.dump(json_data, f, indent=2)
        
    print(f"✓ JSON-Daten gespeichert: {json_file}")
    
    # Themen-Entwicklung
    content += "## Themen-Entwicklung\n\n"
    
    all_topics = set()
    for items in by_quarter.values():
        for item in items:
            all_topics.add(item["topic"])
    
    for topic in sorted(all_topics):
        content += f"### {topic}\n\n"
        
        topic_timeline = []
        for q in sorted_quarters:
            items = by_quarter[q]
            count = sum(1 for i in items if i["topic"] == topic)
            if count > 0:
                topic_timeline.append(f"- **{q}**: {count} Gespräche")
        
        content += "\n".join(topic_timeline) + "\n\n"
    
    content += "---\n\n"
    
    # Trends erkennen
    content += "## Erkannte Trends\n\n"
    content += "Hier vergleichen wir den Anfang (erste 3 Monate) mit dem Ende (letzte 3 Monate) deiner Historie.\n\n"
    
    if len(sorted_quarters) >= 2:
        # Vergleiche erstes und letztes Quartal
        first_q = sorted_quarters[0]
        last_q = sorted_quarters[-1]
        
        first_items = by_quarter[first_q]
        last_items = by_quarter[last_q]
        
        first_avg_user = sum(i["avg_user_len"] for i in first_items) / len(first_items) if first_items else 0
        last_avg_user = sum(i["avg_user_len"] for i in last_items) / len(last_items) if last_items else 0
        
        if last_avg_user > first_avg_user * 1.3:
            content += "- 📈 **Längere User-Nachrichten über Zeit** – Deine Prompts werden komplexer und detaillierter. Du hast gelernt, mehr Kontext zu geben.\n"
        elif last_avg_user < first_avg_user * 0.7:
            content += "- 📉 **Kürzere User-Nachrichten über Zeit** – Du kommunizierst effizienter oder nutzt kürzere Befehle.\n"
        
        # Themen-Shift
        first_topics = defaultdict(int)
        last_topics = defaultdict(int)
        for i in first_items:
            first_topics[i["topic"]] += 1
        for i in last_items:
            last_topics[i["topic"]] += 1
        
        first_top = max(first_topics.keys(), key=lambda x: first_topics[x]) if first_topics else None
        last_top = max(last_topics.keys(), key=lambda x: last_topics[x]) if last_topics else None
        
        if first_top and last_top and first_top != last_top:
            content += f"- 🔄 **Themen-Shift**: Anfangs dominierte *{first_top}*, jetzt ist *{last_top}* dein Fokus.\n"
    
    # Schreibe Markdown Output
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print(f"\n✓ Timeline für {len(sorted_quarters)} Zeitabschnitte erstellt")
    print(f"✓ Gespeichert in: {output_file}")


if __name__ == "__main__":
    main()
