"""
extract_prompts.py - Best Prompts & Frameworks Extraktor

Durchsucht alle Konversationen nach wiederverwendbaren Prompts, 
System Messages und Frameworks.
"""

import os
import re
import json
import random
from pathlib import Path
from datetime import datetime

BASE_DIR = Path(r"e:\code\chatgpt-archiv\knowledge-base")
META_DIR = BASE_DIR / "_meta"
INPUT_JSON = Path(r"e:\code\chatgpt-archiv\archiv.2026 02 02\conversations.json")

SAMPLE_SIZE = 300  # Analyse eines Samples statt aller 1040

# Patterns für Prompt-Erkennung
PROMPT_INDICATORS = [
    r"system\s*message",
    r"system\s*prompt",
    r"du\s+bist\s+(ein|eine)",
    r"you\s+are\s+(a|an)",
    r"act\s+as\s+(a|an)?",
    r"role:\s*",
    r"instructions?:\s*",
    r"##\s*prompt",
    r"##\s*system",
    r"```prompt",
    r"```system",
]

FRAMEWORK_INDICATORS = [
    r"schritt\s*\d+",
    r"step\s*\d+",
    r"phase\s*\d+",
    r"regel\s*\d+",
    r"rule\s*\d+",
    r"##\s*\d+\.",
    r"methodology",
    r"framework",
    r"template",
    r"workflow",
]


def extract_text_from_message(message: dict) -> str:
    """Extrahiert Text aus einer Message."""
    if not message:
        return ""
    content = message.get("content", {})
    parts = content.get("parts", [])
    return " ".join([str(p) for p in parts if isinstance(p, str)])


def find_prompts_in_conversation(conv: dict) -> list:
    """Findet Prompts und Frameworks in einer Konversation."""
    results = []
    title = conv.get("title", "Untitled")
    created = conv.get("create_time", 0)
    if created:
        created = datetime.fromtimestamp(created).strftime("%Y-%m-%d")
    
    mapping = conv.get("mapping", {})
    
    prompt_regex = re.compile("|".join(PROMPT_INDICATORS), re.IGNORECASE)
    framework_regex = re.compile("|".join(FRAMEWORK_INDICATORS), re.IGNORECASE)
    
    for node_id, node in mapping.items():
        message = node.get("message")
        if not message:
            continue
            
        role = message.get("author", {}).get("role", "")
        text = extract_text_from_message(message)
        
        if len(text) < 100:
            continue
            
        # Prüfe auf Prompt-Indikatoren
        prompt_match = prompt_regex.search(text)
        if prompt_match and role in ("user", "assistant"):
            # Extrahiere relevanten Abschnitt (max 500 chars)
            start = max(0, prompt_match.start() - 50)
            end = min(len(text), prompt_match.end() + 450)
            snippet = text[start:end].strip()
            
            results.append({
                "type": "Prompt/System Message",
                "title": title,
                "date": created,
                "source_role": role,
                "snippet": snippet[:500],
                "match_type": prompt_match.group()
            })
            continue
            
        # Prüfe auf Framework-Indikatoren
        framework_matches = list(framework_regex.finditer(text))
        if len(framework_matches) >= 3:  # Mind. 3 strukturierte Punkte
            snippet = text[:500]
            results.append({
                "type": "Framework/Methodology",
                "title": title,
                "date": created,
                "source_role": role,
                "snippet": snippet,
                "match_type": "Structured (multiple steps)"
            })
    
    return results


def main():
    print("=" * 50)
    print("Best Prompts & Frameworks Extraktor")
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
    
    print(f"Analysiere {sample_size} von {total} Konversationen (Sample)...\n")
    
    all_prompts = []
    
    for i, conv in enumerate(sample):
        if (i + 1) % 50 == 0:
            print(f"  Fortschritt: {i+1}/{sample_size}")
        
        prompts = find_prompts_in_conversation(conv)
        all_prompts.extend(prompts)
    
    # Dedupliziere ähnliche Snippets
    seen = set()
    unique_prompts = []
    for p in all_prompts:
        key = p["snippet"][:100]
        if key not in seen:
            seen.add(key)
            unique_prompts.append(p)
    
    # Gruppiere nach Typ
    by_type = {}
    for p in unique_prompts:
        t = p["type"]
        if t not in by_type:
            by_type[t] = []
        by_type[t].append(p)
    
    # Generiere Markdown Output
    content = "# Best Prompts & Frameworks\n\n"
    content += f"> Automatisch extrahiert aus {sample_size} Konversationen (Sample).\n"
    content += f"> Generiert: {datetime.now().strftime('%Y-%m-%d %H:%M')}\n\n"
    content += "---\n\n"
    
    for prompt_type in sorted(by_type.keys()):
        items = by_type[prompt_type]
        content += f"## {prompt_type} ({len(items)} gefunden)\n\n"
        
        # Sortiere nach Datum (neueste zuerst)
        items.sort(key=lambda x: x.get("date", ""), reverse=True)
        
        for item in items[:30]:  # Max 30 pro Kategorie
            content += f"### {item['title']}\n"
            content += f"**Datum:** {item['date']} | "
            content += f"**Quelle:** {item['source_role'].capitalize()}\n\n"
            content += "```\n"
            content += item["snippet"].replace("```", "'''")
            content += "\n```\n\n"
            content += "---\n\n"
    
    # Schreibe Output
    output_file = META_DIR / "best-prompts.md"
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print(f"\n✓ {len(unique_prompts)} einzigartige Prompts/Frameworks gefunden")
    print(f"✓ Gespeichert in: {output_file}")

    # JSON für Dashboard-Charts
    json_data = {
        "total_found": len(unique_prompts),
        "by_type": {k: len(v) for k, v in by_type.items()},
        "sample_size": sample_size,
        "generated": datetime.now().isoformat()
    }
    json_file = META_DIR / "best-prompts.json"
    with open(json_file, 'w', encoding='utf-8') as f:
        json.dump(json_data, f, indent=2)
    print(f"✓ JSON gespeichert in: {json_file}")


if __name__ == "__main__":
    main()
