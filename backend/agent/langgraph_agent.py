import datetime as _dt
import json
import os
import re
import sys
from pathlib import Path
from typing import Any, Dict, Literal, Optional, TypedDict

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.tools import tool
from langchain_groq import ChatGroq
from langgraph.graph import END, StateGraph

# Ensure the repo root is on sys.path so `import backend.*` works even when
# uvicorn is launched from a subdirectory.
REPO_ROOT = str(Path(__file__).resolve().parents[2])
if REPO_ROOT not in sys.path:
  sys.path.insert(0, REPO_ROOT)

from backend.models import (
  EditInteractionPatch,
  FollowUpActionsPayload,
  LogInteractionPayload,
  MaterialsPayload,
  SentimentOutcomePayload,
  ToolDecision,
  ToolName,
)

MODEL_NAME = os.getenv('GROQ_MODEL', 'groq/compound')


def _safe_json_extract(text: str) -> Dict[str, Any]:
  """
  Extract the first top-level JSON object from the model output.
  """
  if not text:
    return {}

  # Try a direct parse first.
  try:
    obj = json.loads(text)
    if isinstance(obj, dict):
      return obj
  except Exception:
    pass

  # Fallback: locate first {...} block.
  m = re.search(r'\{.*\}', text, flags=re.DOTALL)
  if not m:
    return {}

  try:
    obj = json.loads(m.group(0))
    if isinstance(obj, dict):
      return obj
  except Exception:
    return {}

  return {}


def _normalize_date(value: str) -> str:
  if not value:
    return ''
  v = value.strip().lower()
  today = _dt.date.today()
  out_format = '%d-%m-%Y'
  if v in {'today', 'todays', 'current'}:
    return today.strftime(out_format)
  if v in {'yesterday'}:
    return (today - _dt.timedelta(days=1)).strftime(out_format)
  if v in {'tomorrow'}:
    return (today + _dt.timedelta(days=1)).strftime(out_format)

  # Convert YYYY-MM-DD -> DD-MM-YYYY when applicable.
  m = re.match(r'^(\d{4})-(\d{2})-(\d{2})$', value.strip())
  if m:
    yyyy, mm, dd = m.group(1), m.group(2), m.group(3)
    return f'{dd}-{mm}-{yyyy}'

  return value.strip()


def _normalize_time(value: str) -> str:
  if not value:
    return ''
  return value.strip()


def _normalize_sentiment(value: str) -> str:
  if not value:
    return ''
  v = value.strip().lower()
  if v == 'positive':
    return 'Positive'
  if v == 'neutral':
    return 'Neutral'
  if v == 'negative':
    return 'Negative'
  # Keep as-is if unknown.
  return value.strip()


def _merge_patch(form_state: Dict[str, Any], patch: Dict[str, Any]) -> Dict[str, Any]:
  # Replace only provided keys; everything else remains unchanged.
  updated = dict(form_state)
  for k, v in patch.items():
    if v is None:
      continue
    updated[k] = v
  return updated


@tool('log_interaction')
def log_interaction(payload: LogInteractionPayload) -> Dict[str, Any]:
  """
  Full extraction and initial fill for the CRM form.
  Returns a complete `form_state` dict (replace mode).
  """
  updated = payload.model_dump()
  updated['date'] = _normalize_date(updated.get('date', ''))
  updated['time'] = _normalize_time(updated.get('time', ''))
  updated['sentiment'] = _normalize_sentiment(updated.get('sentiment', ''))
  return updated


@tool('edit_interaction')
def edit_interaction(patch: EditInteractionPatch) -> Dict[str, Any]:
  """
  Partial correction. Returns ONLY changed fields (patch mode).
  """
  raw_patch = patch.model_dump(exclude_none=True)

  if 'date' in raw_patch:
    raw_patch['date'] = _normalize_date(raw_patch.get('date', ''))
  if 'time' in raw_patch:
    raw_patch['time'] = _normalize_time(raw_patch.get('time', ''))
  if 'sentiment' in raw_patch:
    raw_patch['sentiment'] = _normalize_sentiment(raw_patch.get('sentiment', ''))

  return raw_patch


@tool('update_sentiment_and_outcomes')
def update_sentiment_and_outcomes(payload: SentimentOutcomePayload) -> Dict[str, Any]:
  """
  Update HCP sentiment and outcomes for the interaction.
  """
  patch = payload.model_dump(exclude_none=True)
  if 'sentiment' in patch:
    patch['sentiment'] = patch['sentiment'].title()
  return patch


