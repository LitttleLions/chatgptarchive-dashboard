$baseDir = "e:\code\chatgpt-archiv"

# Activate venv
. "$baseDir\venv\Scripts\Activate.ps1"

# Install dependencies
pip install python-frontmatter

# Run categorization
python "$baseDir\scripts\categorize_para.py"
