# Setup Guide

Complete step-by-step setup instructions for Context-Aware MCP Academic Assistant.

## Prerequisites

- **Python**: 3.9 or higher
- **Node.js**: 16 or higher
- **npm**: 8 or higher
- **Git**
- **Gemini API Key**: Get from [Google AI Studio](https://makersuite.google.com/app/apikey)

## Backend Setup

### Step 1: Navigate to Backend Directory

```bash
cd backend
```

### Step 2: Create Virtual Environment

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### Step 4: Configure Environment

```bash
# Copy environment template
cp .env.example .env

# Edit .env file with your settings
# (Use your favorite text editor)
```

**Important: Add your Gemini API Key**
```
GEMINI_API_KEY=paste_your_actual_key_here
```

### Step 5: Initialize Database (Optional)

```bash
python -m seeds.seed_data
```

This creates sample data for testing.

### Step 6: Start Backend Server

```bash
python run.py
```

Expected output:
```
INFO:     Uvicorn running on http://127.0.0.1:8000
INFO:     Application startup complete
```

**Access points:**
- API: `http://localhost:8000/api/v1`
- Docs: `http://localhost:8000/api/docs`
- Health: `http://localhost:8000/api/v1/health`

## Frontend Setup

### Step 1: Navigate to Frontend Directory

```bash
cd ../frontend
```

### Step 2: Install Dependencies

```bash
npm install
```

### Step 3: Configure Environment

```bash
# Copy environment template
cp .env.example .env
```

**Verify environment variables:**
```
VITE_API_URL=http://localhost:8000/api/v1
VITE_APP_NAME=MCP Academic Assistant
VITE_APP_VERSION=1.0.0
```

### Step 4: Start Development Server

```bash
npm run dev
```

Expected output:
```
  VITE v5.0.0  ready in ...

  ➜  Local:   http://localhost:5173/
  ➜  press h to show help
```

### Step 5: Open in Browser

Navigate to: `http://localhost:5173`

## Verification Checklist

### Backend
- [ ] Server running on http://localhost:8000
- [ ] API documentation accessible at http://localhost:8000/api/docs
- [ ] Health check passes: `/api/v1/health`
- [ ] LLM configured: `/api/v1/health/llm` shows "available"

### Frontend
- [ ] Application loaded at http://localhost:5173
- [ ] Dashboard displays available agents
- [ ] Can navigate between pages (Dashboard, Chat, Queries)
- [ ] API connection working (no CORS errors)

### Integration
- [ ] Backend and Frontend communicate successfully
- [ ] Chat interface can fetch agents from backend
- [ ] Queries can be submitted and responses displayed

## Running E2E Tests

### 1. Seed Database with Test Data

```bash
cd backend
python -m seeds.seed_data
```

### 2. Test Backend Endpoints

```bash
# List agents
curl http://localhost:8000/api/v1/agents

# Create a query
curl -X POST http://localhost:8000/api/v1/queries/ \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": 1,
    "query_text": "What is machine learning?",
    "agent_type": "query_resolver"
  }'

# Check query history
curl http://localhost:8000/api/v1/queries/user/1
```

### 3. Test Frontend

- Navigate to Dashboard - should show agents
- Click "Use Agent" on any agent card
- Go to Chat page - select an agent and send a message
- Go to Queries page - see previous queries

## Troubleshooting

### Backend Issues

**Port 8000 already in use:**
```bash
# Windows - Find and kill process
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# macOS/Linux
lsof -i :8000
kill -9 <PID>
```

**GEMINI_API_KEY not set:**
- Verify `.env` file contains: `GEMINI_API_KEY=your_key`
- Restart backend server after updating .env
- Check at `/api/v1/health/llm`

**Database errors:**
- Delete `test.db` if using SQLite
- Ensure database directory has write permissions
- For PostgreSQL, verify connection string

**Permission denied (seeds):**
```bash
# Make seed script executable (Linux/macOS)
chmod +x seeds/seed_data.py
```

### Frontend Issues

**Port 5173 already in use:**
```bash
# Change port in vite.config.js or start with:
npm run dev -- --port 3000
```

**API connection errors (CORS):**
- Verify backend is running on http://localhost:8000
- Check VITE_API_URL in .env matches backend URL
- Ensure frontend URL is in backend CORS settings

**npm install fails:**
```bash
# Clear npm cache
npm cache clean --force

# Delete node_modules
rm -rf node_modules package-lock.json

# Reinstall
npm install
```

## Environment Variables Reference

### Backend `.env`

| Variable | Default | Description |
|----------|---------|-------------|
| BACKEND_HOST | localhost | Server host |
| BACKEND_PORT | 8000 | Server port |
| DEBUG | True | Debug mode |
| FRONTEND_URL | http://localhost:5173 | Frontend URL |
| GEMINI_API_KEY | | Google Gemini API key |
| SECRET_KEY | (auto) | JWT secret |
| DATABASE_URL | sqlite:///./test.db | Database connection |

### Frontend `.env`

| Variable | Default | Description |
|----------|---------|-------------|
| VITE_API_URL | http://localhost:8000/api/v1 | Backend API URL |
| VITE_APP_NAME | MCP Academic Assistant | App name |
| VITE_APP_VERSION | 1.0.0 | App version |

## Database Setup

### Using SQLite (Default)
No additional setup needed. Database file (`test.db`) created automatically.

### Using PostgreSQL

1. **Install PostgreSQL** and create database:
   ```bash
   createdb mcp_academic_db
   ```

2. **Update `.env`:**
   ```
   DATABASE_URL=postgresql://username:password@localhost:5432/mcp_academic_db
   ```

3. **Install psycopg2:**
   ```bash
   pip install psycopg2-binary
   ```

## Next Steps

1. ✅ Explore the API at http://localhost:8000/api/docs
2. ✅ Test chat functionality in the frontend
3. ✅ Review sample data in database
4. ✅ Customize agents in `/backend/app/agents/agents.py`
5. ✅ Build custom features

## Getting Help

- Check README.md for architecture overview
- Review API documentation at `/api/docs`
- Check logs in terminal for error messages
- Verify all prerequisites are installed

---

**Setup Complete!** You're ready to start using the MCP Academic Assistant. 🎉