@tool('update_materials_and_samples')
def update_materials_and_samples(payload: MaterialsPayload) -> Dict[str, Any]:
  """
  Update materials shared and samples distributed for the interaction.
  """
  # Patch mode: only values that are present will be applied by the graph.
  return payload.model_dump(exclude_none=True)


@tool('add_follow_up_actions')
def add_follow_up_actions(payload: FollowUpActionsPayload) -> Dict[str, Any]:
  """
  Add follow-up actions for the interaction.
  """
  # Patch mode: only provided followUpActions will be applied.
  return payload.model_dump(exclude_none=True)


class AgentState(TypedDict):
  user_message: str
  form_state: Dict[str, Any]
  tool_name: ToolName
  tool_args: Dict[str, Any]
  assistant_message: str


def _get_llm() -> ChatGroq:
  api_key = os.getenv('GROQ_API_KEY', '')
  if not api_key or api_key == 'your_groq_api_key_here':
    # Mock mode for development without valid API key
    return MockLLM()
  return ChatGroq(api_key=api_key, model=MODEL_NAME, temperature=0)


class MockLLM:
  """Mock LLM for development when no valid Groq API key is available."""
  
  def __init__(self):
    self.model = MODEL_NAME
    self.temperature = 0
  
  def invoke(self, messages):
    """Mock response that simulates AI processing."""
    user_message = ""
    for msg in messages:
      if hasattr(msg, 'content'):
        user_message += msg.content + " "
    
    # Simple pattern matching for demo purposes
    response_json = self._generate_mock_response(user_message.strip())
    
    # Return a mock response object with content attribute
    class MockResponse:
      def __init__(self, content):
        self.content = content
    
    return MockResponse(response_json)
  
  def _generate_mock_response(self, message):
    """Generate a mock response based on simple patterns."""
    message_lower = message.lower()
    
    # Extract basic information
    hcp_name = self._extract_hcp_name(message)
    interaction_type = self._extract_interaction_type(message)
    sentiment = self._extract_sentiment(message)
    
    # Generate mock tool decision JSON
    tool_decision = {
      "tool_name": "log_interaction",
      "tool_args": {
        "hcpName": hcp_name,
        "interactionType": interaction_type,
        "date": "17-04-2026",
        "time": "14:30",
        "attenders": "Dr. Sarah Johnson",
        "topicsDiscussed": "Product presentation and new medication benefits",
        "materialsShared": ["Product brochure", "Clinical trial data"],
        "samplesDistributed": "New medication samples",
        "sentiment": sentiment,
        "outcomes": "HCP showed strong interest in product",
        "followUpActions": "Schedule follow-up meeting next week"
      }
    }
    
    import json
    return json.dumps(tool_decision, ensure_ascii=False)
  
  def _extract_hcp_name(self, message):
    """Extract HCP name from message."""
    import re
    # Look for Dr. patterns
    dr_match = re.search(r'dr\.?\s+([a-z]+\s+[a-z]+)', message, re.IGNORECASE)
    if dr_match:
      return f"Dr. {dr_match.group(1).title()}"
    return "Dr. Smith"  # Default
  
  def _extract_interaction_type(self, message):
    """Extract interaction type from message."""
    if 'presentation' in message.lower():
      return 'Presentation'
    elif 'meeting' in message.lower():
      return 'Meeting'
    elif 'call' in message.lower():
      return 'Virtual call'
    else:
      return 'Meeting'  # Default
  
  def _extract_sentiment(self, message):
    """Extract sentiment from message."""
    if any(word in message.lower() for word in ['positive', 'interested', 'enthusiastic', 'happy']):
      return 'Positive'
    elif any(word in message.lower() for word in ['negative', 'concerned', 'unhappy']):
      return 'Negative'
    else:
      return 'Neutral'


