from __future__ import annotations

import re
from typing import List, Tuple


class QueryValidator:
    """Validates queries for agricultural/climate data topics and flags suspicious content."""
    
    # Agricultural and climate-related keywords
    ALLOWED_TOPICS = {
        "crop", "crops", "production", "yield", "harvest", "agriculture", "farming",
        "rainfall", "rain", "precipitation", "weather", "climate", "temperature",
        "soil", "irrigation", "drought", "flood", "monsoon", "seasonal",
        "wheat", "rice", "maize", "corn", "sugarcane", "cotton", "pulses",
        "state", "district", "region", "area", "hectare", "tonnes", "kg",
        "trend", "comparison", "analysis", "data", "statistics", "chart", "graph"
    }
    
    # Suspicious patterns
    SUSPICIOUS_PATTERNS = [
        r"(?i)(password|login|admin|root|system|server|database|sql|injection)",
        r"(?i)(hack|exploit|vulnerability|backdoor|malware|virus)",
        r"(?i)(personal|private|confidential|secret|classified)",
        r"(?i)(delete|drop|truncate|alter|update|insert|create)",
        r"(?i)(script|javascript|html|php|python|code|exec|eval)",
        r"(?i)(file|directory|path|system|command|shell|bash|cmd)",
        r"(?i)(credit|card|bank|account|money|payment|financial)",
        r"(?i)(social|security|ssn|tax|id|identity|personal)",
    ]
    
    # Unauthorized topics
    UNAUTHORIZED_TOPICS = {
        "politics", "election", "vote", "government", "policy", "law", "legal",
        "medical", "health", "disease", "covid", "pandemic", "virus",
        "financial", "stock", "market", "investment", "trading", "banking",
        "personal", "private", "confidential", "classified", "secret"
    }
    
    def validate(self, query: str) -> Tuple[bool, str, List[str]]:
        """
        Validate a query for agricultural/climate topics and security.
        
        Returns:
            (is_valid, reason, suggestions)
        """
        query_lower = query.lower()
        words = set(re.findall(r'\b\w+\b', query_lower))
        
        # Check for suspicious patterns
        for pattern in self.SUSPICIOUS_PATTERNS:
            if re.search(pattern, query):
                return False, "Query contains suspicious content", []
        
        # Check for unauthorized topics
        unauthorized_found = words.intersection(self.UNAUTHORIZED_TOPICS)
        if unauthorized_found:
            return False, f"Query contains unauthorized topics: {', '.join(unauthorized_found)}", []
        
        # Check if query is related to agriculture/climate
        relevant_words = words.intersection(self.ALLOWED_TOPICS)
        if not relevant_words:
            suggestions = [
                "Try asking about crop production, rainfall, or agricultural trends",
                "Ask about specific crops like wheat, rice, or maize",
                "Compare data across states or districts",
                "Ask about seasonal patterns or yearly trends"
            ]
            return False, "Query not related to agricultural or climate data", suggestions
        
        # Check query length and complexity
        if len(query.strip()) < 5:
            return False, "Query too short. Please provide more details.", []
        
        if len(query) > 500:
            return False, "Query too long. Please keep it under 500 characters.", []
        
        return True, "Valid query", []
    
    def get_suggested_queries(self) -> List[str]:
        """Return example queries for users."""
        return [
            "What is the trend of wheat production in Maharashtra from 2019 to 2021?",
            "Compare rainfall patterns between different states",
            "Which crops have the highest yield in 2020?",
            "Show me rice production data for the last 3 years",
            "What is the correlation between rainfall and crop yield?",
            "Which districts have the highest agricultural output?",
            "Compare monsoon rainfall across different regions",
            "What are the top 5 states by crop production?"
        ]


def validate_query(query: str) -> Tuple[bool, str, List[str]]:
    """Convenience function to validate a query."""
    validator = QueryValidator()
    return validator.validate(query)
