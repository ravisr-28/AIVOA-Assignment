import { useEffect } from 'react'
import { useDispatch, useSelector } from 'react-redux'
import {
  addMessage,
  setConversationId,
  setLastToolUsed,
  setLoading
} from './store/chatSlice'
import { replaceFormState } from './store/formSlice'
import { sendChatMessage } from './api/client'
import LogInteractionForm from './components/LogInteractionForm'
import AIAssistantPanel from './components/AIAssistantPanel'
import './App.css'

export default function App() {
  const dispatch = useDispatch()

  const conversationId = useSelector((s) => s.chat.conversationId)
  const messages = useSelector((s) => s.chat.messages)
  const isLoading = useSelector((s) => s.chat.isLoading)
  const formState = useSelector((s) => s.form.formState)

  useEffect(() => {
    if (!conversationId) dispatch(setConversationId(crypto.randomUUID()))
  }, [conversationId, dispatch])

  async function handleSend(message) {
    dispatch(addMessage({ role: 'user', content: message }))
    dispatch(setLoading(true))

    try {
      const data = await sendChatMessage({ conversationId, message })

      if (data?.form_state) dispatch(replaceFormState(data.form_state))

      dispatch(
        addMessage({
          role: 'assistant',
          content: data?.assistant_message || 'Form updated.'
        })
      )

      if (data?.tool_used) dispatch(setLastToolUsed(data.tool_used))
    } catch (e) {
      dispatch(
        addMessage({
          role: 'assistant',
          content:
            e?.message ||
            'Something went wrong while calling the AI backend. Please ensure the backend is running and GROQ_API_KEY is set.'
        })
      )
    } finally {
      dispatch(setLoading(false))
    }
  }

  return (
    <div className="app-shell">
      <div className="split">
        <div className="left-col">
          <LogInteractionForm formState={formState} />
        </div>
        <div className="right-col">
          <AIAssistantPanel messages={messages} isLoading={isLoading} onSend={handleSend} />
        </div>
      </div>
    </div>
  )
}
