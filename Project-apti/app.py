"""
Adaptive Aptitude Assessment System
Main Streamlit Application
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime
import os

from src.question_generator import AdaptiveQuestionGenerator
from src.performance_tracker import PerformanceTracker
from src.config import (
    DIFFICULTY_DEFINITIONS,
    PURPOSE_GUIDELINES,
    DEFAULT_QUESTION_COUNT,
    MIN_QUESTION_COUNT,
    MAX_QUESTION_COUNT
)
from src.utils import sanitize_filename


# Page configuration
st.set_page_config(
    page_title="Adaptive Aptitude Assessment",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        text-align: center;
        margin-bottom: 2rem;
    }
    .question-box {
        background-color: #f0f2f6;
        padding: 1.5rem;
        border-radius: 10px;
        margin: 1rem 0;
    }
    .score-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 2rem;
        border-radius: 15px;
        text-align: center;
        margin: 1rem 0;
    }
    .category-card {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 10px;
        border-left: 4px solid #1f77b4;
        margin: 0.5rem 0;
    }
</style>
""", unsafe_allow_html=True)


def initialize_session_state():
    """Initialize session state variables"""
    if 'page' not in st.session_state:
        st.session_state.page = 'config'
    if 'questions' not in st.session_state:
        st.session_state.questions = []
    if 'current_question' not in st.session_state:
        st.session_state.current_question = 0
    if 'user_answers' not in st.session_state:
        st.session_state.user_answers = []
    if 'tracker' not in st.session_state:
        st.session_state.tracker = PerformanceTracker()
    if 'generator' not in st.session_state:
        try:
            st.session_state.generator = AdaptiveQuestionGenerator()
        except ValueError as e:
            st.error(f"⚠️ {str(e)}")
            st.info("Please create a `.env` file with your `GROQ_API_KEY`")
            st.stop()
    if 'test_config' not in st.session_state:
        st.session_state.test_config = {}
    if 'is_adaptive' not in st.session_state:
        st.session_state.is_adaptive = False


def config_page():
    """Configuration page for test setup"""
    st.markdown('<div class="main-header">🎯 Adaptive Aptitude Assessment</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Intelligent Testing with Diagnostic Targeting</div>', unsafe_allow_html=True)
    
    st.markdown("---")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📋 Test Configuration")
        
        purpose = st.selectbox(
            "Why are you taking this test?",
            ["Software Company", "GATE Preparation", "General Aptitude"],
            help="Select the purpose of your aptitude test"
        )
        
        difficulty = st.selectbox(
            "Select Difficulty Level",
            ["Easy", "Medium", "Hard", "Elite"],
            index=1,
            help="Choose the difficulty level for your test"
        )
        
        question_count = st.slider(
            "Number of Questions",
            min_value=MIN_QUESTION_COUNT,
            max_value=MAX_QUESTION_COUNT,
            value=DEFAULT_QUESTION_COUNT,
            step=5
        )
    
    with col2:
        st.subheader("ℹ️ About This Test")
        
        st.info(f"""
        **Purpose:** {purpose}
        
        {PURPOSE_GUIDELINES[purpose]['description']}
        
        **Style:** {PURPOSE_GUIDELINES[purpose]['style']}
        """)
        
        st.warning(f"""
        **Difficulty:** {difficulty}
        
        {DIFFICULTY_DEFINITIONS[difficulty]}
        """)
    
    st.markdown("---")
    
    if st.button("🚀 Start Test", type="primary", use_container_width=True):
        # Save configuration
        st.session_state.test_config = {
            'purpose': purpose,
            'difficulty': difficulty,
            'question_count': question_count
        }
        
        # Generate initial questions
        with st.spinner("🔄 Generating questions..."):
            try:
                questions = st.session_state.generator.generate_initial_questions(
                    purpose=purpose,
                    difficulty=difficulty,
                    count=question_count
                )
                
                st.session_state.questions = questions
                st.session_state.current_question = 0
                st.session_state.user_answers = []
                st.session_state.tracker.reset()
                st.session_state.tracker.start_test()
                st.session_state.is_adaptive = False
                st.session_state.page = 'test'
                st.rerun()
                
            except Exception as e:
                st.error(f"❌ Error generating questions: {str(e)}")


