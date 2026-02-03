"""
search_api.py - FastAPI Backend for Search
Run with: uvicorn api.search_api:app --reload
"""

import sqlite3
from pathlib import Path
from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Optional
from pydantic import BaseModel

app = FastAPI()

# Enable CORS for local development (Vite runs on port 5173)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify ["http://localhost:5173"]
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

BASE_DIR = Path(r"e:\code\chatgpt-archiv\knowledge-base")
DB_PATH = BASE_DIR / "_meta" / "search.db"

class SearchResult(BaseModel):
    title: str
    path: str
    snippet: str
    date: str
    category: str

class FileResponse(BaseModel):
    path: str
    content: str
    error: Optional[str] = None

@app.get("/api/file", response_model=FileResponse)
def get_file(path: str = Query(..., min_length=1)):
    """Fetch file content directly from SQLite index (faster than FS)"""
    if not DB_PATH.exists():
        return FileResponse(path=path, content="", error="Database not found")

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    
    try:
        # Normalize slashes just in case
        normalized_path = path.replace("\\", "/")
        
        # Try finding exact match
        c.execute("SELECT content FROM conversations WHERE path = ?", (normalized_path,))
        row = c.fetchone()
        
        if row:
            return FileResponse(path=path, content=row["content"])
            
        # Fallback: Try matching end of path if relative path differs
        c.execute("SELECT content FROM conversations WHERE path LIKE ?", (f"%{normalized_path}",))
        row = c.fetchone()
        
        if row:
            return FileResponse(path=path, content=row["content"])
            
        return FileResponse(path=path, content="", error="File not found in index")
        
    except Exception as e:
        print(f"File fetch error: {e}")
        return FileResponse(path=path, content="", error=str(e))
    finally:
        conn.close()

@app.get("/api/search", response_model=List[SearchResult])
def search(q: str = Query(..., min_length=2)):
    """Search conversations using SQLite FTS5"""
    if not DB_PATH.exists():
        return []

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    
    # FTS5 search query with snippet function
    # snippet(conversations, 1, '<b>', '</b>', '...', 64) -> column 1 is 'content'
    try:
        query = f"""
            SELECT 
                title, 
                path, 
                snippet(conversations, 1, '<mark>', '</mark>', '...', 30) as snippet,
                date,
                category
            FROM conversations 
            WHERE conversations MATCH ? 
            ORDER BY rank 
            LIMIT 50
        """
        # FTS5 syntax: wrap in quotes for phrase searches or use near operators
        # Simple approach: assume standard FTS query string
        c.execute(query, (q,))
        rows = c.fetchall()
        
        results = []
        for row in rows:
            results.append({
                "title": row["title"],
                "path": row["path"],
                "snippet": row["snippet"],
                "date": row["date"],
                "category": row["category"]
            })
            
        return results
        
    except Exception as e:
        print(f"Search error: {e}")
        return []
    finally:
        conn.close()

@app.get("/api/health")
def health():
    return {"status": "ok", "index_exists": DB_PATH.exists()}
