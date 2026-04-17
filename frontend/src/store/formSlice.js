import { createSlice } from '@reduxjs/toolkit'

const emptyFormState = {
  hcpName: '',
  interactionType: '',
  date: '',
  time: '',
  attenders: '',
  topicsDiscussed: '',
  materialsShared: [],
  samplesDistributed: '',
  sentiment: '',
  outcomes: '',
  followUpActions: ''
}

const formSlice = createSlice({
  name: 'form',
  initialState: {
    formState: emptyFormState
  },
  reducers: {
    replaceFormState(state, action) {
      state.formState = action.payload
    },
    patchFormState(state, action) {
      state.formState = { ...state.formState, ...action.payload }
    },
    resetFormState(state) {
      state.formState = emptyFormState
    }
  }
})

export const { replaceFormState, patchFormState, resetFormState } = formSlice.actions
export default formSlice.reducer

