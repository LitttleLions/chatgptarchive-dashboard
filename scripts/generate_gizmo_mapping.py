
import json
import os
import re
from collections import Counter

INPUT_FILE = r"e:\code\chatgpt-archiv\archiv.2026 02 02\conversations.json"
OUTPUT_FILE = r"e:\code\chatgpt-archiv\knowledge-base\_meta\project-mapping.json"

def get_common_words(titles, n=3):
    words = []
    for t in titles:
        # Simple tokenization: alphanumeric only, lower case
        w_list = re.findall(r'\w+', t.lower())
        # Filter generic words
        stopwords = {'new', 'chat', 'und', 'der', 'die', 'das', 'in', 'im', 'für', 'for', 'with', 'mit', 'von', 'a', 'the', 'is', 'to', 'of', 'and'}
        words.extend([w for w in w_list if w not in stopwords and len(w) > 2])
    
    counts = Counter(words)
    return [w[0].capitalize() for w in counts.most_common(n)]

def main():
    print(f"Reading {INPUT_FILE}...")
    try:
        with open(INPUT_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except FileNotFoundError:
        print("Error: Input file not found.")
        return

    # Group by gizmo_id
    gizmo_map = {}
    for c in data:
        gid = c.get('gizmo_id')
        if gid:
            if gid not in gizmo_map:
                gizmo_map[gid] = []
            gizmo_map[gid].append(c.get('title', 'Untitled'))

    # Generate mapping
    final_mapping = {}
    
    print(f"Found {len(gizmo_map)} gizmo groups.")
    
    for gid, titles in gizmo_map.items():
        common = get_common_words(titles)
        # Fallback name if no common words found
        if common:
            name_suggestion = " / ".join(common) + " Project"
        else:
            name_suggestion = f"Project {gid[:6]}"
            
        final_mapping[gid] = {
            "name": name_suggestion,
            "chat_count": len(titles),
            "description": "Auto-generated project group",
            "color": "#FF6B6B" # Default accent color
        }

    # Ensure output directory exists
    os.makedirs(os.path.dirname(OUTPUT_FILE), exist_ok=True)

    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        json.dump(final_mapping, f, indent=2, ensure_ascii=False)
    
    print(f"Mapping saved to {OUTPUT_FILE}")

if __name__ == "__main__":
    main()
