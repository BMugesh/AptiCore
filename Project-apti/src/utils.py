"""
Utility functions for the Adaptive Aptitude Assessment System
"""

import json
import re
from typing import List, Dict, Any, Optional


def parse_json_response(response_text: str) -> Optional[List[Dict[str, Any]]]:
    """
    Parse JSON response from LLM, handling markdown code blocks and other formatting
    
    Args:
        response_text: Raw response text from LLM
        
    Returns:
        Parsed JSON as list of dictionaries, or None if parsing fails
    """
    try:
        # Remove markdown code blocks if present
        cleaned_text = response_text.strip()
        
        # Remove ```json and ``` markers
        if cleaned_text.startswith("```"):
            # Find the first newline after ```
            first_newline = cleaned_text.find('\n')
            if first_newline != -1:
                cleaned_text = cleaned_text[first_newline + 1:]
            
            # Remove trailing ```
            if cleaned_text.endswith("```"):
                cleaned_text = cleaned_text[:-3]
        
        cleaned_text = cleaned_text.strip()
        
        # Parse JSON
        parsed_data = json.loads(cleaned_text)
        
        # Handle different response formats
        if isinstance(parsed_data, list):
            # Direct list of questions
            questions = parsed_data
        elif isinstance(parsed_data, dict):
            # JSON object wrapper - try common keys
            if "questions" in parsed_data:
                questions = parsed_data["questions"]
            elif "data" in parsed_data:
                questions = parsed_data["data"]
            elif "items" in parsed_data:
                questions = parsed_data["items"]
            else:
                # If dict has question-like structure, wrap it in a list
                if "question" in parsed_data and "options" in parsed_data:
                    questions = [parsed_data]
                else:
                    print(f"Unexpected JSON structure: {list(parsed_data.keys())}")
                    return None
        else:
            print(f"Unexpected JSON type: {type(parsed_data)}")
            return None
        
        # Validate structure
        if not isinstance(questions, list):
            return None
            
        return questions
        
    except json.JSONDecodeError as e:
        print(f"JSON parsing error: {e}")
        print(f"Response text: {response_text[:500]}")  # Print first 500 chars for debugging
        return None
    except Exception as e:
        print(f"Unexpected error parsing response: {e}")
        print(f"Response text: {response_text[:500]}")
        return None


def validate_question(question: Dict[str, Any]) -> tuple[bool, str]:
    """
    Validate that a question has all required fields and correct structure
    
    Args:
        question: Question dictionary to validate
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    required_fields = ["question", "options", "answer", "category"]
    
    # Check all required fields exist
    if not all(field in question for field in required_fields):
        missing = [f for f in required_fields if f not in question]
        return False, f"Missing fields: {missing}"
    
    # Validate question is non-empty string
    if not isinstance(question["question"], str) or not question["question"].strip():
        return False, "Question text is empty or invalid"
    
    # Validate options is a list of 4 strings
    if not isinstance(question["options"], list):
        return False, "Options must be a list"
    
    if len(question["options"]) != 4:
        return False, f"Must have exactly 4 options, got {len(question['options'])}"
    
    if not all(isinstance(opt, str) and opt.strip() for opt in question["options"]):
        return False, "All options must be non-empty strings"
    
    # Validate answer - try exact match first, then case-insensitive
    answer = question["answer"]
    options = question["options"]
    
    if answer not in options:
        # Try case-insensitive match
        answer_lower = answer.lower().strip()
        matched = False
        for i, opt in enumerate(options):
            if opt.lower().strip() == answer_lower:
                # Auto-fix: update answer to match exact option
                question["answer"] = opt
                matched = True
                break
        
        if not matched:
            return False, f"Answer '{answer}' not found in options: {options}"
    
    # Validate category
    valid_categories = ["Quantitative", "Logical", "Verbal"]
    if question["category"] not in valid_categories:
        # Try to auto-fix common variations
        cat_lower = question["category"].lower()
        if "quant" in cat_lower or "math" in cat_lower or "numeric" in cat_lower:
            question["category"] = "Quantitative"
        elif "logic" in cat_lower or "reason" in cat_lower:
            question["category"] = "Logical"
        elif "verb" in cat_lower or "english" in cat_lower or "language" in cat_lower:
            question["category"] = "Verbal"
        else:
            return False, f"Invalid category '{question['category']}'. Must be one of: {valid_categories}"
    
    return True, ""


def validate_questions(questions: List[Dict[str, Any]]) -> tuple[bool, List[str]]:
    """
    Validate a list of questions
    
    Args:
        questions: List of question dictionaries
        
    Returns:
        Tuple of (is_valid, list_of_errors)
    """
    errors = []
    
    if not isinstance(questions, list):
        errors.append("Questions must be a list")
        return False, errors
    
    if len(questions) == 0:
        errors.append("No questions generated")
        return False, errors
    
    for i, question in enumerate(questions):
        is_valid, error_msg = validate_question(question)
        if not is_valid:
            errors.append(f"Question {i + 1}: {error_msg}")
    
    return len(errors) == 0, errors


def calculate_score(user_answers: List[str], correct_answers: List[str]) -> tuple[int, int]:
    """
    Calculate score from user answers
    
    Args:
        user_answers: List of user's selected answers
        correct_answers: List of correct answers
        
    Returns:
        Tuple of (score, total_questions)
    """
    if len(user_answers) != len(correct_answers):
        raise ValueError("Answer lists must have same length")
    
    score = sum(1 for user, correct in zip(user_answers, correct_answers) if user == correct)
    return score, len(correct_answers)


def format_percentage(value: float) -> str:
    """
    Format a decimal value as percentage
    
    Args:
        value: Decimal value (0.0 to 1.0)
        
    Returns:
        Formatted percentage string
    """
    return f"{value * 100:.1f}%"


def sanitize_filename(filename: str) -> str:
    """
    Sanitize a filename by removing invalid characters
    
    Args:
        filename: Original filename
        
    Returns:
        Sanitized filename
    """
    # Remove invalid characters
    sanitized = re.sub(r'[<>:"/\\|?*]', '_', filename)
    # Remove leading/trailing spaces and dots
    sanitized = sanitized.strip('. ')
    return sanitized
