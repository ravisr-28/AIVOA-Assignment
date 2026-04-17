import os
import sys
from pathlib import Path
from typing import Any, Dict

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Ensure the repo root is on sys.path so `import backend.*` works
# even when uvicorn is launched from inside the `backend/` folder.
REPO_ROOT = str(Path(__file__).resolve().parents[1])
if REPO_ROOT not in sys.path:
  sys.path.insert(0, REPO_ROOT)

from backend.agent.langgraph_agent import run_langgraph_agent
from backend.models import ChatRequest, ChatResponse

load_dotenv()

app = FastAPI(title='AI-First CRM - Log Interaction')

app.add_middleware(
  CORSMiddleware,
  allow_origins=['*'],
  allow_credentials=True,
  allow_methods=['*'],
  allow_headers=['*'],
)


def _empty_form_state() -> Dict[str, Any]:
  return {
    'hcpName': '',
    'interactionType': '',
    'date': '',
    'time': '',
    'attenders': '',
    'topicsDiscussed': '',
    'materialsShared': [],
    'samplesDistributed': '',
    'sentiment': '',
    'outcomes': '',
    'followUpActions': ''
  }


class _Session:
  def __init__(self):
    self.form_state = _empty_form_state()


SESSIONS: Dict[str, _Session] = {}


@app.get('/health')
def health():
  return {'status': 'ok'}


@app.post('/api/chat', response_model=ChatResponse)
def chat(payload: ChatRequest):
  conversation_id = payload.conversation_id
  message = payload.message

  if conversation_id not in SESSIONS:
    SESSIONS[conversation_id] = _Session()

  session = SESSIONS[conversation_id]
  try:
    result = run_langgraph_agent(
      user_message=message,
      current_form_state=session.form_state
    )

    # Update session with the agent's computed state.
    session.form_state = result.get('form_state', session.form_state)

    return ChatResponse(
      assistant_message=result.get('assistant_message', ''),
      form_state=session.form_state,
      tool_used=result.get('tool_used', 'log_interaction')
    )
  except Exception as e:
    # Keep the server alive and show the issue in the UI.
    return ChatResponse(
      assistant_message=str(e) or 'AI tool execution failed.',
      form_state=session.form_state,
      tool_used='error'
    )


if __name__ == '__main__':
  import uvicorn

  port = int(os.getenv('PORT', '8000'))
  uvicorn.run(app, host='0.0.0.0', port=port)

