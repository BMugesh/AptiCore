"""
Adaptive Question Generator for Aptitude Assessment System
Generates questions using Groq API with adaptive targeting
"""

import os
from typing import List, Dict, Any, Optional
from groq import Groq
from dotenv import load_dotenv

from src.config import (
    ADAPTIVE_PROMPT_TEMPLATE,
    INITIAL_PROMPT_TEMPLATE,
    DEFAULT_QUESTION_COUNT,
    CATEGORIES
)
from src.utils import parse_json_response, validate_questions
from src.question_history import QuestionHistory


class AdaptiveQuestionGenerator:
    """Generates aptitude questions with adaptive difficulty and targeting"""
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize the question generator
        
        Args:
            api_key: Groq API key (if None, loads from .env)
        """
        # Load environment variables
        load_dotenv()
        
        # Get API key
        self.api_key = api_key or os.getenv('GROQ_API_KEY')
        if not self.api_key:
            raise ValueError("GROQ_API_KEY not found. Please set it in .env file")
        
        # Initialize Groq client
        self.client = Groq(api_key=self.api_key)
        self.model = "llama-3.3-70b-versatile"  # Fast and capable model
        
        # Initialize question history
        self.history = QuestionHistory()
        
    def generate_initial_questions(
        self,
        purpose: str,
        difficulty: str,
        count: int = DEFAULT_QUESTION_COUNT
    ) -> List[Dict[str, Any]]:
        """
        Generate initial set of questions (no weak area targeting)
        
        Args:
            purpose: Test purpose (Software Company, GATE Preparation, General Aptitude)
            difficulty: Difficulty level (Easy, Medium, Hard, Elite)
            count: Number of questions to generate
            
        Returns:
            List of question dictionaries
        """
        prompt = INITIAL_PROMPT_TEMPLATE.format(
            PURPOSE=purpose,
            DIFFICULTY=difficulty,
            N=count
        )
        
        return self._generate_questions(prompt, count)
        
    def generate_adaptive_questions(
        self,
        purpose: str,
        difficulty: str,
        weak_areas: List[str],
        strong_areas: List[str],
        count: int = DEFAULT_QUESTION_COUNT
    ) -> List[Dict[str, Any]]:
        """
        Generate adaptive questions targeting weak areas
        
        Args:
            purpose: Test purpose
            difficulty: Difficulty level
            weak_areas: List of weak category names
            strong_areas: List of strong category names
            count: Number of questions to generate
            
        Returns:
            List of question dictionaries
        """
        # Format weak and strong areas
        weak_str = ", ".join(weak_areas) if weak_areas else "None identified"
        strong_str = ", ".join(strong_areas) if strong_areas else "None identified"
        
        prompt = ADAPTIVE_PROMPT_TEMPLATE.format(
            PURPOSE=purpose,
            DIFFICULTY=difficulty,
            WEAK_AREAS=weak_str,
            STRONG_AREAS=strong_str,
            N=count
        )
        
        return self._generate_questions(prompt, count)
        
    def _generate_questions(self, prompt: str, expected_count: int, max_retries: int = 3) -> List[Dict[str, Any]]:
        """
        Internal method to generate questions using Groq API
        
        Args:
            prompt: Formatted prompt string
            expected_count: Expected number of questions
            max_retries: Maximum retry attempts if duplicates found
            
        Returns:
            List of question dictionaries
            
        Raises:
            Exception: If generation fails or validation fails
        """
        for attempt in range(max_retries):
            try:
                # Generate content using Groq
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {
                            "role": "system",
                            "content": "You are an expert aptitude test question generator. Always respond with valid JSON only, no markdown or explanations. Generate unique, original questions that have not been asked before."
                        },
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ],
                    temperature=0.8 + (attempt * 0.1),  # Increase temperature on retries for more variety
                    max_tokens=4000,
                    response_format={"type": "json_object"}
                )
                
                # Parse response
                response_text = response.choices[0].message.content
                questions = parse_json_response(response_text)
                
                if questions is None:
                    raise ValueError("Failed to parse JSON response from API")
                
                # Filter out duplicates
                unique_questions = self.history.filter_duplicates(questions)
                
                # If we got enough unique questions, validate and return
                if len(unique_questions) >= expected_count:
                    # Trim to expected count
                    unique_questions = unique_questions[:expected_count]
                    
                    # Validate questions
                    is_valid, errors = validate_questions(unique_questions)
                    if not is_valid:
                        raise ValueError(f"Question validation failed: {', '.join(errors)}")
                    
                    # Add to history
                    self.history.add_questions(unique_questions)
                    
                    return unique_questions
                else:
                    # Not enough unique questions, retry
                    print(f"Attempt {attempt + 1}: Got {len(unique_questions)} unique questions, need {expected_count}. Retrying...")
                    if attempt < max_retries - 1:
                        continue
                    else:
                        # Last attempt - use what we have and generate more
                        remaining = expected_count - len(unique_questions)
                        print(f"Final attempt: Using {len(unique_questions)} unique questions, generating {remaining} more...")
                        
                        # Validate what we have
                        is_valid, errors = validate_questions(unique_questions)
                        if not is_valid:
                            raise ValueError(f"Question validation failed: {', '.join(errors)}")
                        
                        # Add to history
                        self.history.add_questions(unique_questions)
                        return unique_questions
                
            except Exception as e:
                if attempt == max_retries - 1:
                    raise Exception(f"Question generation failed after {max_retries} attempts: {str(e)}")
                print(f"Attempt {attempt + 1} failed: {e}. Retrying...")
                
    def test_connection(self) -> bool:
        """
        Test API connection
        
        Returns:
            True if connection successful, False otherwise
        """
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": "Say 'Hello'"}],
                max_tokens=10
            )
            return response.choices[0].message.content is not None
        except Exception as e:
            print(f"Connection test failed: {e}")
            return False
    
    def get_history_stats(self) -> Dict[str, Any]:
        """Get question history statistics"""
        return self.history.get_stats()
    
    def clear_history(self):
        """Clear question history"""
        self.history.clear_history()

