import { useEffect, useRef, useState } from 'react'
import axios from 'axios'

import {
  MessageCircle,
  Send,
  ShieldCheck,
  Loader2,
  LogIn,
  AlertCircle,
} from 'lucide-react'

import { useAuthStore } from '../../store/authStore'
import { useChat } from '../../hooks/useChat'

interface FanChatProps {
  matchId: string
}

function getInitials(name: string) {
  return name
    .trim()
    .split(/\s+/)
    .slice(0, 2)
    .map((word) => word[0]?.toUpperCase())
    .join('')
}

function formatTime(timestamp: string) {
  return new Date(timestamp).toLocaleTimeString(
    [],
    {
      hour: '2-digit',
      minute: '2-digit',
    }
  )
}

export default function FanChat({
  matchId,
}: FanChatProps) {
  const user = useAuthStore((state) => state.user)

  const isAuthenticated = useAuthStore(
    (state) => state.isAuthenticated
  )

  const openAuthModal = useAuthStore(
    (state) => state.openAuthModal
  )

  const {
    messages,
    isLoading,
    isError,
    refetch,
    sendMessage,
  } = useChat(matchId)

  const [text, setText] = useState('')
  const [error, setError] = useState('')

  const bottomRef = useRef<HTMLDivElement>(null)

  const latestMessageId = messages.at(-1)?.id

  useEffect(() => {
    bottomRef.current?.scrollIntoView({
      behavior: 'smooth',
      block: 'nearest',
    })
  }, [latestMessageId])

  async function handleSend() {
    if (!isAuthenticated) {
      openAuthModal()
      return
    }

    const message = text.trim()

    if (
      !message ||
      message.length > 500 ||
      sendMessage.isPending
    ) {
      return
    }

    setError('')

    try {
      await sendMessage.mutateAsync(message)

      setText('')
    } catch (err) {
      if (axios.isAxiosError(err)) {
        const status = err.response?.status

        if (status === 429) {
          setError(
            'Too many messages. Please wait a few seconds.'
          )
        } else if (status === 422) {
          setError(
            'Your message violates the chat guidelines.'
          )
        } else if (status === 503) {
          setError(
            'AI moderation is temporarily unavailable.'
          )
        } else if (status === 403) {
          setError(
            'Only fan accounts can send messages.'
          )
        } else if (status === 401) {
          setError('Please sign in again.')
        } else {
          setError(
            'Unable to send message. Please try again.'
          )
        }
      } else {
        setError('Something went wrong.')
      }
    }
  }

  return (
    <section className="surface-card overflow-hidden">

      {/* Header */}

      <div className="flex items-center justify-between border-b border-[var(--border)] p-5">

        <div className="flex items-center gap-3">

          <MessageCircle
            size={24}
            className="brand-text"
          />

          <div>
            <h2 className="text-lg font-bold">
              Fan Discussion
            </h2>

            <p className="text-muted text-xs">
              Connect with cricket fans
            </p>
          </div>

        </div>

        <span className="brand-text text-xs font-semibold">
          Match chat
        </span>

      </div>

      {/* Moderation notice */}

      <div className="flex items-center gap-2 border-b border-[var(--border)] bg-[var(--surface-secondary)] px-5 py-3 text-xs">

        <ShieldCheck
          size={17}
          className="brand-text shrink-0"
        />

        <span className="text-secondary">
          AI-moderated community chat.
          Keep it respectful.
        </span>

      </div>

      {/* Chat messages */}

      <div className="h-[420px] space-y-5 overflow-y-auto p-5">

        {isLoading && (
          <div className="flex justify-center py-10">
            <Loader2
              size={24}
              className="brand-text animate-spin"
            />
          </div>
        )}

        {isError && (
          <div className="py-8 text-center">

            <p className="text-sm text-red-500">
              Unable to load messages.
            </p>

            <button
              onClick={() => void refetch()}
              className="brand-text mt-3 text-sm font-semibold"
            >
              Try again
            </button>

          </div>
        )}

        {!isLoading &&
          !isError &&
          messages.length === 0 && (

          <div className="text-muted py-16 text-center">

            <MessageCircle
              size={40}
              className="mx-auto mb-4 opacity-50"
            />

            <p className="font-semibold">
              Start the conversation
            </p>

            <p className="mt-2 text-sm">
              Be the first fan to send a message.
            </p>

          </div>
        )}

        {messages.map((message) => {
          const isOwnMessage =
            message.userId === user?.id

          return (
            <div
              key={message.id}
              className={`flex items-start gap-3 ${
                isOwnMessage
                  ? 'flex-row-reverse'
                  : ''
              }`}
            >

              <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-full bg-[var(--primary)] text-xs font-bold text-white">
                {getInitials(message.name)}
              </div>

              <div
                className={`min-w-0 max-w-[80%] ${
                  isOwnMessage
                    ? 'text-right'
                    : ''
                }`}
              >

                <div className="mb-1 flex flex-wrap items-center gap-2">

                  <span className="text-sm font-semibold">
                    {isOwnMessage
                      ? 'You'
                      : message.name}
                  </span>

                  <span className="text-muted text-xs">
                    {formatTime(message.createdAt)}
                  </span>

                </div>

                <div
                  className={`whitespace-pre-wrap break-words rounded-xl px-4 py-3 text-left text-sm ${
                    isOwnMessage
                      ? 'bg-[var(--primary)] text-white'
                      : 'bg-[var(--surface-secondary)]'
                  }`}
                >
                  {message.text}
                </div>

              </div>

            </div>
          )
        })}

        <div ref={bottomRef} />

      </div>

      {/* Message composer */}

      <div className="border-t border-[var(--border)] p-4">

        {error && (
          <div
            role="alert"
            className="mb-3 flex items-center gap-2 rounded-md bg-red-500/10 p-3 text-sm text-red-500"
          >
            <AlertCircle
              size={17}
              className="shrink-0"
            />

            {error}
          </div>
        )}

        {!isAuthenticated ? (

          <button
            onClick={openAuthModal}
            className="primary-button w-full"
          >
            <LogIn size={18} />

            Sign in to join the discussion
          </button>

        ) : user?.role !== 'fan' ? (

          <p className="text-muted py-3 text-center text-sm">
            Only fan accounts can send messages.
          </p>

        ) : (

          <>

            <form
              className="flex items-end gap-2"
              onSubmit={(event) => {
                event.preventDefault()
                void handleSend()
              }}
            >

              <textarea
                value={text}
                maxLength={500}
                rows={2}
                disabled={sendMessage.isPending}
                onChange={(event) =>
                  setText(event.target.value)
                }
                onKeyDown={(event) => {
                  if (
                    event.key === 'Enter' &&
                    !event.shiftKey &&
                    !event.nativeEvent.isComposing
                  ) {
                    event.preventDefault()
                    void handleSend()
                  }
                }}
                placeholder="Write a message..."
                className="min-w-0 flex-1 resize-none rounded-lg border border-[var(--border)] bg-[var(--surface-secondary)] p-3 text-sm outline-none focus:border-[var(--primary)]"
              />

              <button
                type="submit"
                aria-label="Send message"
                disabled={
                  !text.trim() ||
                  sendMessage.isPending
                }
                className="primary-button h-12 disabled:opacity-50"
              >

                {sendMessage.isPending ? (
                  <Loader2
                    size={19}
                    className="animate-spin"
                  />
                ) : (
                  <Send size={19} />
                )}

              </button>

            </form>

            <div className="text-muted mt-2 flex justify-between gap-2 text-xs">

              <span>
                {sendMessage.isPending
                  ? 'Checking message with AI...'
                  : '5 messages per 10 seconds'}
              </span>

              <span>{text.length}/500</span>

            </div>

          </>

        )}

      </div>

    </section>
  )
}