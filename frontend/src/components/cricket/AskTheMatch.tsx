
import { useEffect, useRef, useState } from 'react'
import axios from 'axios'

import {
  Sparkles,
  Bot,
  Send,
  Loader2,
  LogIn,
  ArrowUpRight,
  ShieldCheck,
  Trash2,
  AlertCircle,
  Mic,
  MicOff,
} from 'lucide-react'

import { useAuthStore } from '../../store/authStore'
import { useAskMatch } from '../../hooks/useAI'
import { useVoiceRecognition } from '../../hooks/useVoiceRecognition'
import { useOnlineStatus } from '../../hooks/useOnlineStatus'

import type { AIConversation } from '../../types/ai'

interface AskTheMatchProps {
  matchId: string
}

const suggestedQuestions = [
  'What is the current match situation?',
  'Who is the highest run scorer?',
  'What is the current run rate?',
  'Who has taken the most wickets?',
  'How many boundaries have been scored?',
  'What is the current partnership?',
]

export default function AskTheMatch({
  matchId,
}: AskTheMatchProps) {
  const isAuthenticated = useAuthStore(
    (state) => state.isAuthenticated
  )

  const openAuthModal = useAuthStore(
    (state) => state.openAuthModal
  )

  const ask = useAskMatch(matchId)
  const isOnline = useOnlineStatus()

  const [question, setQuestion] = useState('')

  const [conversation, setConversation] =
    useState<AIConversation[]>([])

  const [pendingQuestion, setPendingQuestion] =
    useState('')

  const [error, setError] = useState('')

  const bottomRef = useRef<HTMLDivElement>(null)

  const voice = useVoiceRecognition(setQuestion)

  useEffect(() => {
    bottomRef.current?.scrollIntoView({
      behavior: 'smooth',
      block: 'nearest',
    })
  }, [conversation, pendingQuestion])

  async function handleAsk(value: string) {
    const cleaned = value.trim()

    if (
      !cleaned ||
      cleaned.length > 500 ||
      ask.isPending ||
      voice.isListening ||
      !isOnline
    ) {
      return
    }

    if (!isAuthenticated) {
      setQuestion(cleaned)
      openAuthModal()
      return
    }

    setError('')
    setQuestion('')
    setPendingQuestion(cleaned)

    try {
      const response = await ask.mutateAsync(cleaned)

      setConversation((previous) => [
        ...previous,
        {
          id: crypto.randomUUID(),
          question: cleaned,
          answer: response.answer,
          createdAt: new Date().toISOString(),
        },
      ])
    } catch (err) {
      setQuestion(cleaned)

      if (axios.isAxiosError(err)) {
        if (err.response?.status === 401) {
          setError('Please sign in again.')
        } else if (err.response?.status === 429) {
          setError(
            'Too many requests. Please try again shortly.'
          )
        } else {
          setError(
            'AI assistant is temporarily unavailable. Please try again.'
          )
        }
      } else {
        setError('Something went wrong.')
      }
    } finally {
      setPendingQuestion('')
    }
  }

  return (
    <section className="surface-card overflow-hidden">

      <div className="flex items-center justify-between border-b border-[var(--border)] p-5">

        <div className="flex items-center gap-3">

          <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-[var(--primary-soft)]">
            <Sparkles size={23} className="brand-text" />
          </div>

          <div>
            <h2 className="text-lg font-bold">
              Ask the Match
            </h2>

            <p className="text-muted text-xs">
              Your AI cricket assistant
            </p>
          </div>

        </div>

        {conversation.length > 0 && (
          <button
            type="button"
            aria-label="Clear conversation"
            title="Clear conversation"
            disabled={ask.isPending}
            onClick={() => {
              setConversation([])
              setError('')
            }}
            className="text-muted rounded-lg p-2 hover:bg-[var(--surface-secondary)]"
          >
            <Trash2 size={18} />
          </button>
        )}

      </div>

      <div className="flex items-center gap-2 border-b border-[var(--border)] bg-[var(--surface-secondary)] px-5 py-3">

        <ShieldCheck
          size={17}
          className="brand-text shrink-0"
        />

        <p className="text-secondary text-xs">
          Answers are based on recorded match statistics.
          AI-generated responses may contain errors.
        </p>

      </div>

      <div className="max-h-[500px] min-h-[320px] space-y-5 overflow-y-auto p-5">

        {conversation.length === 0 &&
          !pendingQuestion && (

          <div className="space-y-5">

            <div className="py-4 text-center">

              <Bot
                size={42}
                className="brand-text mx-auto mb-3"
              />

              <h3 className="text-xl font-bold">
                Your cricket intelligence assistant
              </h3>

              <p className="text-secondary mt-2 text-sm">
                Ask questions about batting, bowling,
                scores and match statistics.
              </p>

              {voice.isSupported && (
                <div className="brand-text mt-3 inline-flex items-center gap-2 rounded-full bg-[var(--primary-soft)] px-3 py-1.5 text-xs font-semibold">
                  <Mic size={14} />
                  Voice questions supported
                </div>
              )}

            </div>

            <div className="grid gap-2 sm:grid-cols-2">

              {suggestedQuestions.map((item) => (

                <button
                  key={item}
                  type="button"
                  disabled={
                    ask.isPending ||
                    voice.isListening ||
                    !isOnline
                  }
                  onClick={() => void handleAsk(item)}
                  className="flex items-center justify-between gap-3 rounded-lg border border-[var(--border)] bg-[var(--surface-secondary)] p-3 text-left text-sm transition hover:border-[var(--primary)] disabled:opacity-50"
                >

                  <span>{item}</span>

                  <ArrowUpRight
                    size={15}
                    className="brand-text shrink-0"
                  />

                </button>

              ))}

            </div>

          </div>

        )}

        {conversation.map((item) => (

          <div key={item.id} className="space-y-4">

            <div className="flex justify-end">

              <div className="max-w-[85%] rounded-xl bg-[var(--primary)] px-4 py-3 text-sm text-white">

                <p className="whitespace-pre-wrap break-words">
                  {item.question}
                </p>

              </div>

            </div>

            <div className="flex items-start gap-3">

              <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-full bg-[var(--primary-soft)]">
                <Bot size={20} className="brand-text" />
              </div>

              <div className="min-w-0 flex-1">

                <div className="mb-2 flex items-center gap-2">

                  <span className="text-sm font-bold">
                    Krikbuzz AI
                  </span>

                  <Sparkles
                    size={13}
                    className="brand-text"
                  />

                </div>

                <div className="rounded-xl bg-[var(--surface-secondary)] p-4 text-sm leading-relaxed">

                  <p className="whitespace-pre-wrap break-words">
                    {item.answer}
                  </p>

                </div>

                <p className="text-muted mt-2 text-xs">
                  AI response - Recorded match data
                </p>

              </div>

            </div>

          </div>

        ))}

        {pendingQuestion && (

          <div className="space-y-4">

            <div className="flex justify-end">

              <div className="max-w-[85%] rounded-xl bg-[var(--primary)] px-4 py-3 text-sm text-white">
                {pendingQuestion}
              </div>

            </div>

            <div className="flex items-center gap-3 rounded-xl bg-[var(--surface-secondary)] p-4">

              <Loader2
                size={20}
                className="brand-text animate-spin"
              />

              <div>

                <p className="text-sm font-semibold">
                  Analyzing match statistics...
                </p>

                <p className="text-muted mt-1 text-xs">
                  Preparing your answer
                </p>

              </div>

            </div>

          </div>

        )}

        <div ref={bottomRef} />

      </div>

      <div className="border-t border-[var(--border)] p-4">

        {(error || voice.error) && (

          <div
            role="alert"
            className="mb-3 flex items-center gap-2 rounded-lg bg-red-500/10 p-3 text-sm text-red-500"
          >
            <AlertCircle size={17} className="shrink-0" />
            {error || voice.error}
          </div>

        )}

        {voice.isListening && (

          <div
            role="status"
            className="mb-3 flex items-center gap-3 rounded-xl border border-red-500/20 bg-red-500/10 p-3"
          >

            <span className="h-3 w-3 animate-pulse rounded-full bg-red-500" />

            <div>
              <p className="text-sm font-semibold text-red-500">
                Listening...
              </p>

              <p className="text-muted text-xs">
                Speak your cricket question.
              </p>
            </div>

            <button
              type="button"
              onClick={voice.stop}
              className="ml-auto rounded-lg bg-red-500 px-3 py-2 text-xs font-bold text-white"
            >
              Stop
            </button>

          </div>

        )}

        {!isAuthenticated ? (

          <button
            type="button"
            onClick={openAuthModal}
            className="primary-button w-full"
          >
            <LogIn size={18} />
            Sign in to Ask the Match
          </button>

        ) : (

          <>

            <form
              className="flex items-end gap-2"
              onSubmit={(event) => {
                event.preventDefault()
                void handleAsk(question)
              }}
            >

              <textarea
                value={question}
                maxLength={500}
                rows={2}
                disabled={
                  ask.isPending ||
                  voice.isListening ||
                  !isOnline
                }
                onChange={(event) =>
                  setQuestion(event.target.value)
                }
                onKeyDown={(event) => {
                  if (
                    event.key === 'Enter' &&
                    !event.shiftKey &&
                    !event.nativeEvent.isComposing
                  ) {
                    event.preventDefault()
                    void handleAsk(question)
                  }
                }}
                placeholder={
                  voice.isListening
                    ? 'Listening to your voice...'
                    : 'Ask anything about this match...'
                }
                className="min-w-0 flex-1 resize-none rounded-xl border border-[var(--border)] bg-[var(--surface-secondary)] p-3 text-sm outline-none focus:border-[var(--primary)]"
              />

              {voice.isSupported && (

                <button
                  type="button"
                  title={
                    voice.isListening
                      ? 'Stop listening'
                      : 'Ask using your voice'
                  }
                  aria-label={
                    voice.isListening
                      ? 'Stop listening'
                      : 'Ask using your voice'
                  }
                  aria-pressed={voice.isListening}
                  disabled={ask.isPending || !isOnline}
                  onClick={voice.toggle}
                  className={`flex h-12 w-12 shrink-0 items-center justify-center rounded-xl border transition disabled:opacity-50 ${
                    voice.isListening
                      ? 'animate-pulse border-red-500 bg-red-500 text-white'
                      : 'border-[var(--border)] bg-[var(--surface-secondary)] brand-text hover:border-[var(--primary)]'
                  }`}
                >

                  {voice.isListening
                    ? <MicOff size={21} />
                    : <Mic size={21} />}

                </button>

              )}

              <button
                type="submit"
                aria-label="Ask the match"
                disabled={
                  !question.trim() ||
                  ask.isPending ||
                  voice.isListening ||
                  !isOnline
                }
                className="primary-button h-12 disabled:opacity-50"
              >

                {ask.isPending
                  ? <Loader2 size={19} className="animate-spin" />
                  : <Send size={19} />}

              </button>

            </form>

            <div className="text-muted mt-2 flex justify-between gap-2 text-xs">

              <span>
                {!isOnline
                  ? 'AI requires an internet connection'
                  : voice.isSupported
                    ? 'Type or speak your question'
                    : 'AI-powered cricket intelligence'}
              </span>

              <span>{question.length}/500</span>

            </div>

          </>

        )}

      </div>

    </section>
  )
}
