"""
analyze_collaboration.py - AI Collaboration Style Analysis (Erweitert)

Analysiert wie AI genutzt wird:
- Werkzeug: Kurze, aufgabenbasierte Anfragen
- Sparringspartner: Diskussionen, Vor-/Nachteile
- Executor: Mach X, Implementiere Y
- Lehrer: Erklaere mir, Wie funktioniert
"""

import json
import os
import random
import re
from datetime import datetime
from collections import Counter

INPUT_DIR = r"e:\code\chatgpt-archiv\archiv.2026 02 02"
OUTPUT_FILE = r"e:\code\chatgpt-archiv\knowledge-base\_meta\collaboration-analysis.md"

SAMPLE_SIZE = 350  # Erhoehte Sample Size

# Patterns fuer Nutzungsstile
STYLE_PATTERNS = {
    "Werkzeug": [
        r"^(mach|erstelle|generiere|konvertiere|formatiere)",
        r"(translate|convert|format|generate|create)\b",
    ],
    "Sparringspartner": [
        r"(was meinst|was denkst|how about|what if)",
        r"(pro.*con|vor.*nachteil|option)",
        r"(diskutier|brainstorm|spar with)",
    ],
    "Executor": [
        r"(implementier|deploy|build|code|schreib.*code)",
        r"(fix.*bug|debug|refactor)",
        r"(erstell.*script|write.*function)",
    ],
    "Lehrer": [
        r"(erklaer|explain|teach|learn)",
        r"(wie funktioniert|how does|what is)",
        r"(warum|why|versteh.*nicht)",
    ],
}


def extract_text_from_message(message):
    """Extrahiert Text aus einer Message."""
    if not message:
        return ""
    content = message.get("content", {})
    parts = content.get("parts", [])
    return " ".join([str(p) for p in parts if isinstance(p, str)])


def classify_style(text):
    """Klassifiziert den Nutzungsstil basierend auf Patterns."""
    text = text.lower()
    scores = Counter()
    
    for style, patterns in STYLE_PATTERNS.items():
        for pattern in patterns:
            if re.search(pattern, text, re.IGNORECASE):
                scores[style] += 1
    
    if not scores:
        return "Neutral"
    return scores.most_common(1)[0][0]


def main():
    json_path = os.path.join(INPUT_DIR, "conversations.json")
    print("=" * 50)
    print("AI Collaboration Style Analysis (Erweitert)")
    print("=" * 50)
    print(f"\nLade {json_path}...")
    
    try:
        with open(json_path, 'r', encoding='utf-8') as f:
            all_convs = json.load(f)
    except FileNotFoundError:
        print("conversations.json not found")
        return

    sample_size = min(len(all_convs), SAMPLE_SIZE)
    sample = random.sample(all_convs, sample_size)
    
    user_lens = []
    ai_lens = []
    user_questions = 0
    
    style_counts = Counter()
    conv_styles = []
    
    print(f"Analysiere {sample_size} Konversationen...\n")
    
    for conv in sample:
        mapping = conv.get('mapping', {})
        conv_text = ""
        
        for node_id, node in mapping.items():
            message = node.get('message')
            if message:
                role = message.get('author', {}).get('role')
                parts = message.get('content', {}).get('parts', [])
                text = " ".join([str(p) for p in parts if isinstance(p, str)])
                
                if role == 'user':
                    user_lens.append(len(text))
                    conv_text += " " + text
                    if "?" in text:
                        user_questions += 1
                elif role == 'assistant':
                    ai_lens.append(len(text))
        
        # Klassifiziere Konversation
        if len(conv_text) > 20:
            style = classify_style(conv_text)
            style_counts[style] += 1
            conv_styles.append({
                "title": conv.get("title", "Untitled"),
                "style": style
            })
                    
    avg_user = sum(user_lens) / len(user_lens) if user_lens else 0
    avg_ai = sum(ai_lens) / len(ai_lens) if ai_lens else 0
    ratio = avg_ai / avg_user if avg_user > 0 else 0
    question_rate = int(user_questions/len(user_lens)*100) if user_lens else 0
    
    # JSON Export
    json_data = {
        "stats": {
            "avg_user_len": int(avg_user),
            "avg_ai_len": int(avg_ai),
            "ratio": round(ratio, 1),
            "question_rate": question_rate
        },
        "style_counts": dict(style_counts),
        "style_definitions": {
            "Werkzeug": "Kurze, aufgabenbasierte Anfragen",
            "Sparringspartner": "Diskussionen, Vergleiche, Meinungen",
            "Executor": "Implementierung, Code schreiben",
            "Lehrer": "Erklaerungen, Lernen, Verstaendnis",
            "Neutral": "Keine klare Kategorie"
        }
    }
    
    json_file = OUTPUT_FILE.replace(".md", ".json")
    with open(json_file, 'w', encoding='utf-8') as f:
        json.dump(json_data, f, indent=2)
    
    # Generiere Markdown mit Erklaerungen
    content = "# AI Collaboration Style Analysis\n\n"
    content += f"> Basierend auf {sample_size} Konversationen (Sample)\n"
    content += f"> Generiert: {datetime.now().strftime('%Y-%m-%d %H:%M')}\n\n"
    content += "---\n\n"
    
    content += "## 1. Verbosity Balance\n\n"
    content += "Dieses Verhaeltnis zeigt, wer mehr redet. Ein hohes Ratio (AI redet viel) deutet auf Lernen/Erklaeren hin. Ein niedriges Ratio (User redet viel) deutet auf komplexe Instruktionen hin.\n\n"
    content += f"- **Du schreibst im Schnitt**: {int(avg_user)} Zeichen\n"
    content += f"- **AI antwortet im Schnitt**: {int(avg_ai)} Zeichen\n"
    content += f"- **Verhaeltnis (Ratio)**: 1 : {ratio:.1f}\n\n"
    
    content += "---\n\n"
    
    content += "## 2. Inquisitiveness\n\n"
    content += "Wie oft stellst du Fragen? Eine hohe Rate deutet auf Informationssuche hin, eine niedrige Rate auf Instruktion/Befehle.\n\n"
    content += f"- **Fragen gestellt**: {user_questions} in {len(user_lens)} Nachrichten\n"
    content += f"- **Frage-Rate**: {question_rate}%\n\n"
    content += "---\n\n"
    
    content += "## 3. Nutzungsstil-Verteilung\n\n"
    content += "Wie nutzt du ChatGPT meistens?\n\n"
    
    for style, count in style_counts.most_common():
        pct = count / sample_size * 100
        bar = "█" * int(pct / 5)
        content += f"- **{style}**: {count} ({pct:.1f}%) {bar}\n"
    
    content += "\n### Was bedeuten diese Stile?\n\n"
    content += "- **Werkzeug**: Du nutzt AI effizient fuer 'Tasks' (Formatieren, Uebersetzen, Generieren). Du bist der Chef, AI ist das Tool.\n"
    content += "- **Sparringspartner**: Du suchst Meinungen, Kritik oder Brainstorming. Ihr seid auf Augenhoehe.\n"
    content += "- **Executor**: Du laesst die AI die 'Arbeit' machen (Code schreiben, Texte verfassen). Die AI ist der Arbeiter.\n"
    content += "- **Lehrer**: Du willst Dinge verstehen. Die AI ist der Experte/Mentor.\n"
    
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        f.write(content)
        
    print(f"✓ Analyse gespeichert unter: {OUTPUT_FILE}")
    print(f"✓ JSON-Daten gespeichert unter: {json_file}")

if __name__ == "__main__":
    main()
