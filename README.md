# Epic & User Story Generator

A Streamlit-based application that helps project managers and product owners create well-structured epics and their associated user stories using AI assistance.

## Features

- **📋 Epic Management**: Create and manage epics with business objectives and acceptance criteria
- **💬 Natural Language Interface**: Chat-like interface to describe and generate epics and user stories
- **📎 Context Upload**: Support for uploading PRDs, requirements, and other context files
- **🕒 Version Control**: Track and manage different versions of generated epics and their user stories
- **⏱️ Epic & Story Estimation**: Optional estimation feature with team configuration for both epics and individual stories
- **🔄 AI Learning**: Feedback system that learns from accepted epics and stories to improve future generations
- **📤 Export Options**: Export epics, stories and estimates in CSV, JSON, and Markdown formats

## Installation

1. Clone or download this project
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Set up your OpenAI API key:
   - Copy `.env.example` to `.env`
   - Add your OpenAI API key to the `.env` file
   - Or enter it directly in the application interface

## Usage

1. Start the application:
   ```bash
   streamlit run app.py
   ```

2. Open your browser to the provided URL (typically `http://localhost:8501`)

3. **Create Epics & Generate Stories**:
   - Create epics using AI-assisted or manual entry modes
   - Upload context files (PRD, requirements, documentation) for better results
   - Generate user stories within epic context
   - Review and accept generated epics and stories

4. **Estimate Epics & Stories** (Optional):
   - Configure your team composition and experience level
   - Generate epic-level estimates based on contained user stories
   - Get individual story point estimates and time breakdowns

5. **Manage Versions & Learning**:
   - View previous versions of epics and their associated stories
   - Track epic evolution and story changes over time
   - Accept epics and stories to train the AI for better future generations
   - Export data for external use

## User Story Format

**Epics** represent large bodies of work with business objectives, while **User Stories** follow the standard format:
> "As a [persona], I want [functionality], so that [benefit/value]."

Each epic contains multiple related user stories that collectively fulfill the epic's business objective.

## Project Structure

```
user-story-generator/
├── app.py                          # Main Epic & User Story Generator application
├── requirements.txt                # Python dependencies
├── .env.example                   # Environment variables template
├── src/
│   ├── components/
│   │   ├── epic_interface.py      # Epic creation and management UI
│   │   ├── chat_interface.py      # Legacy chat UI components
│   │   └── estimation.py          # Estimation features
│   └── utils/
│       ├── database.py            # SQLite database management (epics, stories, versions)
│       └── llm_handler.py         # OpenAI API integration (epic & story generation)
├── data/                          # Database storage (epics, stories, versions, learning insights)
└── logs/                          # Application logs
```

## Requirements

- Python 3.12.2+
- OpenAI API key
- Internet connection for AI features

## Contributing

Feel free to submit issues and enhancement requests!