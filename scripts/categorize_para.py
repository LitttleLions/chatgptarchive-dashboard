import os
import shutil
import re
from pathlib import Path
from collections import Counter
import frontmatter

# Configuration
BASE_DIR = Path(r"e:\code\chatgpt-archiv\knowledge-base")
RAW_DIR = BASE_DIR / "_raw"
OUTPUT_DIR = BASE_DIR

# PARA Structure
STRUCTURE = {
    "1-Projects": {
        "Smoobu-App": ["smoobu", "booking", "guest", "reservation", "turnover", "calendar", "cloudflare", "hono", "d1", "ssr", "pms"],
        "MRI-Explorer": ["mri", "dicom", "viewer", "usb", "medical", "image", "series", "study", "patient"],
        "Kita-de": ["kita", "amazon", "affiliate", "revenue", "einnahmen"],
        "Coding-General": ["python", "typescript", "react", "code", "function", "class", "git", "script", "api"],
    },
    "2-Areas": {
        "Business": ["steuer", "finance", "invest", "gmbh", "umsatz", "invoice", "rechnung", "business", "money", "cost"],
        "Health": ["blutwerte", "arzt", "medizin", "krank", "schmerzen", "diagnosis", "health", "doctor", "pain", "symptom"],
        "Personal": ["reise", "urlaub", "einkauf", "haus", "garten", "hund", "katze", "personal", "travel", "home", "garden", "dog", "cat"],
        "Learning": ["learn", "study", "tutorial", "howto", "guide", "course", "education", "book", "read"],
    },
    "3-Resources": {
        "AI-Prompts": ["prompt", "system message", "instruction", "llm", "gpt"],
        "Tools": ["tool", "software", "app", "utility"],
        "Research": ["research", "paper", "study", "analysis", "data"],
    },
    "4-Archives": {
        "Unsorted": []
    }
}

def analyze_content(content, title):
    text = (title + " " + content).lower()
    scores = {}
    
    for category, subcategories in STRUCTURE.items():
        if category == "4-Archives": continue
        
        for subcat, keywords in subcategories.items():
            score = 0
            for kw in keywords:
                # Simple word boundary check could be better but 'in' is faster for now
                if kw in text:
                    score += 1
                    # Give higher weight if keyword is in title
                    if kw in title.lower():
                        score += 2
            
            if score > 0:
                scores[(category, subcat)] = score
                
    if not scores:
        return "4-Archives", "Unsorted"
        
    # Get highest score
    best_match = max(scores.items(), key=lambda x: x[1])
    return best_match[0]

def process_files():
    # Create directories
    for category, subcategories in STRUCTURE.items():
        for subcat in subcategories:
            (OUTPUT_DIR / category / subcat).mkdir(parents=True, exist_ok=True)
            
    # Iterate files
    count = 0
    # Walk through _raw including subdirectories
    for file_path in RAW_DIR.rglob("*.md"):
        try:
            post = frontmatter.load(file_path)
            content_snippet = post.content[:5000] # Analyze first 5000 chars
            title = post.get("title", file_path.stem)
            
            category, subcategory = analyze_content(content_snippet, title)
            
            # Update frontmatter
            post["para_category"] = f"{category}/{subcategory}"
            post["para_topic"] = subcategory
            
            # Save new file
            target_dir = OUTPUT_DIR / category / subcategory
            target_path = target_dir / file_path.name
            
            # Handle duplicate filenames
            if target_path.exists():
                stem = target_path.stem
                suffix = target_path.suffix
                target_path = target_dir / f"{stem}_{count}{suffix}"
            
            # Write updated content
            with open(target_path, "wb") as f:
                frontmatter.dump(post, f)
                
            count += 1
            if count % 100 == 0:
                print(f"Processed {count} files...")
                
        except Exception as e:
            print(f"Error processing {file_path}: {e}")

    print(f"Finished! Processed {count} files.")

if __name__ == "__main__":
    process_files()