def test_page():
    """Test page for answering questions"""
    config = st.session_state.test_config
    questions = st.session_state.questions
    current_idx = st.session_state.current_question
    
    # Header
    st.markdown(f'<div class="main-header">📝 {config["purpose"]} Test</div>', unsafe_allow_html=True)
    
    # Progress bar
    progress = (current_idx + 1) / len(questions)
    st.progress(progress)
    st.caption(f"Question {current_idx + 1} of {len(questions)}")
    
    st.markdown("---")
    
    # Display question
    question = questions[current_idx]
    
    st.markdown(f'<div class="question-box">', unsafe_allow_html=True)
    st.markdown(f"### Question {current_idx + 1}")
    st.markdown(f"**Category:** {question['category']}")
    st.markdown(f"**{question['question']}**")
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Answer options
    answer = st.radio(
        "Select your answer:",
        options=question['options'],
        key=f"q_{current_idx}",
        index=None
    )
    
    st.markdown("---")
    
    # Navigation buttons
    col1, col2, col3 = st.columns([1, 1, 1])
    
    with col1:
        if current_idx > 0:
            if st.button("⬅️ Previous", use_container_width=True):
                st.session_state.current_question -= 1
                st.rerun()
    
    with col3:
        if answer is not None:
            if current_idx < len(questions) - 1:
                if st.button("Next ➡️", type="primary", use_container_width=True):
                    # Record answer
                    if len(st.session_state.user_answers) <= current_idx:
                        st.session_state.user_answers.append(answer)
                        st.session_state.tracker.record_answer(question, answer)
                    else:
                        st.session_state.user_answers[current_idx] = answer
                    
                    st.session_state.current_question += 1
                    st.rerun()
            else:
                if st.button("✅ Submit Test", type="primary", use_container_width=True):
                    # Record final answer
                    if len(st.session_state.user_answers) <= current_idx:
                        st.session_state.user_answers.append(answer)
                        st.session_state.tracker.record_answer(question, answer)
                    else:
                        st.session_state.user_answers[current_idx] = answer
                    
                    st.session_state.tracker.end_test()
                    st.session_state.page = 'results'
                    st.rerun()


