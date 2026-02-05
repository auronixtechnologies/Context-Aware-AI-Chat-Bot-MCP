"""
Gemini LLM Client Wrapper
"""
import google.generativeai as genai
from app.config import settings
import logging
from typing import Optional

logger = logging.getLogger(__name__)


class GeminiLLMClient:
    """Google Gemini LLM Client for AI-powered responses."""
    
    def __init__(self):
        """Initialize Gemini client with API key."""
        if not settings.gemini_api_key:
            logger.warning("GEMINI_API_KEY not set. LLM features will be limited.")
            self.client = None
            return
        
        try:
            genai.configure(api_key=settings.gemini_api_key)
            self.client = genai.GenerativeModel(settings.gemini_model)
            logger.info(f"Gemini client initialized with model: {settings.gemini_model}")
        except Exception as e:
            logger.error(f"Failed to initialize Gemini client: {str(e)}")
            self.client = None
    
    async def generate_response(
        self, 
        prompt: str,
        context: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 2048
    ) -> str:
        """
        Generate AI response using Gemini.
        
        Args:
            prompt: User prompt/query
            context: Additional context for the response
            temperature: Controls randomness (0.0 - 1.0)
            max_tokens: Maximum response length
            
        Returns:
            Generated response text
        """
        if not self.client:
            return "LLM service is not available. Please check the API key configuration."
        
        try:
            full_prompt = prompt
            if context:
                full_prompt = f"Context: {context}\n\nQuery: {prompt}"
            
            response = self.client.generate_content(
                full_prompt,
                generation_config=genai.types.GenerationConfig(
                    temperature=temperature,
                    max_output_tokens=max_tokens
                )
            )
            
            logger.info("Response generated successfully from Gemini")
            return response.text
            
        except Exception as e:
            logger.error(f"Error generating response: {str(e)}")
            return f"Error generating response: {str(e)}"
    
    async def analyze_academic_document(
        self,
        document_content: str,
        analysis_type: str = "summary"
    ) -> str:
        """
        Analyze academic documents.
        
        Args:
            document_content: Content of the document
            analysis_type: Type of analysis (summary, review, analysis, etc.)
            
        Returns:
            Analysis result
        """
        if not self.client:
            return "LLM service is not available."
        
        prompt = f"""
        Please perform a {analysis_type} analysis of the following academic document:
        
        {document_content[:3000]}  # First 3000 characters to avoid token limits
        
        Provide a clear, professional analysis suitable for academic use.
        """
        
        return await self.generate_response(prompt)
    
    async def answer_academic_query(
        self,
        query: str,
        subject: Optional[str] = None
    ) -> str:
        """
        Answer academic queries.
        
        Args:
            query: Academic question
            subject: Subject area (optional)
            
        Returns:
            Detailed answer
        """
        if not self.client:
            return "LLM service is not available."
        
        subject_context = f" in {subject}" if subject else ""
        prompt = f"Please provide a comprehensive answer to this academic question{subject_context}:\n\n{query}"
        
        return await self.generate_response(prompt, temperature=0.5)


# Initialize global LLM client
llm_client = GeminiLLMClient()
