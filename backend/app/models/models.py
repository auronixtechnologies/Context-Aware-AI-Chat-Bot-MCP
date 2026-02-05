"""
Database Models using SQLAlchemy ORM
"""
from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, ForeignKey, Table, Float
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.utils.database import Base
from datetime import datetime


association_table_student_subjects = Table(
    'student_subjects',
    Base.metadata,
    Column('student_id', Integer, ForeignKey('students.id')),
    Column('subject_id', Integer, ForeignKey('subjects.id'))
)


class User(Base):
    """User model for authentication."""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    email = Column(String(100), unique=True, index=True, nullable=False)
    full_name = Column(String(100), nullable=False)
    hashed_password = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True)
    is_admin = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    student = relationship("Student", back_populates="user", uselist=False)
    faculty = relationship("Faculty", back_populates="user", uselist=False)
    queries = relationship("AcademicQuery", back_populates="user")
    documents = relationship("Document", back_populates="uploaded_by")


class Student(Base):
    """Student model."""
    __tablename__ = "students"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey('users.id'), unique=True, nullable=False)
    enrollment_number = Column(String(50), unique=True, nullable=False)
    department = Column(String(100), nullable=False)
    semester = Column(Integer, nullable=False)
    gpa = Column(Float, default=0.0)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="student")
    subjects = relationship("Subject", secondary=association_table_student_subjects, back_populates="students")
    assessments = relationship("Assessment", back_populates="student")


class Faculty(Base):
    """Faculty/Instructor model."""
    __tablename__ = "faculty"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey('users.id'), unique=True, nullable=False)
    employee_id = Column(String(50), unique=True, nullable=False)
    department = Column(String(100), nullable=False)
    specialization = Column(String(200))
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="faculty")
    courses = relationship("Course", back_populates="instructor")


class Subject(Base):
    """Subject/Course model."""
    __tablename__ = "subjects"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), nullable=False)
    code = Column(String(50), unique=True, nullable=False)
    description = Column(Text)
    credits = Column(Integer, default=3)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    students = relationship("Student", secondary=association_table_student_subjects, back_populates="subjects")
    courses = relationship("Course", back_populates="subject")


class Course(Base):
    """Course offering model."""
    __tablename__ = "courses"
    
    id = Column(Integer, primary_key=True, index=True)
    subject_id = Column(Integer, ForeignKey('subjects.id'), nullable=False)
    faculty_id = Column(Integer, ForeignKey('faculty.id'), nullable=False)
    semester = Column(Integer, nullable=False)
    year = Column(Integer, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    subject = relationship("Subject", back_populates="courses")
    instructor = relationship("Faculty", back_populates="courses")


class AcademicQuery(Base):
    """Store academic queries and responses."""
    __tablename__ = "academic_queries"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    query_text = Column(Text, nullable=False)
    agent_type = Column(String(50), nullable=False)  # research_assistant, etc.
    response_text = Column(Text)
    context = Column(Text)
    rating = Column(Integer)  # 1-5 star rating
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="queries")


class Document(Base):
    """Store uploaded documents."""
    __tablename__ = "documents"
    
    id = Column(Integer, primary_key=True, index=True)
    uploaded_by_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    filename = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    document_type = Column(String(50))  # pdf, docx, txt, md
    file_size = Column(Integer)  # in bytes
    content_summary = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    uploaded_by = relationship("User", back_populates="documents")


class Assessment(Base):
    """Student assessment/grades model."""
    __tablename__ = "assessments"
    
    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey('students.id'), nullable=False)
    subject_id = Column(Integer, ForeignKey('subjects.id'), nullable=False)
    assessment_type = Column(String(50))  # assignment, midterm, final, etc.
    score = Column(Float, nullable=False)
    total_marks = Column(Float, default=100)
    feedback = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    student = relationship("Student", back_populates="assessments")


class ConversationHistory(Base):
    """Store conversation history for context."""
    __tablename__ = "conversation_history"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    session_id = Column(String(100), nullable=False)
    message_type = Column(String(20))  # user or assistant
    message_content = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
