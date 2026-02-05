"""
Pydantic Schemas for API request/response validation
"""
from pydantic import BaseModel, EmailStr, Field
from datetime import datetime
from typing import Optional, List


class UserBase(BaseModel):
    """Base user schema."""
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    full_name: str = Field(..., max_length=100)


class UserCreate(UserBase):
    """User creation schema."""
    password: str = Field(..., min_length=8)


class UserResponse(UserBase):
    """User response schema."""
    id: int
    is_active: bool
    is_admin: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


class StudentBase(BaseModel):
    """Base student schema."""
    enrollment_number: str
    department: str
    semester: int


class StudentCreate(StudentBase):
    """Student creation schema."""
    user_id: int


class StudentResponse(StudentBase):
    """Student response schema."""
    id: int
    user_id: int
    gpa: float
    created_at: datetime
    
    class Config:
        from_attributes = True


class SubjectBase(BaseModel):
    """Base subject schema."""
    name: str
    code: str
    description: Optional[str] = None
    credits: int = 3


class SubjectResponse(SubjectBase):
    """Subject response schema."""
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True


class AcademicQueryBase(BaseModel):
    """Base query schema."""
    query_text: str = Field(..., min_length=5)
    agent_type: str
    context: Optional[str] = None


class AcademicQueryCreate(AcademicQueryBase):
    """Query creation schema."""
    user_id: int


class AcademicQueryResponse(AcademicQueryBase):
    """Query response schema."""
    id: int
    user_id: int
    response_text: Optional[str] = None
    rating: Optional[int] = None
    created_at: datetime
    
    class Config:
        from_attributes = True


class DocumentBase(BaseModel):
    """Base document schema."""
    filename: str
    document_type: str


class DocumentCreate(DocumentBase):
    """Document creation schema."""
    file_size: int


class DocumentResponse(DocumentBase):
    """Document response schema."""
    id: int
    uploaded_by_id: int
    file_path: str
    content_summary: Optional[str] = None
    created_at: datetime
    
    class Config:
        from_attributes = True


class AssessmentBase(BaseModel):
    """Base assessment schema."""
    assessment_type: str
    score: float
    total_marks: float = 100
    feedback: Optional[str] = None


class AssessmentCreate(AssessmentBase):
    """Assessment creation schema."""
    student_id: int
    subject_id: int


class AssessmentResponse(AssessmentBase):
    """Assessment response schema."""
    id: int
    student_id: int
    subject_id: int
    created_at: datetime
    
    class Config:
        from_attributes = True


class ConversationMessageBase(BaseModel):
    """Base conversation message schema."""
    message_type: str  # user or assistant
    message_content: str


class ConversationHistoryResponse(BaseModel):
    """Conversation history response schema."""
    id: int
    user_id: int
    session_id: str
    message_type: str
    message_content: str
    created_at: datetime
    
    class Config:
        from_attributes = True


class MCPAgentTaskRequest(BaseModel):
    """MCP agent task request schema."""
    agent_type: str = Field(..., description="Type of agent (research_assistant, academic_advisor, etc.)")
    task: str = Field(..., min_length=5, description="Task description")
    context: Optional[str] = None
    parameters: Optional[dict] = None


class MCPAgentTaskResponse(BaseModel):
    """MCP agent task response schema."""
    success: bool
    agent_type: str
    agent_name: str
    task: str
    result: Optional[str] = None
    error: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
