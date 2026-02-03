import os
from pathlib import Path
import frontmatter

BASE_DIR = Path(r"e:\code\chatgpt-archiv\knowledge-base")
PROJECTS_DIR = BASE_DIR / "1-Projects"
META_DIR = BASE_DIR / "_meta"

def main():
    print("Finding cross-references...")
    
    # 1. Identify Projects (Entities)
    projects = [d.name for d in PROJECTS_DIR.iterdir() if d.is_dir()]
    print(f"Tracking references for: {projects}")
    
    # Map project -> keywords (simple for now: just the project folder name, lowercase)
    # Enhance: Smoobu-App -> ["smoobu"]
    project_keywords = {}
    for p in projects:
        # Simple heuristic: remove "-App", "-Explorer", "Coding-"
        clean_name = p.lower().replace("-app", "").replace("-explorer", "").replace("coding-", "")
        keywords = [clean_name]
        
        if "kita" in clean_name: keywords.append("kita.de")
        if "mri" in clean_name: keywords.append("dicom")
        
        project_keywords[p] = keywords

    refs = {p: [] for p in projects} # Who is mentioning p?

    # 2. Scan all files
    for root, dirs, files in os.walk(BASE_DIR):
        if "_meta" in root or "_assets" in root: continue
        
        for file in files:
            if not file.endswith(".md"): continue
            
            path = Path(root) / file
            
            # Determine current context (which project/area are we in?)
            try:
                rel_path = path.relative_to(BASE_DIR)
                # e.g. 1-Projects/Smoobu-App/file.md
                # or 2-Areas/Business/file.md
                
                parts = rel_path.parts
                current_context = parts[1] if len(parts) > 1 else "Unknown"
                
                # Check for mentions
                # Optimization: check title first, then content if needed (or just simple string search)
                # To be fast, we read file content
                try:
                    post = frontmatter.load(path)
                    content_lower = (post.content + " " + post.get("title", "")).lower()
                    
                    for project, keywords in project_keywords.items():
                        # Don't find self-references (if we are inside the project folder)
                        if project == current_context: continue
                        
                        for kw in keywords:
                            if kw in content_lower:
                                # Found a reference!
                                refs[project].append({
                                    "source_path": rel_path.as_posix(),
                                    "source_title": post.get("title", path.stem),
                                    "context": current_context
                                })
                                break # One keyword match is enough per project
                except:
                    pass
                    
            except Exception as e:
                print(e)

    # 3. Generate Report
    with open(META_DIR / "cross-references.md", "w", encoding="utf-8") as f:
        f.write("# Project Cross-References\n\n")
        f.write("Where projects are mentioned outside their own folder.\n\n")
        
        for project in sorted(projects):
            mentions = refs[project]
            if not mentions: continue
            
            f.write(f"## {project}\n")
            f.write(f"Mentioned in {len(mentions)} other files.\n\n")
            
            # Group by Context
            by_context = {}
            for m in mentions:
                c = m['context']
                if c not in by_context: by_context[c] = []
                by_context[c].append(m)
                
            for context, items in by_context.items():
                f.write(f"### In {context}\n")
                for item in items[:5]: # Limit to 5 per context to avoid clutter
                    f.write(f"- [{item['source_title']}]({item['source_path']})\n")
                if len(items) > 5:
                    f.write(f"- ... and {len(items)-5} more\n")
                f.write("\n")

    print("Cross-references generated!")

if __name__ == "__main__":
    main()