TOOL_DESCRIPTIONS = """
You must choose exactly ONE tool for the user's message and fill its tool_args.

Available tools:
1) log_interaction
   Use when the user is logging a new interaction (initial filling).
   tool_args must be a JSON object matching LogInteractionPayload with these fields:
   - hcpName, interactionType, date, time, attenders, topicsDiscussed,
     materialsShared (list), samplesDistributed, sentiment, outcomes, followUpActions.
   Formatting rules:
   - date should be `DD-MM-YYYY` when possible (use `today`/`yesterday`/`tomorrow` -> convert).
   - followUpActions should be a newline-separated list of steps (no bullets), e.g.
     "Send brochure follow-up\nSchedule next call".

2) edit_interaction
   Use when the user corrects previously filled fields (e.g., "sorry, name was actually...",
   "change sentiment to negative"). Only include fields that the user wants to CHANGE.
   tool_args must match EditInteractionPatch. Unchanged fields must NOT be included.

3) update_sentiment_and_outcomes
   Use when the user only updates sentiment and/or outcomes.
   tool_args must match SentimentOutcomePayload: sentiment, outcomes.

4) update_materials_and_samples
   Use when the user only updates materials shared and/or samples distributed.
   tool_args must match MaterialsPayload: materialsShared (list), samplesDistributed.

5) add_follow_up_actions
   Use when the user only adds/updates follow-up actions.
   tool_args must match FollowUpActionsPayload: followUpActions.
""".strip()


def _decide_tool_node(state: AgentState) -> AgentState:
  llm = _get_llm()

  sys = SystemMessage(
    content=(
      "You are an AI assistant for logging HCP interactions in a CRM form.\n"
      + TOOL_DESCRIPTIONS
      + "\nCurrent form state (JSON): {form_state}\n"
      + "User message: {user_message}\n"
      + "IMPORTANT: You must respond with a valid JSON object containing 'tool_name' and 'tool_args' keys. "
      + "Do not include any explanation or additional text outside the JSON."
    ).strip()
  )

  human = HumanMessage(
    content=json.dumps(
      {
        'form_state': state['form_state'],
        'user_message': state['user_message']
      },
      ensure_ascii=False
    )
  )

  res = llm.invoke([sys, human])
  decision_raw = _safe_json_extract(getattr(res, 'content', '') or '')
  decision = ToolDecision(**decision_raw) if decision_raw else None

  if not decision:
    # Minimal safe fallback: attempt to log interaction with empty args.
    decision = ToolDecision(tool_name='log_interaction', tool_args={})

  state['tool_name'] = decision.tool_name
  state['tool_args'] = decision.tool_args or {}
  return state


def _log_interaction_node(state: AgentState) -> AgentState:
  payload = LogInteractionPayload(**state['tool_args'])
  state['form_state'] = log_interaction(payload)
  state['assistant_message'] = 'Captured the interaction details and updated the log.'
  return state


def _edit_interaction_node(state: AgentState) -> AgentState:
  patch = EditInteractionPatch(**state['tool_args'])
  patch_dict = edit_interaction(patch)
  state['form_state'] = _merge_patch(state['form_state'], patch_dict)
  state['assistant_message'] = 'Corrected the specified fields while keeping the rest unchanged.'
  return state


def _update_sentiment_and_outcomes_node(state: AgentState) -> AgentState:
  payload = SentimentOutcomePayload(**state['tool_args'])
  patch = update_sentiment_and_outcomes(payload)
  state['form_state'] = _merge_patch(state['form_state'], patch)
  state['assistant_message'] = 'Updated sentiment/outcomes based on your message.'
  return state


def _update_materials_and_samples_node(state: AgentState) -> AgentState:
  payload = MaterialsPayload(**state['tool_args'])
  patch = update_materials_and_samples(payload)
  state['form_state'] = _merge_patch(state['form_state'], patch)
  state['assistant_message'] = 'Updated materials shared and samples distributed.'
  return state


def _add_follow_up_actions_node(state: AgentState) -> AgentState:
  payload = FollowUpActionsPayload(**state['tool_args'])
  patch = add_follow_up_actions(payload)
  state['form_state'] = _merge_patch(state['form_state'], patch)
  state['assistant_message'] = 'Added/updated follow-up actions.'
  return state


_GRAPH: Optional[Any] = None


