# User Story Generator

A Streamlit-based application that helps project managers and product owners create well-structured user stories using AI assistance.

## Features

- **💬 Natural Language Interface**: Chat-like interface to describe and generate user stories
- **📎 Context Upload**: Support for uploading Epic documents, PRDs, and other context files
- **🕒 Version Control**: Track and manage different versions of generated user stories
- **⏱️ Story Estimation**: Optional estimation feature with team configuration
- **🔄 AI Training**: Feedback system to improve story generation over time
- **📤 Export Options**: Export stories and estimates in CSV, JSON, and Markdown formats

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

3. **Generate Stories**:
   - Use the chat interface to describe what user stories you need
   - Upload context files (Epic, PRD, documentation) for better results
   - Review and accept generated stories

4. **Estimate Stories** (Optional):
   - Configure your team composition
   - Provide timeframe and epic context
   - Generate effort estimates for each story

5. **Manage Versions**:
   - View previous versions of generated stories
   - Load or delete specific versions
   - Export data for external use

## User Story Format

Stories follow the standard format:
> "As a [persona], I want [functionality], so that [benefit/value]."

## Project Structure

```
user-story-generator/
├── app.py                          # Main Streamlit application
├── requirements.txt                # Python dependencies
├── .env.example                   # Environment variables template
├── src/
│   ├── components/
│   │   ├── chat_interface.py      # Chat UI components
│   │   └── estimation.py          # Estimation features
│   └── utils/
│       ├── database.py            # SQLite database management
│       └── llm_handler.py         # OpenAI API integration
├── data/                          # Database storage
└── logs/                          # Application logs
```

## Requirements

- Python 3.12.2+
- OpenAI API key
- Internet connection for AI features

## Contributing

Feel free to submit issues and enhancement requests!