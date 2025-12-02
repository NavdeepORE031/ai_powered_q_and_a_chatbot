# Backend Setup

## Prerequisites

- Python 3.8 or higher
- pip (Python package manager)

## Virtual Environment Setup

### Option 1: Using Batch Script (Recommended for Windows CMD)

```bash
cd backend
setup_venv.bat
```

### Option 2: Using PowerShell Script

```powershell
cd backend
.\setup_venv.ps1
```

### Option 3: Manual Setup

1. Create virtual environment:
```bash
python -m venv venv
```

2. Activate virtual environment:
   - **CMD**: `venv\Scripts\activate.bat`
   - **PowerShell**: `.\venv\Scripts\Activate.ps1`

3. Upgrade pip:
```bash
python -m pip install --upgrade pip
```

4. Install dependencies:
```bash
pip install -r requirements.txt
```

## Environment Variables

### Quick Setup

**Option 1: Using PowerShell Script (Recommended)**
```powershell
cd backend
.\setup_env.ps1
```

**Option 2: Manual Setup**
```powershell
cd backend
Copy-Item .env.example .env
```

### Configuration

1. Open `.env` file in your editor
2. Fill in your API keys and credentials
3. **See [ENV_SETUP_GUIDE.md](ENV_SETUP_GUIDE.md) for detailed instructions on where to get credentials**

### Minimum Required for Development

- `OPENAI_API_KEY` - Get from [OpenAI Platform](https://platform.openai.com/api-keys)
- `CHROMA_PERSIST_DIRECTORY=./chroma_db` - Local vector DB (no API key needed)
- `DATABASE_URL=sqlite:///./chatbot.db` - Local database (no setup needed)

**Note:** The application automatically loads variables from `.env` file.

## Running the Server

After activating the virtual environment:

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Or use the default settings:
```bash
uvicorn app.main:app --reload
```

## Deactivating Virtual Environment

When you're done working:
```bash
deactivate
```

## Project Structure

```
backend/
├── app/
│   ├── main.py          # FastAPI application
│   └── config.py        # Configuration management
├── requirements.txt     # Python dependencies
├── .env.example         # Environment variables template
├── ENV_SETUP_GUIDE.md   # Detailed guide for getting credentials
├── setup_venv.bat       # Windows batch setup script
├── setup_venv.ps1       # PowerShell setup script
├── setup_env.ps1        # Environment setup script
└── venv/               # Virtual environment (created after setup)
```

