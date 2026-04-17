from typing import Any, Dict, List, Literal, Optional

from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
  conversation_id: str
  message: str


class ChatResponse(BaseModel):
  assistant_message: str
  form_state: Dict[str, Any]
  tool_used: str


class LogInteractionPayload(BaseModel):
  hcpName: str = ''
  interactionType: str = ''
  date: str = ''
  time: str = ''
  attenders: str = ''
  topicsDiscussed: str = ''
  materialsShared: List[str] = Field(default_factory=list)
  samplesDistributed: str = ''
  sentiment: str = ''
  outcomes: str = ''
  followUpActions: str = ''


class EditInteractionPatch(BaseModel):
  hcpName: Optional[str] = None
  interactionType: Optional[str] = None
  date: Optional[str] = None
  time: Optional[str] = None
  attenders: Optional[str] = None
  topicsDiscussed: Optional[str] = None
  materialsShared: Optional[List[str]] = None
  samplesDistributed: Optional[str] = None
  sentiment: Optional[str] = None
  outcomes: Optional[str] = None
  followUpActions: Optional[str] = None


class SentimentOutcomePayload(BaseModel):
  sentiment: Optional[str] = None
  outcomes: Optional[str] = None


class MaterialsPayload(BaseModel):
  materialsShared: Optional[List[str]] = None
  samplesDistributed: Optional[str] = None


class FollowUpActionsPayload(BaseModel):
  followUpActions: Optional[str] = None


ToolName = Literal[
  'log_interaction',
  'edit_interaction',
  'update_sentiment_and_outcomes',
  'update_materials_and_samples',
  'add_follow_up_actions'
]


class ToolDecision(BaseModel):
  tool_name: ToolName
  tool_args: Dict[str, Any] = Field(default_factory=dict)

