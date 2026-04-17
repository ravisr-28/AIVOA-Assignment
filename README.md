# AI-First CRM - HCP Interaction Logger

A modern CRM application with AI-powered interaction logging for healthcare professionals.

## Overview

This application features a split-screen interface with:
- **Left Panel**: CRM form for logging HCP (Healthcare Provider) interactions
- **Right Panel**: AI Assistant that processes natural language and auto-populates the form

## Features

- **Natural Language Processing**: Describe interactions in plain English
- **Auto-Population**: AI automatically extracts and fills form fields
- **Real-time Updates**: Instant form updates based on AI responses
- **Responsive Design**: Works seamlessly on desktop and mobile devices
- **Professional UI**: Clean, modern interface with consistent styling

## Tech Stack

### Frontend
- React with Redux Toolkit for state management
- Vite for development and building
- TailwindCSS for styling
- Modern CSS with responsive design

### Backend
- FastAPI for REST API
- LangGraph for AI agent orchestration
- Groq API for AI processing
- Pydantic for data validation

## Quick Start

### Prerequisites
- Node.js 18+ and npm
- Python 3.8+
- Groq API key (optional for development)

### Backend Setup
```bash
cd backend
pip install -r requirements.txt

# Create .env file with your Groq API key
echo "GROQ_API_KEY=your_api_key_here" > .env
echo "GROQ_MODEL=groq/compound" >> .env

# Start the backend server
python3 -m uvicorn main:app --reload --port 8000
```

### Frontend Setup
```bash
cd frontend
npm install
npm run dev
```

### Access the Application
- Frontend: http://localhost:5173
- Backend API: http://localhost:8000
- API Health Check: http://localhost:8000/health

## Usage

1. **Open the application** in your browser
2. **Type your interaction** in the AI Assistant panel (right side)
3. **AI processes** your message and automatically fills the CRM form
4. **Review and confirm** the populated fields
5. **Log the interaction** using the Log button

## Example Usage

Type in the AI Assistant:
```
"Met Dr. Sarah Johnson today for a product presentation, she seemed very interested and positive about our new medication"
```

The AI will automatically:
- Extract HCP name: "Dr. Sarah Johnson"
- Identify interaction type: "Presentation"
- Set sentiment: "Positive"
- Populate all relevant form fields

## Development Notes

- **Mock Mode**: Works without API key for development
- **Real API**: Add your Groq API key to `.env` for production
- **Responsive**: Fully responsive design for all screen sizes
- **Accessible**: Includes ARIA labels and semantic HTML

## API Endpoints

- `POST /api/chat` - Process AI messages and update form state
- `GET /health` - Health check endpoint

## License

MIT License - feel free to use and modify for your projects.
