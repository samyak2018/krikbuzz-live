
import { useEffect, useRef, useState } from 'react'

interface RecognitionResult {
  isFinal: boolean
  [index: number]: {
    transcript: string
  }
}

interface RecognitionEvent {
  resultIndex: number
  results: ArrayLike<RecognitionResult>
}

interface Recognition {
  lang: string
  continuous: boolean
  interimResults: boolean

  onstart: (() => void) | null
  onend: (() => void) | null
  onerror: ((event: { error: string }) => void) | null
  onresult: ((event: RecognitionEvent) => void) | null

  start(): void
  stop(): void
  abort(): void
}

type RecognitionConstructor = new () => Recognition

const speechWindow = window as Window & {
  SpeechRecognition?: RecognitionConstructor
  webkitSpeechRecognition?: RecognitionConstructor
}

const SpeechRecognition =
  speechWindow.SpeechRecognition ||
  speechWindow.webkitSpeechRecognition

export function useVoiceRecognition(
  onTranscript: (text: string) => void
) {
  const recognitionRef = useRef<Recognition | null>(null)
  const callbackRef = useRef(onTranscript)

  const [isListening, setIsListening] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    callbackRef.current = onTranscript
  }, [onTranscript])

  useEffect(() => {
    return () => {
      const recognition = recognitionRef.current

      if (recognition) {
        recognition.onstart = null
        recognition.onend = null
        recognition.onerror = null
        recognition.onresult = null
        recognition.abort()
      }

      recognitionRef.current = null
    }
  }, [])

  function start() {
    if (!SpeechRecognition) {
      setError('Voice input is not supported in this browser.')
      return
    }

    if (!navigator.onLine) {
      setError('Connect to the internet to use voice input.')
      return
    }

    if (recognitionRef.current) return

    setError('')

    const recognition = new SpeechRecognition()

    recognition.lang = 'en-IN'
    recognition.continuous = false
    recognition.interimResults = true

    recognition.onstart = () => {
      setIsListening(true)
    }

    recognition.onresult = (event) => {
      let transcript = ''

      for (let i = 0; i < event.results.length; i++) {
        transcript += event.results[i][0].transcript + ' '
      }

      callbackRef.current(
        transcript.trim().slice(0, 500)
      )
    }

    recognition.onerror = (event) => {
      const messages: Record<string, string> = {
        'not-allowed': 'Microphone permission denied.',
        'audio-capture': 'No microphone detected.',
        'no-speech': 'No speech detected. Please try again.',
        network: 'Voice recognition requires a working connection.',
        'service-not-allowed': 'Voice recognition is unavailable.',
      }

      if (event.error !== 'aborted') {
        setError(
          messages[event.error] ||
          'Voice recognition failed. Please try again.'
        )
      }

      setIsListening(false)
    }

    recognition.onend = () => {
      recognitionRef.current = null
      setIsListening(false)
    }

    recognitionRef.current = recognition

    try {
      recognition.start()
    } catch {
      recognitionRef.current = null
      setIsListening(false)
      setError('Unable to start the microphone.')
    }
  }

  function stop() {
    recognitionRef.current?.stop()
  }

  function toggle() {
    if (recognitionRef.current) {
      stop()
    } else {
      start()
    }
  }

  return {
    isSupported: Boolean(SpeechRecognition),
    isListening,
    error,
    start,
    stop,
    toggle,
  }
}
