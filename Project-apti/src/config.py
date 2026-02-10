"""
Configuration constants for the Adaptive Aptitude Assessment System
"""

# Difficulty definitions
DIFFICULTY_DEFINITIONS = {
    "Easy": "Fundamentals, direct logic",
    "Medium": "Multi-step reasoning",
    "Hard": "Tricky constraints, time pressure",
    "Elite": "CAT/GATE-level deep reasoning"
}

# Category mappings
CATEGORIES = ["Quantitative", "Logical", "Verbal"]

# Purpose-specific guidelines
PURPOSE_GUIDELINES = {
    "Software Company": {
        "description": "Focus on speed-based elimination, mix Quantitative, Logical, and Verbal",
        "style": "Hiring-test style questions (AMCAT / TCS / Accenture)"
    },
    "GATE Preparation": {
        "description": "Focus on conceptual depth, emphasize Quantitative Aptitude and Logical Reasoning",
        "style": "Avoid grammar-based verbal questions"
    },
    "General Aptitude": {
        "description": "Balanced mix of all categories",
        "style": "General aptitude test questions"
    }
}

# Performance thresholds
WEAK_AREA_THRESHOLD = 0.50  # Below 50% accuracy
STRONG_AREA_THRESHOLD = 0.75  # Above 75% accuracy

# Adaptive question distribution
WEAK_AREA_FOCUS_MIN = 0.60  # Minimum 60% from weak areas
WEAK_AREA_FOCUS_MAX = 0.70  # Maximum 70% from weak areas

# Question generation settings
DEFAULT_QUESTION_COUNT = 10
MIN_QUESTION_COUNT = 5
MAX_QUESTION_COUNT = 20

# Prompt template for adaptive question generation
ADAPTIVE_PROMPT_TEMPLATE = """You are an advanced aptitude assessment engine with diagnostic intelligence.

The user has already attempted an initial set of questions.
Your task is to generate a new set of aptitude questions that TARGET the user's weak areas.

USER CONTEXT:
- Purpose: {PURPOSE}
- Difficulty Level: {DIFFICULTY}
- Weak Areas: {WEAK_AREAS}
- Strong Areas: {STRONG_AREAS}

GENERATION RULES (MANDATORY):
- Generate EXACTLY {N} questions
- Each question carries exactly 1 mark
- Questions must be solvable without calculators
- No repeated concepts from previous questions
- Avoid ambiguity or opinion-based questions

ADAPTIVE FOCUS RULES:
- At least 60–70% of questions MUST come from WEAK_AREAS
- Remaining questions may come from neutral areas
- Minimize questions from STRONG_AREAS
- Difficulty must strictly match {DIFFICULTY}

PURPOSE-SPECIFIC GUIDELINES:

IF Purpose = "Software Company":
- Focus on speed-based elimination
- Mix Quantitative, Logical, and Verbal
- Hiring-test style questions (AMCAT / TCS / Accenture)

IF Purpose = "GATE Preparation":
- Focus on conceptual depth
- Emphasize Quantitative Aptitude and Logical Reasoning
- Avoid grammar-based verbal questions

IF Purpose = "General Aptitude":
- Balanced mix of all categories
- General aptitude test questions

DIFFICULTY DEFINITIONS:
- Easy: Fundamentals, direct logic
- Medium: Multi-step reasoning
- Hard: Tricky constraints, time pressure
- Elite: CAT/GATE-level deep reasoning

OUTPUT FORMAT (STRICT):
Return ONLY valid JSON in this exact format:

{{
  "questions": [
    {{
      "question": "Clear aptitude question",
      "options": ["A", "B", "C", "D"],
      "answer": "A",
      "category": "Quantitative"
    }}
  ]
}}

FINAL QUALITY CHECK:
- Exactly one correct answer per question
- Options must be plausible
- Questions must feel like real exam questions
- Focus MUST reflect weak areas

Generate now."""

# Initial prompt template (no weak/strong areas)
INITIAL_PROMPT_TEMPLATE = """You are an advanced aptitude assessment engine.

Your task is to generate aptitude questions for an initial assessment.

USER CONTEXT:
- Purpose: {PURPOSE}
- Difficulty Level: {DIFFICULTY}

GENERATION RULES (MANDATORY):
- Generate EXACTLY {N} questions
- Each question carries exactly 1 mark
- Questions must be solvable without calculators
- Avoid ambiguity or opinion-based questions
- Distribute questions evenly across categories: Quantitative, Logical, Verbal

PURPOSE-SPECIFIC GUIDELINES:

IF Purpose = "Software Company":
- Focus on speed-based elimination
- Mix Quantitative, Logical, and Verbal
- Hiring-test style questions (AMCAT / TCS / Accenture)

IF Purpose = "GATE Preparation":
- Focus on conceptual depth
- Emphasize Quantitative Aptitude and Logical Reasoning
- Avoid grammar-based verbal questions

IF Purpose = "General Aptitude":
- Balanced mix of all categories
- General aptitude test questions

DIFFICULTY DEFINITIONS:
- Easy: Fundamentals, direct logic
- Medium: Multi-step reasoning
- Hard: Tricky constraints, time pressure
- Elite: CAT/GATE-level deep reasoning

OUTPUT FORMAT (STRICT):
Return ONLY valid JSON in this exact format:

{{
  "questions": [
    {{
      "question": "Clear aptitude question",
      "options": ["A", "B", "C", "D"],
      "answer": "A",
      "category": "Quantitative"
    }}
  ]
}}

FINAL QUALITY CHECK:
- Exactly one correct answer per question
- Options must be plausible
- Questions must feel like real exam questions

Generate now."""
