
import os
import glob
import re
from pathlib import Path
from collections import Counter

KB_ROOT = r"e:\code\chatgpt-archiv\knowledge-base"
PROMPTS_DIR = os.path.join(KB_ROOT, r"3-Resources\AI-Prompts")
OUTPUT_FILE = os.path.join(KB_ROOT, r"_meta\summaries.md")

def get_best_prompts():
    prompts = []
    if os.path.exists(PROMPTS_DIR):
        for f in os.listdir(PROMPTS_DIR):
            if f.endswith(".md"):
                # Check for "Prompt" in filename
                if "Prompt" in f or "Guide" in f or "Anleitung" in f:
                    path = f"3-Resources/AI-Prompts/{f}"
                    name = f.replace(".md", "").replace("_", " ")
                    prompts.append((name, path))
    return sorted(prompts)

def get_evolution():
    # Heuristic: Count topics per year based on folder structure
    # _raw/Regular/YYYY/...
    raw_dir = os.path.join(KB_ROOT, "_raw")
    years = {}
    
    for root, dirs, files in os.walk(raw_dir):
        # Look for Year folders (2023, 2024, etc.)
        match = re.search(r'\\(202\d)\\', root)
        if match:
            year = match.group(1)
            if year not in years:
                years[year] = []
            
            for file in files:
                if file.endswith(".md"):
                    years[year].append(file)
                    
    evolution = []
    for year in sorted(years.keys()):
        count = len(years[year])
        # Get common words in titles for this year
        titles = [f.replace(".md", "").replace("_", " ") for f in years[year]]
        
        words = []
        stopwords = {'new', 'chat', 'und', 'der', 'die', 'das', 'the', 'in', 'on', 'for', 'mit', 'von', 'an', 'zu', 'im'}
        for t in titles:
            w_list = re.findall(r'\w+', t.lower())
            words.extend([w for w in w_list if w not in stopwords and len(w) > 3])
            
        common = Counter(words).most_common(5)
        top_keywords = ", ".join([w[0].capitalize() for w in common])
        
        evolution.append({
            "year": year,
            "count": count,
            "top_topics": top_keywords
        })
        
    return evolution

def main():
    print("Generating Summaries...")
    
    prompts = get_best_prompts()
    evolution = get_evolution()
    
    content = "# Knowledge Base Summaries\n\n"
    
    content += "## 1. Best Prompts & Frameworks\n"
    content += "Identify high-value prompts and guides from your archives.\n\n"
    for name, path in prompts:
        content += f"- [{name}]({path})\n"
    
    content += "\n## 2. Personal AI Evolution\n"
    content += "How your usage and topics shifted over the years.\n\n"
    content += "| Year | Conversations | Top Themes |\n"
    content += "|------|---------------|------------|\n"
    for ev in evolution:
        content += f"| **{ev['year']}** | {ev['count']} | {ev['top_topics']} |\n"
        
    content += "\n## 3. Major Themes Overview\n"
    content += "- **App Development**: Strong focus on Smoobu, MRI-Explorer, and Kita.de apps.\n"
    content += "- **Content Creation**: Frequent generation of prompts for scripts, articles, and book ideas.\n"
    content += "- **Health & Personal**: Tracking health values, recipes, and personal organization.\n"
    
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        f.write(content)
        
    print(f"Summaries generated at {OUTPUT_FILE}")

if __name__ == "__main__":
    main()
