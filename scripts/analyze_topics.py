"""
analyze_topics.py - Topic Frequency Analyse

Erstellt ein Ranking der häufigsten Gesprächsthemen.
"""

import os
from pathlib import Path
from collections import Counter
import frontmatter

BASE_DIR = Path(r"e:\code\chatgpt-archiv\knowledge-base")
META_DIR = BASE_DIR / "_meta"

PARA_DIRS = ["1-Projects", "2-Areas", "3-Resources", "4-Archives"]


def main():
    print("=" * 50)
    print("Topic Frequency Analyse")
    print("=" * 50)
    
    # Zähle nach PARA-Kategorie
    category_counts = Counter()
    topic_counts = Counter()
    title_keywords = Counter()
    
    total_files = 0
    
    for para_dir in PARA_DIRS:
        dir_path = BASE_DIR / para_dir
        if not dir_path.exists():
            continue
            
        for root, dirs, files in os.walk(dir_path):
            # Überspringe _raw und _assets
            if "_raw" in root or "_assets" in root:
                continue
                
            for file in files:
                if not file.endswith(".md"):
                    continue
                    
                path = Path(root) / file
                total_files += 1
                
                try:
                    post = frontmatter.load(path)
                    
                    # PARA-Kategorie
                    para_cat = post.get("para_category", "")
                    if para_cat:
                        category_counts[para_cat] += 1
                    
                    # Topic aus Pfad extrahieren
                    rel_path = path.relative_to(BASE_DIR)
                    if len(rel_path.parts) >= 2:
                        topic = rel_path.parts[1]  # z.B. "Coding-General"
                        topic_counts[f"{para_dir}/{topic}"] += 1
                    
                    # Keywords aus Titel
                    title = post.get("title", path.stem)
                    words = title.lower().replace("-", " ").replace("_", " ").split()
                    for word in words:
                        if len(word) > 4:  # Nur längere Wörter
                            title_keywords[word] += 1
                            
                except Exception as e:
                    pass
    
    print(f"\nAnalysiert: {total_files} Dateien")
    
    # Generiere Markdown
    content = "# Topic Frequency\n\n"
    content += f"> Analyse von {total_files} kategorisierten Konversationen\n\n"
    content += "---\n\n"
    
    # Top Topics
    content += "## 🏆 Top 20 Topics\n\n"
    content += "| Rang | Topic | Anzahl |\n"
    content += "|------|-------|--------|\n"
    
    for i, (topic, count) in enumerate(topic_counts.most_common(20), 1):
        content += f"| {i} | {topic} | {count} |\n"
    
    content += "\n---\n\n"
    
    # PARA-Verteilung
    content += "## 📊 PARA-Verteilung\n\n"
    
    para_totals = Counter()
    for cat, count in category_counts.items():
        para = cat.split("/")[0] if "/" in cat else cat
        para_totals[para] += count
    
    for para in ["1-Projects", "2-Areas", "3-Resources", "4-Archives"]:
        count = para_totals.get(para, 0)
        pct = count / total_files * 100 if total_files > 0 else 0
        bar = "█" * int(pct / 5)
        content += f"- **{para}**: {count} ({pct:.1f}%) {bar}\n"
    
    content += "\n---\n\n"
    
    # Top Keywords
    content += "## 🔤 Häufigste Titel-Keywords\n\n"
    
    # Filtere generische Wörter
    stopwords = {"with", "from", "this", "that", "have", "will", "been", "about",
                 "after", "before", "their", "there", "which", "would", "could",
                 "eine", "einen", "einer", "eine", "nicht", "auch", "noch", "wird"}
    
    filtered_keywords = [(w, c) for w, c in title_keywords.most_common(50) if w not in stopwords]
    
    for word, count in filtered_keywords[:25]:
        content += f"- `{word}`: {count}\n"
    
    # Schreibe Output
    output_file = META_DIR / "topic-frequency.md"
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print(f"\n✓ Top 20 Topics identifiziert")
    print(f"✓ Gespeichert in: {output_file}")
    
    # JSON output
    import json
    from datetime import datetime

    json_data = {
        "topics": [{"name": k, "count": v} for k, v in topic_counts.most_common(50)],
        "para_breakdown": [{"name": k, "count": v} for k, v in para_totals.items()],
        "top_keywords": [{"word": w, "count": c} for w, c in filtered_keywords],
        "total_files": total_files,
        "generated": datetime.now().isoformat()
    }
    json_file = META_DIR / "topic-frequency.json"
    with open(json_file, 'w', encoding='utf-8') as f:
        json.dump(json_data, f, indent=2)
    print(f"✓ JSON gespeichert in: {json_file}")


if __name__ == "__main__":
    main()
