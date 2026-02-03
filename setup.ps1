# Clone converter tool if it doesn't exist
if (-not (Test-Path "converter")) {
    git clone https://github.com/daugaard47/ChatGPT_Conversations_To_Markdown.git converter
}

# Setup Python environment
if (-not (Test-Path "venv")) {
    python -m venv venv
}

# Activate venv and install dependencies
.\venv\Scripts\Activate.ps1

if (Test-Path "converter/requirements.txt") {
    pip install -r converter/requirements.txt
}

# Install additional requirements for our scripts
pip install tqdm python-dateutil
