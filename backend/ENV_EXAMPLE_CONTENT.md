# .env.example File Content

Since `.env.example` is in `.gitignore`, here's the content you should create manually:

Create a file named `.env.example` in the `backend/` directory with the following content:

```env
# Server Configuration
HOST=0.0.0.0
PORT=8000
DEBUG=True
FRONTEND_URL=http://localhost:5173

# Database Configuration
# PostgreSQL example:
# DATABASE_URL=postgresql://username:password@localhost:5432/chatbot_db
# SQLite example (for development):
DATABASE_URL=sqlite:///./chatbot.db

# AI/LLM Configuration
OPENAI_API_KEY=your_openai_api_key_here
ANTHROPIC_API_KEY=your_anthropic_api_key_here
OPENAI_MODEL=gpt-4o-mini
OPENAI_EMBEDDING_MODEL=text-embedding-3-small
TEMPERATURE=0.7
MAX_TOKENS=2000

# Vector Database Configuration
# Option 1: Pinecone (Cloud)
PINECONE_API_KEY=your_pinecone_api_key_here
PINECONE_ENVIRONMENT=us-east-1-aws
PINECONE_INDEX_NAME=document-chatbot

# Option 2: ChromaDB (Local - No API key needed)
CHROMA_PERSIST_DIRECTORY=./chroma_db

# Option 3: Weaviate
WEAVIATE_URL=http://localhost:8080
WEAVIATE_API_KEY=your_weaviate_api_key_here

# File Storage Configuration
UPLOAD_DIRECTORY=./uploads
MAX_FILE_SIZE_MB=10
ALLOWED_EXTENSIONS=pdf,doc,docx,txt,md

# AWS S3 Configuration (Optional)
AWS_ACCESS_KEY_ID=your_aws_access_key_id
AWS_SECRET_ACCESS_KEY=your_aws_secret_access_key
AWS_S3_BUCKET_NAME=your_bucket_name
AWS_REGION=us-east-1

# Security Configuration
SECRET_KEY=change-this-secret-key-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Logging Configuration
LOG_LEVEL=INFO
SENTRY_DSN=your_sentry_dsn_here
```

