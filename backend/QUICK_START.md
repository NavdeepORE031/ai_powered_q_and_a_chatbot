# Quick Start Guide - Environment Setup

## Step-by-Step Setup

### 1. Install Dependencies

```powershell
cd backend
.\setup_venv.ps1
```

This will:
- Create virtual environment
- Install all required packages (including `pydantic-settings`)

### 2. Create .env File

```powershell
.\setup_env.ps1
```

Or manually:
```powershell
Copy-Item .env.example .env
```

### 3. Get Your OpenAI API Key (Required)

1. Go to: https://platform.openai.com/api-keys
2. Sign up or log in
3. Click "Create new secret key"
4. Copy the key (starts with `sk-`)
5. Open `.env` file
6. Replace `your_openai_api_key_here` with your actual key:
   ```
   OPENAI_API_KEY=sk-your-actual-key-here
   ```

### 4. Configure Database (Choose One)

**Option A: SQLite (Easiest - No Setup)**
```
DATABASE_URL=sqlite:///./chatbot.db
```

**Option B: PostgreSQL**
1. Install PostgreSQL or use a cloud service (Supabase, Neon, Railway)
2. Create a database
3. Update `.env`:
   ```
   DATABASE_URL=postgresql://username:password@localhost:5432/chatbot_db
   ```

### 5. Configure Vector Database (Choose One)

**Option A: ChromaDB (Easiest - No API Key)**
```
CHROMA_PERSIST_DIRECTORY=./chroma_db
```
No additional setup needed!

**Option B: Pinecone (Cloud-based)**
1. Sign up at: https://www.pinecone.io/
2. Create an index (dimensions: 1536)
3. Get API key and environment from dashboard
4. Update `.env`:
   ```
   PINECONE_API_KEY=your_key
   PINECONE_ENVIRONMENT=us-east-1-aws
   PINECONE_INDEX_NAME=document-chatbot
   ```

### 6. Test the Setup

```powershell
# Activate virtual environment
.\venv\Scripts\Activate.ps1

# Run the server
uvicorn app.main:app --reload
```

Visit: http://localhost:8000

You should see: `{"message": "Backend running successfully!", "status": "healthy", "version": "1.0.0"}`

## Minimum Working Configuration

For a quick test, your `.env` file only needs:

```env
OPENAI_API_KEY=sk-your-key-here
CHROMA_PERSIST_DIRECTORY=./chroma_db
DATABASE_URL=sqlite:///./chatbot.db
UPLOAD_DIRECTORY=./uploads
```

Everything else has sensible defaults!

## Need More Help?

- **Detailed credential guide:** See [ENV_SETUP_GUIDE.md](ENV_SETUP_GUIDE.md)
- **Full documentation:** See [README.md](README.md)

## Common Issues

**"ModuleNotFoundError: No module named 'pydantic_settings'"**
```powershell
pip install pydantic-settings
```

**"OPENAI_API_KEY not found"**
- Make sure `.env` file exists in `backend/` directory
- Check the key doesn't have quotes around it
- Verify the key starts with `sk-`

**"Config file not loading"**
- Ensure `.env` is in the same directory as `app/` folder
- Check file encoding is UTF-8
- No spaces around `=` sign in `.env` file

