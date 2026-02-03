import os
import datetime
from pathlib import Path
import frontmatter
from collections import defaultdict

BASE_DIR = Path(r"e:\code\chatgpt-archiv\knowledge-base")
META_DIR = BASE_DIR / "_meta"
META_DIR.mkdir(exist_ok=True)

def build_indexes():
    print("Building indexes...")
    
    files_metadata = []
    
    # Scan all PARA folders (excluding _raw, _assets, _meta)
    for category in ["1-Projects", "2-Areas", "3-Resources", "4-Archives"]:
        cat_dir = BASE_DIR / category
        if not cat_dir.exists(): continue
        
        for root, dirs, files in os.walk(cat_dir):
            for file in files:
                if not file.endswith(".md"): continue
                
                path = Path(root) / file
                try:
                    post = frontmatter.load(path)
                    
                    # Get relative path for linking
                    rel_path = path.relative_to(BASE_DIR).as_posix()
                    
                    metadata = {
                        "path": rel_path,
                        "title": post.get("title", path.stem),
                        "created": post.get("created"),
                        "updated": post.get("updated"),
                        "topic": post.get("para_topic", "Unsorted"),
                        "category": category
                    }
                    
                    # Handle date parsing if needed (sometimes string, sometimes datetime object)
                    if isinstance(metadata["created"], str):
                        try:
                            metadata["created"] = datetime.datetime.fromisoformat(metadata["created"].replace("Z", "+00:00"))
                        except:
                            metadata["created"] = None
                            
                    files_metadata.append(metadata)
                except Exception as e:
                    print(f"Error reading {path}: {e}")

    # 1. Topic Index
    topic_map = defaultdict(list)
    for item in files_metadata:
        topic_map[item["topic"]].append(item)
        
    with open(META_DIR / "topic-index.md", "w", encoding="utf-8") as f:
        f.write("# Topic Index\n\n")
        
        for topic in sorted(topic_map.keys()):
            f.write(f"## {topic}\n")
            # Sort by title
            for item in sorted(topic_map[topic], key=lambda x: x["title"]):
                f.write(f"- [{item['title']}]({item['path']})\n")
            f.write("\n")

    # 2. Chronological Index
    # Sort by created date, newest first
    sorted_by_date = sorted([f for f in files_metadata if f["created"]], key=lambda x: x["created"], reverse=True)
    
    with open(META_DIR / "chronological.md", "w", encoding="utf-8") as f:
        f.write("# Chronological Index\n\n")
        
        current_month = ""
        for item in sorted_by_date:
            date_str = item["created"].strftime("%Y-%m")
            if date_str != current_month:
                current_month = date_str
                f.write(f"## {current_month}\n")
            
            day_str = item["created"].strftime("%d")
            f.write(f"- {day_str}: [{item['title']}]({item['path']}) ({item['category']}/{item['topic']})\n")

    # 3. Stats
    with open(META_DIR / "stats.md", "w", encoding="utf-8") as f:
        f.write("# Archive Statistics\n\n")
        f.write(f"Total Conversations: {len(files_metadata)}\n\n")
        
        f.write("## By Category\n")
        cat_counts = Counter([x["category"] for x in files_metadata])
        for cat, count in cat_counts.most_common():
            f.write(f"- {cat}: {count}\n")
            
        f.write("\n## By Topic\n")
        topic_counts = Counter([x["topic"] for x in files_metadata])
        for topic, count in topic_counts.most_common():
            f.write(f"- {topic}: {count}\n")

    print("Indexes built successfully!")
    
from collections import Counter

if __name__ == "__main__":
    build_indexes()
