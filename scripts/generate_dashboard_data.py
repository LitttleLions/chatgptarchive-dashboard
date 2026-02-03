
import json
import os
import glob
import re
from pathlib import Path
from datetime import datetime

KB_ROOT = r"e:\code\chatgpt-archiv\knowledge-base"
DASHBOARD_DATA_DIR = os.path.join(KB_ROOT, "dashboard", "public")
DATA_FILE = os.path.join(DASHBOARD_DATA_DIR, "data.json")
PROJECT_MAPPING_FILE = os.path.join(KB_ROOT, "_meta", "project-mapping.json")
CONVERSATIONS_FILE = r"e:\code\chatgpt-archiv\archiv.2026 02 02\conversations.json"

def extract_metadata(file_path):
    """Extract title and dates from frontmatter"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read(2048) # Read first 2KB
            
        # Parse YAML frontmatter
        match = re.search(r'^---\s+(.*?)\s+---', content, re.DOTALL)
        if match:
            yaml_text = match.group(1)
            title_m = re.search(r'title:\s*"(.*?)"', yaml_text)
            created_m = re.search(r'created:\s*([\d-]+\s[\d:]+)', yaml_text)
            
            title = title_m.group(1) if title_m else None
            created = created_m.group(1) if created_m else None
            
            return title, created
    except Exception as e:
        pass
    return None, None

def normalize_title(title):
    """Normalize title for matching (remove special chars, lowercase)"""
    if not title: return ""
    return re.sub(r'[^\w\s]', '', title).lower().replace('_', ' ').strip()

def scan_para_structure():
    structure = {
        "projects": [],
        "areas": [],
        "resources": [],
        "archives": []
    }
    
    keys_map = {
        "1-Projects": "projects",
        "2-Areas": "areas",
        "3-Resources": "resources",
        "4-Archives": "archives"
    }
    
    all_files_map = {} # Mapping normalized_title -> relative_path
    all_files_list = [] # List of all files with metadata

    total_files = 0
    
    for folder_name, key in keys_map.items():
        folder_path = os.path.join(KB_ROOT, folder_name)
        if not os.path.exists(folder_path):
            continue
            
        items = []
        for item in os.listdir(folder_path):
            item_path = os.path.join(folder_path, item)
            
            if os.path.isdir(item_path):
                # Subfolder
                files_in_subfolder = []
                for md_file in Path(item_path).rglob("*.md"):
                    rel_path = md_file.relative_to(KB_ROOT)
                    path_str = str(rel_path).replace("\\", "/")
                    
                    real_title, created_date = extract_metadata(md_file)
                    display_name = real_title if real_title else md_file.stem.replace("_", " ")
                    
                    file_info = {
                        "name": display_name,
                        "path": path_str,
                        "date": created_date
                    }
                    files_in_subfolder.append(file_info)
                    
                    # Add to global map
                    norm_key = normalize_title(display_name)
                    all_files_map[norm_key] = path_str
                    # Also try stem
                    all_files_map[normalize_title(md_file.stem)] = path_str
                    
                    all_files_list.append(file_info)
                    total_files += 1
                
                # Sort by date desc (if available), else name
                files_in_subfolder.sort(key=lambda x: x.get('date') or "", reverse=True)
                
                items.append({
                    "name": item,
                    "type": "folder",
                    "count": len(files_in_subfolder),
                    "path": f"{folder_name}/{item}",
                    "files": files_in_subfolder
                })
                
            elif item.endswith(".md"):
                # Single file in root category
                real_title, created_date = extract_metadata(item_path)
                display_name = real_title if real_title else item.replace(".md", "").replace("_", " ")
                path_str = f"{folder_name}/{item}"
                
                file_info = {
                    "name": display_name,
                    "type": "file",
                    "path": path_str,
                    "date": created_date
                }
                items.append(file_info)
                
                norm_key = normalize_title(display_name)
                all_files_map[norm_key] = path_str
                all_files_list.append(file_info)
                total_files += 1
        
        structure[key] = sorted(items, key=lambda x: x['name'])

    return structure, total_files, all_files_map

def enrich_projects_with_files(file_map):
    """Load conversations.json and map chats to files for each gizmo project"""
    print("Loading conversations.json...")
    try:
        with open(CONVERSATIONS_FILE, 'r', encoding='utf-8') as f:
            convs = json.load(f)
    except Exception as e:
        print(f"Error loading conversations: {e}")
        return {}

    # Load mapping
    if os.path.exists(PROJECT_MAPPING_FILE):
        with open(PROJECT_MAPPING_FILE, 'r', encoding='utf-8') as f:
            projects_meta = json.load(f)
    else:
        projects_meta = {}

    # Iterate conversations
    for c in convs:
        gid = c.get('gizmo_id')
        if gid and gid in projects_meta:
            title = c.get('title', '')
            norm_title = normalize_title(title)
            
            # Try to find file
            path = file_map.get(norm_title)
            
            # If not found, try simple heuristic (some characters might differ)
            if not path:
                # Naive fallback: loop keys? Too slow for 1000 files x 1000 chats
                pass
            
            if 'files' not in projects_meta[gid]:
                projects_meta[gid]['files'] = []
                
            if path:
                projects_meta[gid]['files'].append({
                    "name": title,
                    "path": path,
                    "date": c.get('create_time') # or extract from md
                })

    return projects_meta

def main():
    print("Scanning Knowledge Base...")
    para_structure, total_files, file_map = scan_para_structure()
    
    print("Enriching Project Data...")
    enriched_projects = enrich_projects_with_files(file_map)

    # Compile data
    master_data = {
        "stats": {
            "total_files": total_files,
            "para_breakdown": {k: len(v) for k,v in para_structure.items()}
        },
        "structure": para_structure,
        "native_projects": enriched_projects
    }
    
    # Ensure output dir exists
    os.makedirs(DASHBOARD_DATA_DIR, exist_ok=True)
    
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(master_data, f, indent=2, ensure_ascii=False)
        
    print(f"Dashboard data generated at {DATA_FILE}")

if __name__ == "__main__":
    main()
