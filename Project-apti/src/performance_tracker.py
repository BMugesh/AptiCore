"""
Performance Tracker for Adaptive Aptitude Assessment System
Tracks user performance, identifies weak/strong areas, and provides analytics
"""

from typing import List, Dict, Any, Optional
from datetime import datetime
import json
from src.config import WEAK_AREA_THRESHOLD, STRONG_AREA_THRESHOLD, CATEGORIES


class PerformanceTracker:
    """Tracks and analyzes user performance across categories"""
    
    def __init__(self):
        self.answers = []
        self.questions = []
        self.start_time = None
        self.end_time = None
        
    def start_test(self):
        """Mark the start of a test"""
        self.start_time = datetime.now()
        
    def end_test(self):
        """Mark the end of a test"""
        self.end_time = datetime.now()
        
    def record_answer(self, question: Dict[str, Any], user_answer: str):
        """
        Record a user's answer to a question
        
        Args:
            question: Question dictionary with 'question', 'options', 'answer', 'category'
            user_answer: User's selected answer
        """
        self.questions.append(question)
        self.answers.append({
            'question': question['question'],
            'category': question['category'],
            'correct_answer': question['answer'],
            'user_answer': user_answer,
            'is_correct': user_answer == question['answer']
        })
        
    def calculate_category_performance(self) -> Dict[str, Dict[str, Any]]:
        """
        Calculate performance metrics for each category
        
        Returns:
            Dictionary mapping category to performance metrics
        """
        category_stats = {cat: {'correct': 0, 'total': 0} for cat in CATEGORIES}
        
        for answer in self.answers:
            category = answer['category']
            if category in category_stats:
                category_stats[category]['total'] += 1
                if answer['is_correct']:
                    category_stats[category]['correct'] += 1
        
        # Calculate accuracy percentages
        performance = {}
        for category, stats in category_stats.items():
            if stats['total'] > 0:
                accuracy = stats['correct'] / stats['total']
                performance[category] = {
                    'correct': stats['correct'],
                    'total': stats['total'],
                    'accuracy': accuracy,
                    'percentage': f"{accuracy * 100:.1f}%"
                }
            else:
                performance[category] = {
                    'correct': 0,
                    'total': 0,
                    'accuracy': 0.0,
                    'percentage': "N/A"
                }
        
        return performance
        
    def identify_weak_areas(self) -> List[str]:
        """
        Identify categories where performance is below threshold
        
        Returns:
            List of category names that are weak areas
        """
        performance = self.calculate_category_performance()
        weak_areas = []
        
        for category, stats in performance.items():
            if stats['total'] > 0 and stats['accuracy'] < WEAK_AREA_THRESHOLD:
                weak_areas.append(category)
        
        return weak_areas
        
    def identify_strong_areas(self) -> List[str]:
        """
        Identify categories where performance is above threshold
        
        Returns:
            List of category names that are strong areas
        """
        performance = self.calculate_category_performance()
        strong_areas = []
        
        for category, stats in performance.items():
            if stats['total'] > 0 and stats['accuracy'] >= STRONG_AREA_THRESHOLD:
                strong_areas.append(category)
        
        return strong_areas
        
    def get_overall_score(self) -> tuple[int, int, float]:
        """
        Calculate overall score
        
        Returns:
            Tuple of (correct_count, total_count, percentage)
        """
        if not self.answers:
            return 0, 0, 0.0
            
        correct = sum(1 for ans in self.answers if ans['is_correct'])
        total = len(self.answers)
        percentage = (correct / total) * 100 if total > 0 else 0.0
        
        return correct, total, percentage
        
    def get_performance_summary(self) -> Dict[str, Any]:
        """
        Get comprehensive performance summary
        
        Returns:
            Dictionary with all performance metrics
        """
        correct, total, percentage = self.get_overall_score()
        category_performance = self.calculate_category_performance()
        weak_areas = self.identify_weak_areas()
        strong_areas = self.identify_strong_areas()
        
        time_taken = None
        if self.start_time and self.end_time:
            time_taken = (self.end_time - self.start_time).total_seconds()
        
        return {
            'overall': {
                'correct': correct,
                'total': total,
                'percentage': percentage,
                'time_taken_seconds': time_taken
            },
            'category_performance': category_performance,
            'weak_areas': weak_areas,
            'strong_areas': strong_areas,
            'detailed_answers': self.answers
        }
        
    def export_results(self, filename: str, format: str = 'json'):
        """
        Export results to file
        
        Args:
            filename: Output filename
            format: Export format ('json' or 'csv')
        """
        summary = self.get_performance_summary()
        
        if format == 'json':
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(summary, f, indent=2, ensure_ascii=False)
        elif format == 'csv':
            import csv
            with open(filename, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                
                # Write header
                writer.writerow(['Question', 'Category', 'Your Answer', 'Correct Answer', 'Result'])
                
                # Write answers
                for ans in self.answers:
                    writer.writerow([
                        ans['question'],
                        ans['category'],
                        ans['user_answer'],
                        ans['correct_answer'],
                        'Correct' if ans['is_correct'] else 'Incorrect'
                    ])
                
                # Write summary
                writer.writerow([])
                writer.writerow(['Overall Score', f"{summary['overall']['correct']}/{summary['overall']['total']}"])
                writer.writerow(['Percentage', f"{summary['overall']['percentage']:.1f}%"])
                
                writer.writerow([])
                writer.writerow(['Category Performance'])
                for cat, perf in summary['category_performance'].items():
                    writer.writerow([cat, f"{perf['correct']}/{perf['total']}", perf['percentage']])
        
    def reset(self):
        """Reset all tracking data"""
        self.answers = []
        self.questions = []
        self.start_time = None
        self.end_time = None
