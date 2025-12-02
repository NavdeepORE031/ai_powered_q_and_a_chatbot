# PowerShell script to set up .env file from .env.example

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Environment Variables Setup" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check if .env.example exists
if (-not (Test-Path ".env.example")) {
    Write-Host "Error: .env.example file not found!" -ForegroundColor Red
    Write-Host "Please ensure you're in the backend directory." -ForegroundColor Yellow
    exit 1
}

# Check if .env already exists
if (Test-Path ".env") {
    Write-Host "Warning: .env file already exists!" -ForegroundColor Yellow
    $overwrite = Read-Host "Do you want to overwrite it? (y/N)"
    if ($overwrite -ne "y" -and $overwrite -ne "Y") {
        Write-Host "Setup cancelled." -ForegroundColor Yellow
        exit 0
    }
}

# Copy .env.example to .env
Copy-Item ".env.example" ".env" -Force

Write-Host "✓ Created .env file from .env.example" -ForegroundColor Green
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Cyan
Write-Host "1. Open .env file in your editor" -ForegroundColor White
Write-Host "2. Fill in your API keys and credentials" -ForegroundColor White
Write-Host "3. See ENV_SETUP_GUIDE.md for detailed instructions" -ForegroundColor White
Write-Host ""
Write-Host "Required credentials:" -ForegroundColor Yellow
Write-Host "  - OPENAI_API_KEY (get from: https://platform.openai.com/api-keys)" -ForegroundColor White
Write-Host "  - Vector database (Pinecone, ChromaDB, or Weaviate)" -ForegroundColor White
Write-Host "  - Database URL (PostgreSQL or SQLite)" -ForegroundColor White
Write-Host ""
Write-Host "For development, minimum required:" -ForegroundColor Cyan
Write-Host "  - OPENAI_API_KEY" -ForegroundColor White
Write-Host "  - CHROMA_PERSIST_DIRECTORY (local, no API key needed)" -ForegroundColor White
Write-Host "  - DATABASE_URL=sqlite:///./chatbot.db (local, no setup needed)" -ForegroundColor White
Write-Host ""