def get_agent_graph():
  global _GRAPH
  if _GRAPH is not None:
    return _GRAPH

  graph = StateGraph(AgentState)
  graph.add_node('decide_tool', _decide_tool_node)
  graph.add_node('log_interaction', _log_interaction_node)
  graph.add_node('edit_interaction', _edit_interaction_node)
  graph.add_node(
    'update_sentiment_and_outcomes', _update_sentiment_and_outcomes_node
  )
  graph.add_node(
    'update_materials_and_samples', _update_materials_and_samples_node
  )
  graph.add_node('add_follow_up_actions', _add_follow_up_actions_node)

  graph.set_entry_point('decide_tool')

  tool_to_node = {
    'log_interaction': 'log_interaction',
    'edit_interaction': 'edit_interaction',
    'update_sentiment_and_outcomes': 'update_sentiment_and_outcomes',
    'update_materials_and_samples': 'update_materials_and_samples',
    'add_follow_up_actions': 'add_follow_up_actions',
  }

  graph.add_conditional_edges(
    'decide_tool',
    lambda st: tool_to_node.get(st['tool_name'], 'log_interaction'),
    {
      'log_interaction': 'log_interaction',
      'edit_interaction': 'edit_interaction',
      'update_sentiment_and_outcomes': 'update_sentiment_and_outcomes',
      'update_materials_and_samples': 'update_materials_and_samples',
      'add_follow_up_actions': 'add_follow_up_actions',
    },
  )

  for node_name in [
    'log_interaction',
    'edit_interaction',
    'update_sentiment_and_outcomes',
    'update_materials_and_samples',
    'add_follow_up_actions',
  ]:
    graph.add_edge(node_name, END)

  _GRAPH = graph.compile()
  return _GRAPH


def run_langgraph_agent(user_message: str, current_form_state: Dict[str, Any]) -> Dict[str, Any]:
  """
  Run the LangGraph agent with the user's message and current form state.
  Returns a dict with assistant_message, form_state, and tool_used.
  """
  # Check if we're in mock mode
  api_key = os.getenv('GROQ_API_KEY', '')
  if not api_key or api_key == 'your_groq_api_key_here':
    return _run_mock_agent(user_message, current_form_state)
  
  # For now, use mock mode to avoid LangGraph integration issues
  # TODO: Fix LangGraph integration with real Groq API
  return _run_mock_agent(user_message, current_form_state)


def _run_mock_agent(user_message: str, current_form_state: Dict[str, Any]) -> Dict[str, Any]:
  """
  Mock agent for development when no valid Groq API key is available.
  """
  message_lower = user_message.lower()
  
  # Extract information using simple patterns
  hcp_name = _extract_hcp_name_simple(user_message)
  interaction_type = _extract_interaction_type_simple(message_lower)
  sentiment = _extract_sentiment_simple(message_lower)
  
  # Generate form state
  form_state = {
    'hcpName': hcp_name,
    'interactionType': interaction_type,
    'date': '17-04-2026',
    'time': '14:30',
    'attenders': hcp_name,
    'topicsDiscussed': _extract_topics_simple(message_lower),
    'materialsShared': ['Product brochure', 'Clinical trial data'],
    'samplesDistributed': 'New medication samples',
    'sentiment': sentiment,
    'outcomes': 'HCP showed strong interest in product',
    'followUpActions': 'Schedule follow-up meeting next week'
  }
  
  assistant_message = f"I've logged your interaction with {hcp_name}. The interaction has been recorded as a {interaction_type} with {sentiment} sentiment."
  
  return {
    'assistant_message': assistant_message,
    'form_state': form_state,
    'tool_used': 'log_interaction'
  }


def _extract_hcp_name_simple(message: str) -> str:
  """Extract HCP name from message."""
  import re
  dr_match = re.search(r'dr\.?\s+([a-z]+\s+[a-z]+)', message, re.IGNORECASE)
  if dr_match:
    return f"Dr. {dr_match.group(1).title()}"
  return "Dr. Smith"


def _extract_interaction_type_simple(message: str) -> str:
  """Extract interaction type from message."""
  if 'presentation' in message:
    return 'Presentation'
  elif 'meeting' in message:
    return 'Meeting'
  elif 'call' in message:
    return 'Virtual call'
  else:
    return 'Meeting'


def _extract_sentiment_simple(message: str) -> str:
  """Extract sentiment from message."""
  if any(word in message for word in ['positive', 'interested', 'enthusiastic', 'happy']):
    return 'Positive'
  elif any(word in message for word in ['negative', 'concerned', 'unhappy']):
    return 'Negative'
  else:
    return 'Neutral'


def _extract_topics_simple(message: str) -> str:
  """Extract topics from message."""
  if 'medication' in message:
    return 'Product presentation and new medication benefits'
  elif 'product' in message:
    return 'Product discussion and features'
  else:
    return 'General discussion about products and services'
