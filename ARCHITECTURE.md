# Architecture Documentation

Comprehensive architecture overview of the Context-Aware MCP Academic Assistant.

## System Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                      Frontend (React + Vite)                    │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────────┐  │
│  │  Dashboard   │  │  Chat UI     │  │  Query History       │  │
│  └──────────────┘  └──────────────┘  └──────────────────────┘  │
│             │              │                     │               │
│             └──────────────┼─────────────────────┘               │
│                            ▼                                      │
│                    API Service Layer (Axios)                     │
└────────────────────────────────┬─────────────────────────────────┘
                                 │ HTTP/REST
                                 ▼
┌─────────────────────────────────────────────────────────────────┐
│                Backend (FastAPI + Uvicorn)                      │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │              API Routes (FastAPI)                        │   │
│  │  ┌──────────┐ ┌──────────┐ ┌───────┐ ┌──────────────┐   │   │
│  │  │ Health   │ │ Agents   │ │Query  │ │Conversation│   │   │
│  │  └──────────┘ └──────────┘ └───────┘ └──────────────┘   │   │
│  └──────────────────────────────────────────────────────────┘   │
│                            ▼                                      │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │         Service Layer (Business Logic)                   │   │
│  │  ┌────────────────────────────────────────────────────┐  │   │
│  │  │ AcademicQueryService │ MCPAgentService            │  │   │
│  │  │ ConversationService │ DocumentService            │  │   │
│  │  └────────────────────────────────────────────────────┘  │   │
│  └──────────────────────────────────────────────────────────┘   │
│                            ▼                                      │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │              Utilities & External Services              │   │
│  │  ┌─────────────┐ ┌──────────────┐ ┌────────────────┐    │   │
│  │  │ LLM Client  │ │ MCP Handler  │ │ Database Util  │    │   │
│  │  │ (Gemini)    │ │ (5 Agents)   │ │ (SQLAlchemy)   │    │   │
│  │  └─────────────┘ └──────────────┘ └────────────────┘    │   │
│  └──────────────────────────────────────────────────────────┘   │
│                            ▼                                      │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │                   Database Layer                         │   │
│  │  SQLAlchemy ORM - PostgreSQL/SQLite                      │   │
│  │  ┌────────┐ ┌─────────┐ ┌──────────┐ ┌──────────────┐  │   │
│  │  │ Users  │ │Students │ │ Subjects │ │  Queries     │  │   │
│  │  │Faculty │ │Courses  │ │Documents │ │Conversations │  │   │
│  │  └────────┘ └─────────┘ └──────────┘ └──────────────┘  │   │
│  └──────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
                            │
                    ▼ (External APIs)
        ┌─────────────────────────────────┐
        │   Google Gemini LLM             │
        │   Generative AI API             │
        └─────────────────────────────────┘
```

## Component Architecture

### Frontend Architecture

#### Pages/Components
1. **Dashboard**
   - System status
   - Available agents listing
   - Agent capabilities preview

2. **Chat Interface**
   - Real-time messaging
   - Agent selection
   - Conversation history
   - Message persistence

3. **Query History**
   - Previous queries display
   - Rating system (1-5 stars)
   - Filter by agent type
   - Pagination

#### Services
- **API Service**: Axios-based HTTP client with interceptors
- **Authentication**: Token management (ready for implementation)
- **Error Handling**: Global error interceptors

### Backend Architecture

#### Layers

**1. Route Layer** (`/app/routes/`)
- `health.py`: System health endpoints
- `queries.py`: Query creation and retrieval
- `agents.py`: Agent management and task execution
- `conversation.py`: Chat history management

**2. Service Layer** (`/app/services/`)
- `query_service.py`: Query processing logic
  - Create queries with LLM response
  - Track query history
  - Rating functionality

- **MCPAgentService**: Multi-agent orchestration
  - Agent selection and execution
  - Task processing

- **ConversationService**: Chat management
  - Session creation
  - Message persistence
  - History retrieval

**3. Agent Layer** (`/app/agents/`)

```
MCP Agents
├── ResearchAssistantAgent
│   └── Literature review, paper analysis
├── AcademicAdvisorAgent
│   └── Course recommendation, academic planning
├── QueryResolverAgent
│   └── Question answering, explanation
├── DocumentAnalyzerAgent
│   └── Summarization, keyword extraction
└── AssessmentHelperAgent
    └── Study guides, practice questions
```

**4. Utility Layer** (`/app/utils/`)

- **LLM Client** (`llm_client.py`)
  - Gemini API integration
  - Response generation
  - Document analysis
  - Query answering

- **MCP Handler** (`mcp_handler.py`)
  - Multi-agent context protocol
  - Agent registry
  - Task routing
  - Prompt construction

- **Database** (`database.py`)
  - SQLAlchemy session management
  - Connection pooling
  - Transaction handling

**5. Model Layer** (`/app/models/`)

- **ORM Models** (`models.py`)
  - User, Student, Faculty
  - Subject, Course
  - AcademicQuery, Document
  - Assessment, ConversationHistory

- **Schemas** (`schemas.py`)
  - Pydantic validation models
  - Request/Response DTOs
  - Type safety

**6. Configuration** (`/app/config/`)

- `settings.py`: Environment-based configuration
- `mcp_servers.json`: Agent and service configuration

## Data Flow Diagrams

### 1. Query Processing Flow

```
User Input
    ↓
Frontend Validation
    ↓
API Request (POST /queries)
    ↓
Route Handler (queries.py)
    ↓
Service Layer (AcademicQueryService)
    ├─ Select Agent
    ├─ Select LLM Model
    └─ Generate Prompt
    ↓
LLM Client (Gemini)
    ├─ API Call
    └─ Generate Response
    ↓
