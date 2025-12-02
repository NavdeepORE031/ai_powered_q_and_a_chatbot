# Environment Variables Setup Guide

This guide explains how to configure your `.env` file and where to obtain the necessary credentials.

## Quick Start

1. **Copy the example file:**
   ```powershell
   cd backend
   Copy-Item .env.example .env
   ```

2. **Edit `.env` with your actual credentials** (see sections below)

3. **The application will automatically load variables from `.env`**

## Where to Get Credentials

### 1. OpenAI API Key (Required for AI Features)

**What it's for:** Powers the chatbot's AI responses and document embeddings.

**How to get it:**
1. Go to [https://platform.openai.com/](https://platform.openai.com/)
2. Sign up or log in
3. Navigate to [API Keys](https://platform.openai.com/api-keys)
4. Click "Create new secret key"
5. Copy the key immediately (you won't see it again)
6. Paste it in `.env` as `OPENAI_API_KEY=sk-...`

**Cost:** Pay-as-you-go. Check [pricing](https://openai.com/pricing) for current rates.

**Free tier:** New accounts get $5 in free credits.

---

### 2. Vector Database Options

#### Option A: Pinecone (Recommended for Production)

**What it's for:** Stores document embeddings for semantic search.

**How to get it:**
1. Go to [https://www.pinecone.io/](https://www.pinecone.io/)
2. Sign up for free account
3. Create a new index:
   - Name: `document-chatbot` (or your choice)
   - Dimensions: `1536` (for `text-embedding-3-small`)
   - Metric: `cosine`
4. Get your API key from the dashboard
5. Get your environment (e.g., `us-east-1-aws`)
6. Add to `.env`:
   ```
   PINECONE_API_KEY=your_key_here
   PINECONE_ENVIRONMENT=us-east-1-aws
   PINECONE_INDEX_NAME=document-chatbot
   ```

**Free tier:** 1 index, 100K vectors, suitable for development.

#### Option B: ChromaDB (Good for Development)

**What it's for:** Local vector database, no cloud needed.

**How to get it:**
- No API key needed!
- Just set in `.env`:
  ```
  CHROMA_PERSIST_DIRECTORY=./chroma_db
  ```
- Install: `pip install chromadb`

**Free:** Completely free, runs locally.

#### Option C: Weaviate (Self-hosted or Cloud)

**What it's for:** Alternative vector database.

**How to get it:**
1. Self-hosted: Run locally (no API key needed)
2. Cloud: Sign up at [Weaviate Cloud](https://console.weaviate.io/)
3. Add to `.env`:
   ```
   WEAVIATE_URL=http://localhost:8080
   WEAVIATE_API_KEY=your_key_here  # Only if using cloud
   ```

---

### 3. Database Configuration

#### Option A: PostgreSQL (Recommended for Production)

**What it's for:** Stores chat history, user data, document metadata.

**How to set up:**
1. **Local PostgreSQL:**
   - Install from [postgresql.org](https://www.postgresql.org/download/)
   - Create database: `CREATE DATABASE chatbot_db;`
   - Connection string:
     ```
     DATABASE_URL=postgresql://username:password@localhost:5432/chatbot_db
     ```

2. **Cloud PostgreSQL (Free options):**
   - [Supabase](https://supabase.com/) - Free tier available
   - [Neon](https://neon.tech/) - Serverless PostgreSQL, free tier
   - [Railway](https://railway.app/) - Free tier available
   - Copy connection string from dashboard

#### Option B: SQLite (Good for Development)

**What it's for:** Simple local database, no setup needed.

**How to set up:**
- Just set in `.env`:
  ```
  DATABASE_URL=sqlite:///./chatbot.db
  ```
- No installation needed, works out of the box.

---

### 4. File Storage

#### Option A: Local Storage (Default)

**What it's for:** Stores uploaded PDFs and documents.

**How to set up:**
- Just set in `.env`:
  ```
  UPLOAD_DIRECTORY=./uploads
  MAX_FILE_SIZE_MB=10
  ```
- The directory will be created automatically.

#### Option B: AWS S3 (For Production)

**What it's for:** Scalable cloud storage for documents.

**How to get it:**
1. Sign up at [AWS](https://aws.amazon.com/)
2. Go to IAM → Users → Create user
3. Attach policy: `AmazonS3FullAccess` (or create custom policy)
4. Create access key (Access Key ID and Secret Access Key)
5. Create S3 bucket
6. Add to `.env`:
   ```
   AWS_ACCESS_KEY_ID=your_access_key
   AWS_SECRET_ACCESS_KEY=your_secret_key
   AWS_S3_BUCKET_NAME=your-bucket-name
   AWS_REGION=us-east-1
   ```

---

### 5. Security Configuration

#### Secret Key

**What it's for:** JWT token signing for authentication.

**How to generate:**
```powershell
# PowerShell
-join ((48..57) + (65..90) + (97..122) | Get-Random -Count 32 | ForEach-Object {[char]$_})
```

Or use an online generator: [randomkeygen.com](https://randomkeygen.com/)

Add to `.env`:
```
SECRET_KEY=your_generated_secret_key_here
```

**Important:** Use a strong, random key in production!

---

## Minimum Configuration for Development

For a quick start, you only need:

```env
# Required
OPENAI_API_KEY=sk-your-key-here

# Use local options (no API keys needed)
CHROMA_PERSIST_DIRECTORY=./chroma_db
DATABASE_URL=sqlite:///./chatbot.db
UPLOAD_DIRECTORY=./uploads

# Server (defaults work fine)
HOST=0.0.0.0
PORT=8000
FRONTEND_URL=http://localhost:5173
```

---

## Production Checklist

Before deploying to production:

- [ ] Change `SECRET_KEY` to a strong random value
- [ ] Set `DEBUG=False`
- [ ] Use PostgreSQL (not SQLite)
- [ ] Use Pinecone or cloud vector database
- [ ] Use AWS S3 or cloud storage
- [ ] Set proper `FRONTEND_URL` (your domain)
- [ ] Enable monitoring (Sentry, etc.)
- [ ] Review all API keys and secrets
- [ ] Never commit `.env` to version control

---

## Troubleshooting

### "Module not found: pydantic_settings"
```powershell
pip install pydantic-settings
```

### "OPENAI_API_KEY not found"
- Check `.env` file exists in `backend/` directory
- Verify the key starts with `sk-`
- Make sure there are no spaces around `=`

### "Database connection failed"
- Verify `DATABASE_URL` format is correct
- For PostgreSQL: ensure database exists and credentials are correct
- Check database server is running

### "Vector database error"
- For Pinecone: verify API key, environment, and index name
- For ChromaDB: ensure directory path is writable
- Check you've installed required packages

---

## Need Help?

- Check the main [README.md](README.md)
- Review FastAPI docs: [fastapi.tiangolo.com](https://fastapi.tiangolo.com/)
- OpenAI API docs: [platform.openai.com/docs](https://platform.openai.com/docs)

