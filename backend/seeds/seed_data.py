"""
Data Seeding Script for E2E Testing
Creates sample data for all models and agents
"""
from sqlalchemy.orm import Session
from app.utils.database import SessionLocal, init_db
from app.models.models import (
    User, Student, Faculty, Subject, Course,
    AcademicQuery, Document, Assessment, ConversationHistory
)
from datetime import datetime, timedelta
import uuid
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DataSeeder:
    """Seeder class for database initialization."""
    
    def __init__(self, db: Session):
        self.db = db
        self.created_count = 0
    
    def seed_all(self):
        """Run all seedings."""
        logger.info("Starting database seeding...")
        
        try:
            self.seed_users()
            self.seed_subjects()
            self.seed_courses()
            self.seed_queries()
            self.seed_documents()
            self.seed_assessments()
            self.seed_conversations()
            
            logger.info(f"✓ Database seeding complete! Created {self.created_count} records")
        except Exception as e:
            logger.error(f"✗ Error during seeding: {str(e)}")
            self.db.rollback()
            raise
    
    def seed_users(self):
        """Seed user data."""
        logger.info("Seeding users...")
        
        # Admin user
        admin = User(
            username="admin",
            email="admin@college.edu",
            full_name="Admin User",
            hashed_password="$2b$12$...",  # Password: admin123
            is_active=True,
            is_admin=True
        )
        self.db.add(admin)
        self.created_count += 1
        
        # Student users
        students_data = [
            ("student1", "john.doe@college.edu", "John Doe"),
            ("student2", "jane.smith@college.edu", "Jane Smith"),
            ("student3", "alex.johnson@college.edu", "Alex Johnson"),
            ("student4", "emily.williams@college.edu", "Emily Williams"),
            ("student5", "michael.brown@college.edu", "Michael Brown"),
        ]
        
        student_users = []
        for username, email, full_name in students_data:
            user = User(
                username=username,
                email=email,
                full_name=full_name,
                hashed_password="$2b$12$...",  # Password: student123
                is_active=True,
                is_admin=False
            )
            self.db.add(user)
            student_users.append(user)
            self.created_count += 1
        
        # Faculty users
        faculty_data = [
            ("faculty1", "dr.kumar@college.edu", "Dr. Rajesh Kumar"),
            ("faculty2", "prof.sharma@college.edu", "Prof. Neha Sharma"),
            ("faculty3", "dr.patel@college.edu", "Dr. Vikram Patel"),
        ]
        
        faculty_users = []
        for username, email, full_name in faculty_data:
            user = User(
                username=username,
                email=email,
                full_name=full_name,
                hashed_password="$2b$12$...",  # Password: faculty123
                is_active=True,
                is_admin=False
            )
            self.db.add(user)
            faculty_users.append(user)
            self.created_count += 1
        
        self.db.commit()
        
        # Link students
        for i, user in enumerate(student_users):
            student = Student(
                user_id=user.id,
                enrollment_number=f"ENR2024{1001+i}",
                department="Computer Science",
                semester=4,
                gpa=3.5 + (i * 0.1)
            )
            self.db.add(student)
            self.created_count += 1
        
        # Link faculty
        for i, user in enumerate(faculty_users):
            faculty = Faculty(
                user_id=user.id,
                employee_id=f"FAC2024{5001+i}",
                department="Computer Science",
                specialization=["Machine Learning", "Database Systems", "Web Development"][i]
            )
            self.db.add(faculty)
            self.created_count += 1
        
        self.db.commit()
        logger.info(f"  ✓ Seeded {len(student_users) + len(faculty_users) + 1} users")
    
    def seed_subjects(self):
        """Seed subject data."""
        logger.info("Seeding subjects...")
        
        subjects_data = [
            ("CS101", "Data Structures", "Learn fundamental data structures and algorithms", 4),
            ("CS202", "Database Management Systems", "Advanced database concepts and SQL", 4),
            ("CS303", "Machine Learning Basics", "Introduction to ML algorithms and applications", 3),
            ("CS404", "Web Development", "Full-stack web development with modern frameworks", 4),
            ("CS505", "Cloud Computing", "Cloud infrastructure and services", 3),
            ("CS606", "Artificial Intelligence", "AI fundamentals and applications", 4),
        ]
        
        for code, name, description, credits in subjects_data:
            subject = Subject(
                code=code,
                name=name,
                description=description,
                credits=credits
            )
            self.db.add(subject)
            self.created_count += 1
        
        self.db.commit()
        logger.info(f"  ✓ Seeded {len(subjects_data)} subjects")
    
    def seed_courses(self):
        """Seed course offerings."""
        logger.info("Seeding courses...")
        
        subjects = self.db.query(Subject).all()
        faculty_users = self.db.query(User).filter(User.username.startswith("faculty")).all()
        
        for i, subject in enumerate(subjects):
            faculty = faculty_users[i % len(faculty_users)]
            faculty_record = self.db.query(Faculty).filter(Faculty.user_id == faculty.id).first()
            
            course = Course(
                subject_id=subject.id,
                faculty_id=faculty_record.id,
                semester=4,
                year=2024
            )
            self.db.add(course)
            self.created_count += 1
        
        self.db.commit()
        logger.info(f"  ✓ Seeded {len(subjects)} courses")
    
    def seed_queries(self):
        """Seed academic queries."""
        logger.info("Seeding academic queries...")
        
        query_samples = [
            ("What is the difference between arrays and linked lists?", "research_assistant"),
            ("How do machine learning algorithms improve over time?", "query_resolver"),
            ("Can you explain normalization in databases?", "document_analyzer"),
            ("What are the best practices for API design?", "research_assistant"),
            ("How do microservices architecture improve scalability?", "academic_advisor"),
            ("What is the difference between supervised and unsupervised learning?", "query_resolver"),
        ]
        
        users = self.db.query(User).filter(User.username.startswith("student")).all()
        
        for i, (query_text, agent_type) in enumerate(query_samples):
            user = users[i % len(users)]
            query = AcademicQuery(
                user_id=user.id,
                query_text=query_text,
                agent_type=agent_type,
                response_text=f"Generated response for: {query_text}",
                context="Academic context",
                rating=5 - (i % 3)  # Ratings between 3-5
            )
            self.db.add(query)
            self.created_count += 1
        
        self.db.commit()
        logger.info(f"  ✓ Seeded {len(query_samples)} queries")
    
    def seed_documents(self):
        """Seed document records."""
        logger.info("Seeding documents...")
        
        document_samples = [
            ("ResearchPaper_ML.pdf", "pdf", 2500000),
            ("DatabaseNormalization.docx", "docx", 1200000),
            ("WebDevelopmentGuide.md", "md", 450000),
            ("APIDesignBestPractices.txt", "txt", 150000),
            ("CloudComputingTutorial.pdf", "pdf", 3800000),
        ]
        
        users = self.db.query(User).filter(User.username.startswith("student")).all()
        
        for i, (filename, doc_type, file_size) in enumerate(document_samples):
            user = users[i % len(users)]
            document = Document(
                uploaded_by_id=user.id,
                filename=filename,
                file_path=f"/uploads/{user.id}/{filename}",
                document_type=doc_type,
                file_size=file_size,
                content_summary=f"Summary of {filename}"
            )
            self.db.add(document)
            self.created_count += 1
        
        self.db.commit()
        logger.info(f"  ✓ Seeded {len(document_samples)} documents")
    
    def seed_assessments(self):
        """Seed assessment records."""
        logger.info("Seeding assessments...")
        
        assessment_types = ["assignment", "quiz", "midterm", "final"]
        students = self.db.query(Student).all()
        subjects = self.db.query(Subject).all()
        
        assessment_count = 0
        for student in students:
            for subject in subjects[:3]:  # Each student has 3 subjects
                for assessment_type in assessment_types:
                    score = 75 + (hash(f"{student.id}{subject.id}{assessment_type}") % 25)
                    assessment = Assessment(
                        student_id=student.id,
                        subject_id=subject.id,
                        assessment_type=assessment_type,
                        score=score,
                        total_marks=100,
                        feedback=f"Good performance in {assessment_type}"
                    )
                    self.db.add(assessment)
                    assessment_count += 1
                    self.created_count += 1
        
        self.db.commit()
        logger.info(f"  ✓ Seeded {assessment_count} assessments")
    
    def seed_conversations(self):
        """Seed conversation history."""
        logger.info("Seeding conversation history...")
        
        users = self.db.query(User).filter(User.username.startswith("student")).all()
        
        conversation_count = 0
        for user in users:
            session_id = str(uuid.uuid4())
            
            messages = [
                ("user", "How do I approach learning Machine Learning?"),
                ("assistant", "Start with fundamentals of statistics and linear algebra..."),
                ("user", "Can you recommend some resources?"),
                ("assistant", "I recommend [list of resources]..."),
                ("user", "Thank you for the guidance!"),
                ("assistant", "You're welcome! Feel free to ask more questions."),
            ]
            
            for i, (msg_type, content) in enumerate(messages):
                message = ConversationHistory(
                    user_id=user.id,
                    session_id=session_id,
                    message_type=msg_type,
                    message_content=content,
                    created_at=datetime.utcnow() + timedelta(minutes=i)
                )
                self.db.add(message)
                conversation_count += 1
                self.created_count += 1
        
        self.db.commit()
        logger.info(f"  ✓ Seeded {conversation_count} conversation messages")


def seed_database():
    """Main seeding function."""
    # Initialize database tables
    init_db()
    
    # Create session and seed
    db = SessionLocal()
    try:
        seeder = DataSeeder(db)
        seeder.seed_all()
        print("\n✅ Database seeding completed successfully!")
        
    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