Store in Database
    ├─ Save Query
    ├─ Save Response
    └─ Store Metadata
    ↓
Response to Frontend
    ↓
Display in UI
    ↓
User Rating (Optional)
```

### 2. Agent Selection Flow

```
User Task Request
    ↓
MCPAgentService.execute_agent_task()
    ↓
MCPHandler.get_agent(agent_type)
    ↓
Agent Registry Lookup
    ├─ ResearchAssistantAgent
    ├─ AcademicAdvisorAgent
    ├─ QueryResolverAgent
    ├─ DocumentAnalyzerAgent
    └─ AssessmentHelperAgent
    ↓
Agent.process(task, context)
    ├─ Construct Prompt
    ├─ Call Gemini LLM
    └─ Parse Response
    ↓
Return to Service Layer
    ↓
Save to Database
    ↓
Return to Client
```

### 3. Conversation Flow

```
Chat Initialization
    ↓
Create Session (conversationAPI.createSession)
    ↓
Session Created (UUID)
    ↓
User Message
    ├─ Save to History
    └─ Send to Agent
    ↓
Agent Processing
    ├─ Get Context
    ├─ Call LLM
    └─ Generate Response
    ↓
Assistant Message
    ├─ Save to History
    └─ Send to Frontend
    ↓
Display in Chat UI
    ↓
Next User Message (Loop)
```

## Database Schema

### ER Diagram

```
User (1) ──┬─→ (1) Student
           ├─→ (1) Faculty
           ├─→ (∞) AcademicQuery
           ├─→ (∞) Document
           └─→ (∞) ConversationHistory

Student (∞) ──→ (∞) Subject (many-to-many)

Student (1) ──→ (∞) Assessment

Faculty (1) ──→ (∞) Course

Subject (1) ──→ (∞) Course

Course (∞) ──→ (1) Faculty
```

### Key Tables

| Table | Purpose | Key Fields |
|-------|---------|-----------|
| users | Authentication | id, username, email, is_admin |
| students | Student tracking | id, user_id, enrollment_number, gpa |
| faculty | Instructor info | id, user_id, employee_id, specialization |
| subjects | Course curriculum | id, code, name, credits |
| courses | Course offerings | id, subject_id, faculty_id, semester |
| academic_queries | Query history | id, user_id, query_text, agent_type, rating |
| documents | File tracking | id, uploaded_by_id, filename, file_path |
| assessments | Grades | id, student_id, subject_id, score |
| conversation_history | Chat logs | id, user_id, session_id, message_type |

## API Design

### RESTful Principles

- **Resource-oriented**: Each endpoint represents a resource
- **HTTP Methods**: GET (read), POST (create), PUT (update), DELETE (remove)
- **Status Codes**: Proper HTTP status codes used
- **Versioning**: `/api/v1/` prefix for version management

### Request/Response Pattern

```
Request:
{
  "agent_type": "query_resolver",
  "task": "Explain machine learning",
  "context": "For a beginner"
}

Response:
{
  "success": true,
  "agent_type": "query_resolver",
  "agent_name": "Query Resolver",
  "result": "Machine learning is...",
  "created_at": "2024-01-31T10:00:00"
}
```

## Error Handling

### Error Response Format

```
{
  "error": "Query not found",
  "detail": "Query with ID 999 does not exist",
  "status_code": 404
}
```

### Error Codes

- 400: Bad Request
- 401: Unauthorized
- 404: Not Found
- 500: Internal Server Error

## Security Considerations

1. **CORS**: Configured for frontend URLs only
2. **JWT**: Ready for authentication implementation
3. **Environment Variables**: Sensitive data in .env
4. **Input Validation**: Pydantic schemas
5. **HTTPS**: Recommended for production

## Performance Optimization

1. **Database**
   - Connection pooling
   - Indexed queries
   - Eager loading where appropriate

2. **API**
   - Response caching (Redis ready)
   - Pagination for large datasets
   - Async/await for I/O operations

3. **Frontend**
   - Component-level caching
   - Route code-splitting
   - Image optimization

## Scalability Architecture

### Horizontal Scaling

```
Load Balancer
├─ Backend Instance 1
├─ Backend Instance 2
└─ Backend Instance N

Shared Resources:
├─ PostgreSQL Database
├─ Redis Cache
└─ File Storage (S3)
```

### Caching Strategy

1. **Query Results**: Cache LLM responses (Redis)
2. **Agent Info**: Cache agent capabilities
3. **User Sessions**: In-memory or Redis

## Deployment Architecture

### Development
- SQLite database
- Single server
- Hot reload enabled

### Production
- PostgreSQL database
- Multiple backend instances
- CDN for frontend
- SSL/TLS enabled
- Environment-specific configuration

## Extension Points

### Adding New Agents

1. Create agent class in `/app/agents/agents.py`
2. Implement `get_capabilities()` and `process()` methods
3. Register in AGENTS_REGISTRY
4. Add routes if needed

### Adding New Features

1. **Database**: Add models in `/app/models/models.py`
2. **API**: Add routes in `/app/routes/`
3. **Service**: Add business logic in `/app/services/`
4. **Frontend**: Add pages in `/frontend/src/pages/`

## Technology Justification

| Component | Technology | Reason |
|-----------|-----------|--------|
| Backend | FastAPI | High performance, async, auto-docs |
| Frontend | React | Component reusability, large ecosystem |
| ORM | SQLAlchemy | Flexible, supports multiple databases |
| LLM | Gemini | Advanced, free tier available |
| Styling | Tailwind | Utility-first, responsive |
| Build | Vite | Fast, modern, ES modules |

---

**Last Updated**: January 2024  
**Version**: 1.0.0
