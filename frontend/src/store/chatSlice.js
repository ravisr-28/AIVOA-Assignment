import { createSlice } from '@reduxjs/toolkit'

const chatSlice = createSlice({
  name: 'chat',
  initialState: {
    conversationId: '',
    messages: [],
    isLoading: false,
    lastToolUsed: ''
  },
  reducers: {
    setConversationId(state, action) {
      state.conversationId = action.payload
    },
    addMessage(state, action) {
      state.messages.push(action.payload)
    },
    setLoading(state, action) {
      state.isLoading = action.payload
    },
    setLastToolUsed(state, action) {
      state.lastToolUsed = action.payload
    },
    resetChat(state) {
      state.conversationId = ''
      state.messages = []
      state.isLoading = false
      state.lastToolUsed = ''
    }
  }
})

export const { setConversationId, addMessage, setLoading, setLastToolUsed, resetChat } =
  chatSlice.actions
export default chatSlice.reducer