def results_page():
    """Results page showing performance analytics"""
    tracker = st.session_state.tracker
    config = st.session_state.test_config
    
    summary = tracker.get_performance_summary()
    
    # Header
    st.markdown('<div class="main-header">📊 Test Results</div>', unsafe_allow_html=True)
    
    # Overall score card
    correct = summary['overall']['correct']
    total = summary['overall']['total']
    percentage = summary['overall']['percentage']
    
    st.markdown(f"""
    <div class="score-card">
        <h1>{correct}/{total}</h1>
        <h2>{percentage:.1f}%</h2>
        <p>Overall Score</p>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Category performance
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📈 Category Performance")
        
        for category, perf in summary['category_performance'].items():
            if perf['total'] > 0:
                # Determine color based on performance
                if perf['accuracy'] >= 0.75:
                    status = "🟢"
                    status_text = "Strong"
                elif perf['accuracy'] < 0.5:
                    status = "🔴"
                    status_text = "Weak"
                else:
                    status = "🟡"
                    status_text = "Average"
                
                # Use Streamlit container instead of HTML
                with st.container():
                    st.markdown(f"**{status} {category}** ({status_text})")
                    st.write(f"Score: {perf['correct']}/{perf['total']} ({perf['percentage']})")
                    st.write(f"Accuracy: {perf['accuracy']:.1%}")
                    st.markdown("---")
    
    with col2:
        st.subheader("📊 Performance Chart")
        
        # Create bar chart
        categories = []
        accuracies = []
        
        for cat, perf in summary['category_performance'].items():
            if perf['total'] > 0:
                categories.append(cat)
                accuracies.append(perf['accuracy'] * 100)
        
        fig = go.Figure(data=[
            go.Bar(
                x=categories,
                y=accuracies,
                marker_color=['#28a745' if acc >= 75 else '#dc3545' if acc < 50 else '#ffc107' for acc in accuracies],
                text=[f"{acc:.1f}%" for acc in accuracies],
                textposition='auto'
            )
        ])
        
        fig.update_layout(
            title="Category-wise Accuracy",
            xaxis_title="Category",
            yaxis_title="Accuracy (%)",
            yaxis_range=[0, 100],
            showlegend=False,
            height=400
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    
    # Weak and strong areas
    col1, col2 = st.columns(2)
    
    with col1:
        if summary['weak_areas']:
            st.error(f"**⚠️ Weak Areas:** {', '.join(summary['weak_areas'])}")
        else:
            st.success("**✅ No weak areas identified!**")
    
    with col2:
        if summary['strong_areas']:
            st.success(f"**💪 Strong Areas:** {', '.join(summary['strong_areas'])}")
        else:
            st.info("**ℹ️ No strong areas identified yet**")
    
    st.markdown("---")
    
    # Action buttons
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("🔄 Take New Test", use_container_width=True):
            st.session_state.page = 'config'
            st.session_state.tracker.reset()
            st.rerun()
    
    with col2:
        if summary['weak_areas'] and not st.session_state.is_adaptive:
            if st.button("🎯 Adaptive Test (Target Weak Areas)", type="primary", use_container_width=True):
                with st.spinner("🔄 Generating adaptive questions..."):
                    try:
                        questions = st.session_state.generator.generate_adaptive_questions(
                            purpose=config['purpose'],
                            difficulty=config['difficulty'],
                            weak_areas=summary['weak_areas'],
                            strong_areas=summary['strong_areas'],
                            count=config['question_count']
                        )
                        
                        st.session_state.questions = questions
                        st.session_state.current_question = 0
                        st.session_state.user_answers = []
                        st.session_state.tracker.reset()
                        st.session_state.tracker.start_test()
                        st.session_state.is_adaptive = True
                        st.session_state.page = 'test'
                        st.rerun()
                        
                    except Exception as e:
                        st.error(f"❌ Error generating adaptive questions: {str(e)}")
    
    with col3:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = sanitize_filename(f"results_{config['purpose']}_{timestamp}.json")
        
        if st.button("💾 Export Results", use_container_width=True):
            try:
                tracker.export_results(filename, format='json')
                st.success(f"✅ Results exported to `{filename}`")
            except Exception as e:
                st.error(f"❌ Export failed: {str(e)}")
    
    # Detailed answers (expandable)
    with st.expander("📋 View Detailed Answers"):
        for i, ans in enumerate(summary['detailed_answers']):
            icon = "✅" if ans['is_correct'] else "❌"
            st.markdown(f"""
            **{icon} Question {i + 1}** ({ans['category']})
            
            {ans['question']}
            
            - Your Answer: **{ans['user_answer']}**
            - Correct Answer: **{ans['correct_answer']}**
            """)
            st.markdown("---")


def main():
    """Main application entry point"""
    initialize_session_state()
    
    # Sidebar
    with st.sidebar:
        st.image("https://img.icons8.com/fluency/96/000000/test.png", width=80)
        st.title("Navigation")
        
        if st.session_state.page != 'config':
            st.info(f"""
            **Purpose:** {st.session_state.test_config.get('purpose', 'N/A')}
            
            **Difficulty:** {st.session_state.test_config.get('difficulty', 'N/A')}
            
            **Questions:** {st.session_state.test_config.get('question_count', 'N/A')}
            """)
        
        st.markdown("---")
        
        # Question history stats
        if 'generator' in st.session_state:
            st.subheader("📚 Question Bank")
            try:
                stats = st.session_state.generator.get_history_stats()
                st.metric("Unique Questions", stats['total_questions'])
                
                if st.button("🗑️ Clear History", help="Clear all saved questions to allow repeats"):
                    st.session_state.generator.clear_history()
                    st.success("History cleared!")
                    st.rerun()
            except Exception as e:
                st.caption("History stats unavailable")
        
        st.markdown("---")
        st.caption("Powered by Groq AI")
    
    # Route to appropriate page
    if st.session_state.page == 'config':
        config_page()
    elif st.session_state.page == 'test':
        test_page()
    elif st.session_state.page == 'results':
        results_page()


if __name__ == "__main__":
    main()
