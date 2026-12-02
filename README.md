# AI Meeting Insights Generator

A production-style Streamlit application that turns meeting recordings or transcripts into actionable AI insights. It supports audio transcription with open-source Whisper, structured analysis with Google Gemini, dashboards with Plotly, and professional PDF report generation with ReportLab.

## Features

- Upload MP3, WAV, TXT, and PDF meeting files
- Transcribe audio locally with Whisper
- Display searchable transcripts
- Generate executive summaries, discussion points, decisions, owners, deadlines, risks, blockers, questions, pending tasks, and suggestions
- Create professional follow-up emails
- Estimate sentiment with a confidence gauge
- Show meeting statistics, keyword charts, action/decision breakdowns, and timelines
- Chat with the meeting transcript using Gemini as contextual AI
- Export a polished PDF report
- Dark/light compatible Streamlit UI
- Cached Whisper model loading and cached Gemini responses

## Architecture

The app is split into Streamlit pages and utility modules:

- `app.py`: landing page and navigation shell
- `pages/Upload.py`: file intake, transcription, transcript viewer, AI insight generation, and PDF export
- `pages/Dashboard.py`: statistics, charts, sentiment, keywords, and timeline
- `pages/Chat.py`: contextual meeting Q&A
- `utils/whisper_utils.py`: Whisper transcription and transcript extraction
- `utils/gemini_utils.py`: Gemini calls, fallback analysis, session state, and statistics
- `utils/charts.py`: Plotly charts
- `utils/sentiment.py`: local sentiment, keywords, and speaker estimation
- `utils/pdf_generator.py`: ReportLab PDF export

## Installation

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Create or update `.env`:

```env
GEMINI_API_KEY=your_google_gemini_api_key
GEMINI_MODEL=gemini-2.5-flash
WHISPER_MODEL=base
```

Whisper also requires FFmpeg to process audio files. Install FFmpeg and ensure it is available on your system PATH.

## Usage

```bash
streamlit run app.py
```

Open the local Streamlit URL, upload a meeting file or paste a transcript, then generate insights. The app includes local fallback extraction if `GEMINI_API_KEY` is not set, which is useful for UI demos, but live AI analysis requires Gemini.

## Screenshots

Add screenshots here after running the app:

- Home page
- Upload and transcript viewer
- AI insights
- Dashboard
- Chat with meeting
- PDF report

## Tech Stack

- Python
- Streamlit
- Google Gemini API
- OpenAI Whisper
- Pandas
- Plotly
- ReportLab
- python-dotenv
- pypdf

## Folder Structure

```text
AI_Meeting_Insights/
├── app.py
├── requirements.txt
├── .env
├── README.md
├── pages/
│   ├── Upload.py
│   ├── Dashboard.py
│   └── Chat.py
├── utils/
│   ├── whisper_utils.py
│   ├── gemini_utils.py
│   ├── pdf_generator.py
│   ├── charts.py
│   └── sentiment.py
├── assets/
├── uploads/
└── reports/
```

## Future Enhancements

- Speaker diarization with pyannote.audio
- Calendar integration for automatic follow-up scheduling
- Team workspace and meeting history
- Vector database backed long-meeting search
- Authentication and role-based access
- Cloud object storage for recordings and reports

## License

MIT License. Use freely for learning, demos, and portfolio projects.
