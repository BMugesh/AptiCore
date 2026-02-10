"""
Question History Manager
Tracks previously generated questions to prevent repetition
"""

import json
import os
from typing import List, Dict, Any
from datetime import datetime
import hashlib


class QuestionHistory:
    """Manages history of generated questions to prevent repetition"""
    
    def __init__(self, history_file: str = "question_history.json"):
        """
        Initialize question history manager
        
        Args:
            history_file: Path to history file
        """
        self.history_file = history_file
        self.history = self._load_history()
        
    def _load_history(self) -> Dict[str, Any]:
        """Load question history from file"""
        if os.path.exists(self.history_file):
            try:
                with open(self.history_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                print(f"Error loading history: {e}")
                return {"questions": [], "hashes": set()}
        return {"questions": [], "hashes": []}
    
    def _save_history(self):
        """Save question history to file"""
        try:
            # Convert set to list for JSON serialization
            save_data = {
                "questions": self.history["questions"],
                "hashes": list(self.history.get("hashes", []))
            }
            with open(self.history_file, 'w', encoding='utf-8') as f:
                json.dump(save_data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving history: {e}")
    
    def _hash_question(self, question_text: str) -> str:
        """
        Create hash of question text for comparison
        
        Args:
            question_text: Question text to hash
            
        Returns:
            MD5 hash of normalized question text
        """
        # Normalize: lowercase, strip whitespace
        normalized = question_text.lower().strip()
        return hashlib.md5(normalized.encode()).hexdigest()
    
    def is_duplicate(self, question_text: str) -> bool:
        """
        Check if question already exists in history
        
        Args:
            question_text: Question text to check
            
        Returns:
            True if duplicate, False otherwise
        """
        question_hash = self._hash_question(question_text)
        hashes = set(self.history.get("hashes", []))
        return question_hash in hashes
    
    def add_questions(self, questions: List[Dict[str, Any]]):
        """
        Add new questions to history
        
        Args:
            questions: List of question dictionaries
        """
        hashes = set(self.history.get("hashes", []))
        
        for q in questions:
            question_text = q.get("question", "")
            question_hash = self._hash_question(question_text)
            
            if question_hash not in hashes:
                self.history["questions"].append({
                    "question": question_text,
                    "category": q.get("category", ""),
                    "hash": question_hash,
                    "timestamp": datetime.now().isoformat()
                })
                hashes.add(question_hash)
        
        self.history["hashes"] = list(hashes)
        self._save_history()
    
    def filter_duplicates(self, questions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Filter out duplicate questions from a list
        
        Args:
            questions: List of question dictionaries
            
        Returns:
            List of unique questions only
        """
        unique_questions = []
        
        for q in questions:
            if not self.is_duplicate(q.get("question", "")):
                unique_questions.append(q)
        
        return unique_questions
    
    def get_stats(self) -> Dict[str, Any]:
        """
        Get statistics about question history
        
        Returns:
            Dictionary with history statistics
        """
        return {
            "total_questions": len(self.history["questions"]),
            "unique_hashes": len(set(self.history.get("hashes", []))),
            "oldest_question": self.history["questions"][0]["timestamp"] if self.history["questions"] else None,
            "newest_question": self.history["questions"][-1]["timestamp"] if self.history["questions"] else None
        }
    
    def clear_history(self):
        """Clear all question history"""
        self.history = {"questions": [], "hashes": []}
        self._save_history()
