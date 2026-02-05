"""
Intelligent Query Orchestrator
Analyzes queries and routes them to the most appropriate agent
"""
import logging
from typing import Dict, Tuple, Optional, List
from .mcp_handler import AgentType

logger = logging.getLogger(__name__)


class QueryOrchestrator:
    """Intelligently routes queries to the best agent based on content analysis."""
    
    # Keywords and patterns for agent selection
    RESEARCH_KEYWORDS = {
        'research', 'paper', 'study', 'investigate', 'analysis', 'literature',
        'citations', 'references', 'methodology', 'findings', 'peer-review',
        'journal', 'publication', 'academic', 'thesis', 'dissertation',
        'source', 'evidence', 'hypothesis'
    }
    
    ADVISOR_KEYWORDS = {
        'advice', 'recommend', 'career', 'course', 'major', 'minor',
        'schedule', 'planning', 'guidance', 'help', 'choose', 'decision',
        'skill', 'develop', 'goal', 'path', 'future', 'roadmap'
    }
    
    RESOLVER_KEYWORDS = {
        'what', 'how', 'why', 'define', 'explain', 'define', 'meaning',
        'concept', 'theory', 'principle', 'difference', 'question',
        'understand', 'clarify', 'describe', 'tell', 'about'
    }
    
    DOCUMENT_KEYWORDS = {
        'document', 'file', 'pdf', 'text', 'article', 'paper', 'analyze',
        'summarize', 'summary', 'extract', 'read', 'review', 'content',
        'upload', 'check', 'examine', 'look at', 'scan'
    }
    
    ASSESSMENT_KEYWORDS = {
        'exam', 'test', 'quiz', 'study', 'prepare', 'practice', 'question',
        'assessment', 'evaluation', 'grade', 'pass', 'score', 'revision',
        'review', 'help me study', 'test preparation', 'exam prep'
    }
    
    def __init__(self):
        """Initialize the query orchestrator."""
        self.agent_weights = {}
    
    def determine_best_agent(
        self,
        query: str,
        has_file: bool = False,
        context: Optional[str] = None
    ) -> Tuple[str, float, Dict]:
        """
        Determine the best agent for a given query.
        
        Args:
            query: The user's query
            has_file: Whether a file is attached
            context: Additional context about the query
            
        Returns:
            Tuple of (agent_type, confidence, metadata)
        """
        # If a file is attached and it's document analysis context, use document analyzer
        if has_file:
            return AgentType.DOCUMENT_ANALYZER.value, 0.95, {
                "reason": "File attached - document analysis",
                "keywords_matched": ["document", "file"]
            }
        
        query_lower = query.lower()
        
        # Calculate scores for each agent
        scores = {
            AgentType.RESEARCH_ASSISTANT.value: self._score_for_keywords(
                query_lower, self.RESEARCH_KEYWORDS
            ),
            AgentType.ACADEMIC_ADVISOR.value: self._score_for_keywords(
                query_lower, self.ADVISOR_KEYWORDS
            ),
            AgentType.QUERY_RESOLVER.value: self._score_for_keywords(
                query_lower, self.RESOLVER_KEYWORDS
            ),
            AgentType.DOCUMENT_ANALYZER.value: self._score_for_keywords(
                query_lower, self.DOCUMENT_KEYWORDS
            ),
            AgentType.ASSESSMENT_HELPER.value: self._score_for_keywords(
                query_lower, self.ASSESSMENT_KEYWORDS
            ),
        }
        
        # Find the agent with the highest score
        best_agent = max(scores.items(), key=lambda x: x[1][0])
        agent_type = best_agent[0]
        confidence, matched_keywords = best_agent[1]
        
        # If no good match, default to Query Resolver
        if confidence < 0.1:
            agent_type = AgentType.QUERY_RESOLVER.value
            confidence = 0.5
            matched_keywords = ["default_routing"]
        
        # Add context-based confidence adjustment
        if context:
            confidence = min(confidence + 0.1, 1.0)
        
        return agent_type, confidence, {
            "scores": scores,
            "matched_keywords": matched_keywords,
            "query_length": len(query),
            "has_assistance_word": any(word in query_lower for word in ['help', 'assist', 'please'])
        }
    
    def _score_for_keywords(self, query: str, keywords: set) -> Tuple[float, List[str]]:
        """
        Score a query against a set of keywords.
        
        Args:
            query: The query to score
            keywords: Set of keywords to match against
            
        Returns:
            Tuple of (score, matched_keywords)
        """
        matched = []
        words = query.split()
        
        for word in words:
            # Remove punctuation and check for matches
            clean_word = word.lower().strip('.,!?;:')
            if clean_word in keywords:
                matched.append(clean_word)
        
        # Calculate score (0-1)
        if not matched:
            score = 0.0
        else:
            # Score is based on number of matches and query length
            score = min(len(matched) / (len(query.split()) / 5), 1.0)
        
        return score, matched
    
    def explain_routing(self, agent_type: str, metadata: Dict) -> str:
        """
        Explain why a query was routed to a specific agent.
        
        Args:
            agent_type: The selected agent type
            metadata: Routing metadata
            
        Returns:
            Human-readable explanation
        """
        agent_names = {
            AgentType.RESEARCH_ASSISTANT.value: "Research Assistant",
            AgentType.ACADEMIC_ADVISOR.value: "Academic Advisor",
            AgentType.QUERY_RESOLVER.value: "Query Resolver",
            AgentType.DOCUMENT_ANALYZER.value: "Document Analyzer",
            AgentType.ASSESSMENT_HELPER.value: "Assessment Helper",
        }
        
        agent_name = agent_names.get(agent_type, "Unknown Agent")
        matched = metadata.get("matched_keywords", [])
        
        if not matched:
            return f"Routed to {agent_name} for general academic assistance."
        
        keywords_str = ", ".join(matched[:3])
        if len(matched) > 3:
            keywords_str += f", and {len(matched) - 3} more"
        
        return f"Routed to {agent_name} based on keywords: {keywords_str}."
    
    def get_agent_suggestion_priority(self, query: str) -> List[Tuple[str, float]]:
        """
        Get a priority list of agents suitable for a query.
        
        Args:
            query: The user's query
            
        Returns:
            List of (agent_type, priority_score) tuples sorted by priority
        """
        query_lower = query.lower()
        
        scores = {
            AgentType.RESEARCH_ASSISTANT.value: self._score_for_keywords(
                query_lower, self.RESEARCH_KEYWORDS
            )[0],
            AgentType.ACADEMIC_ADVISOR.value: self._score_for_keywords(
                query_lower, self.ADVISOR_KEYWORDS
            )[0],
            AgentType.QUERY_RESOLVER.value: self._score_for_keywords(
                query_lower, self.RESOLVER_KEYWORDS
            )[0],
            AgentType.DOCUMENT_ANALYZER.value: self._score_for_keywords(
                query_lower, self.DOCUMENT_KEYWORDS
            )[0],
            AgentType.ASSESSMENT_HELPER.value: self._score_for_keywords(
                query_lower, self.ASSESSMENT_KEYWORDS
            )[0],
        }
        
        # Return sorted by score (highest first)
        return sorted(scores.items(), key=lambda x: x[1], reverse=True)


# Initialize global orchestrator
query_orchestrator = QueryOrchestrator()
