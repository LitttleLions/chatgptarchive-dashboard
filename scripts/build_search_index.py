"""
build_search_index.py - Indizes Markdown files into SQLite FTS5
"""

import os
import sqlite3
import frontmatter
from pathlib import Path
from datetime import datetime

BASE_DIR = Path(r"e:\code\chatgpt-archiv\knowledge-base")
META_DIR = BASE_DIR / "_meta"
DB_PATH = META_DIR / "search.db"

PARA_DIRS = ["1-Projects", "2-Areas", "3-Resources", "4-Archives"]

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    # FTS5 Virtual Table for full-text search
    c.execute('''
        CREATE VIRTUAL TABLE IF NOT EXISTS conversations USING fts5(
            title, 
            content, 
            path, 
            date, 
            category,
            tokenize = 'porter'
        )
    ''')
    # Clear existing index to rebuild
    c.execute('DELETE FROM conversations')
    conn.commit()
    return conn

def index_files(conn):
    c = conn.cursor()
    count = 0
    
    print(f"Indexing files from {BASE_DIR}...")
    
    for para_dir in PARA_DIRS:
        dir_path = BASE_DIR / para_dir
        if not dir_path.exists():
            continue
            
        for root, dirs, files in os.walk(dir_path):
            if "_raw" in root or "_assets" in root:
                continue
                
            for file in files:
                if not file.endswith(".md"):
                    continue
                    
                path = Path(root) / file
                rel_path = path.relative_to(BASE_DIR).as_posix()
                
                try:
                    post = frontmatter.load(path)
                    title = post.get("title", path.stem)
                    date = str(post.get("create_time", ""))
                    # Convert timestamp if needed, or just store as string
                    # Assuming nice string or empty
                    
                    category = post.get("para_category", para_dir)
                    content = post.content
                    
                    c.execute('''
                        INSERT INTO conversations (title, content, path, date, category)
                        VALUES (?, ?, ?, ?, ?)
                    ''', (title, content, rel_path, date, category))
                    
                    count += 1
                    if count % 100 == 0:
                        print(f"Indexed {count} files...")
                        
                except Exception as e:
                    print(f"Error indexing {rel_path}: {e}")

    conn.commit()
    return count

def main():
    if not META_DIR.exists():
        META_DIR.mkdir(parents=True)
        
    print(f"Building Search Index in {DB_PATH}...")
    conn = init_db()
    
    start = datetime.now()
    total = index_files(conn)
    duration = (datetime.now() - start).total_seconds()
    
    print(f"\n✓ Indexed {total} conversations in {duration:.2f}s")
    
    # Test query
    print("\nTest search for 'python':")
    c = conn.cursor()
    c.execute("SELECT title FROM conversations WHERE conversations MATCH 'python' LIMIT 3")
    for row in c.fetchall():
        print(f"- {row[0]}")
        
    conn.close()

if __name__ == "__main__":
    main()
