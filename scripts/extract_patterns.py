import os
import re
from pathlib import Path
import frontmatter

BASE_DIR = Path(r"e:\code\chatgpt-archiv\knowledge-base")
META_DIR = BASE_DIR / "_meta"

KEYWORDS = [
    "best practice", "anti-pattern", "design pattern", 
    "tutorial", "guide", "how-to", "roadmap", "checklist",
    "framework", "methodology", "cheat sheet"
]

def main():
    print("Extracting patterns...")
    
    patterns = []
    
    keyword_regex = re.compile(r"\b(" + "|".join([k.replace(" ", r"\s+") for k in KEYWORDS]) + r")\b", re.IGNORECASE)
    
    for root, dirs, files in os.walk(BASE_DIR):
        if "_meta" in root or "_assets" in root: continue
        
        for file in files:
            if not file.endswith(".md"): continue
            
            path = Path(root) / file
            try:
                post = frontmatter.load(path)
                title = post.get("title", path.stem)
                
                # Check title first (high value)
                if keyword_regex.search(title):
                    patterns.append({
                        "title": title,
                        "path": path.relative_to(BASE_DIR).as_posix(),
                        "type": "Title Match"
                    })
                    continue
                    
                # Check content (sampling first 2000 chars)
                if keyword_regex.search(post.content[:2000]):
                     patterns.append({
                        "title": title,
                        "path": path.relative_to(BASE_DIR).as_posix(),
                        "type": "Content Match"
                    })
            except:
                pass

    with open(META_DIR / "patterns.md", "w", encoding="utf-8") as f:
        f.write("# Patterns & Best Practices\n\n")
        f.write("Conversations containing tutorials, guides, or design patterns.\n\n")
        
        for p in sorted(patterns, key=lambda x: x['title']):
            f.write(f"- [{p['title']}]({p['path']}) ({p['type']})\n")
            
    print(f"Found {len(patterns)} patterns.")

if __name__ == "__main__":
    main()
