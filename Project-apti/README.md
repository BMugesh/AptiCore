# Adaptive Aptitude Assessment System

An intelligent aptitude testing platform with diagnostic capabilities that adapts to user performance and targets weak areas.

## 🎯 Features

- **Adaptive Question Generation**: AI-powered questions that target your weak areas
- **Multiple Purposes**: Software Company, GATE Preparation, General Aptitude
- **Difficulty Levels**: Easy, Medium, Hard, Elite
- **Performance Analytics**: Detailed category-wise performance tracking
- **Visual Reports**: Interactive charts and performance visualization
- **Export Results**: Save your test results in JSON/CSV format

## 🚀 Setup

### Prerequisites

- Python 3.8 or higher
- Groq API key ([Get one here](https://console.groq.com/keys))

### Installation

1. **Clone or navigate to the project directory**:
   ```bash
   cd c:\Mugi\Projects\Project-apti
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure API Key**:
   - Copy `.env.example` to `.env`:
     ```bash
     copy .env.example .env
     ```
   - Edit `.env` and add your Groq API key:
     ```
     GROQ_API_KEY=your_actual_api_key_here
     ```

## 📖 Usage

### Running the Application

```bash
streamlit run app.py
```

The application will open in your browser at `http://localhost:8501`

### Taking a Test

1. **Configure Test**:
   - Select your purpose (Software Company, GATE, or General)
   - Choose difficulty level
   - Set number of questions (5-20)

2. **Answer Questions**:
   - Read each question carefully
   - Select your answer from the options
   - Navigate using Previous/Next buttons
   - Submit when complete

3. **View Results**:
   - See your overall score and percentage
   - Review category-wise performance
   - Identify weak and strong areas
   - Export results for future reference

4. **Adaptive Mode** (Optional):
   - If weak areas are detected, take an adaptive test
   - 60-70% of questions will target your weak areas
   - Improve performance through focused practice

## 🏗️ Project Structure

```
Project-apti/
├── app.py                      # Main Streamlit application
├── requirements.txt            # Python dependencies
├── .env.example               # Environment variable template
├── .gitignore                 # Git ignore rules
├── src/
│   ├── question_generator.py  # AI question generation engine
│   ├── performance_tracker.py # Performance analytics
│   ├── config.py              # Configuration and prompts
│   └── utils.py               # Utility functions
└── README.md                  # This file
```

## 🎓 Question Categories

- **Quantitative**: Math, arithmetic, data interpretation
- **Logical**: Pattern recognition, reasoning, puzzles
- **Verbal**: Comprehension, grammar, vocabulary

## 🔧 Configuration

### Difficulty Definitions

- **Easy**: Fundamentals, direct logic
- **Medium**: Multi-step reasoning
- **Hard**: Tricky constraints, time pressure
- **Elite**: CAT/GATE-level deep reasoning

### Performance Thresholds

- **Weak Area**: < 50% accuracy
- **Strong Area**: ≥ 75% accuracy

## 📊 Adaptive Algorithm

The system uses intelligent targeting:
- Analyzes performance across categories
- Identifies weak areas (< 50% accuracy)
- Generates 60-70% questions from weak areas
- Maintains difficulty consistency
- Avoids repetition from previous tests

## 🛠️ Troubleshooting

### API Key Issues

If you see "GROQ_API_KEY not found":
1. Ensure `.env` file exists in project root
2. Verify API key is correctly set
3. Restart the Streamlit application

### Question Generation Errors

If questions fail to generate:
1. Check internet connection
2. Verify API key is valid
3. Check Groq API quota/limits

### Import Errors

If you encounter module import errors:
```bash
pip install -r requirements.txt --upgrade
```

## 📝 License

This project is for educational purposes.

## 🤝 Contributing

Feel free to submit issues or enhancement requests!

## 💡 Tips

- Start with Easy/Medium difficulty to build confidence
- Use adaptive mode to focus on weak areas
- Export results to track progress over time
- Take breaks between tests for better performance

---

**Powered by Groq AI** 🚀
