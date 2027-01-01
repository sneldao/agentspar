import { useCallback, useEffect, useRef, useState } from 'react'
import { MATCH_DURATION } from '../tape.js'

export function useTapePlayer() {
  const [time, setTime] = useState(MATCH_DURATION)
  const [playing, setPlaying] = useState(false)
  const frame = useRef(null)
  const last = useRef(null)

  useEffect(() => {
    if (!playing) return undefined
    const tick = (now) => {
      if (last.current == null) last.current = now
      const dt = (now - last.current) / 1000
      last.current = now
      setTime((current) => {
        const next = Math.min(MATCH_DURATION, current + dt)
        if (next >= MATCH_DURATION) setPlaying(false)
        return next
      })
      frame.current = requestAnimationFrame(tick)
    }
    frame.current = requestAnimationFrame(tick)
    return () => {
      if (frame.current) cancelAnimationFrame(frame.current)
      frame.current = null
      last.current = null
    }
  }, [playing])

  const play = useCallback(() => {
    setTime((current) => (current >= MATCH_DURATION ? 0 : current))
    setPlaying(true)
  }, [])
  const pause = useCallback(() => setPlaying(false), [])
  const replay = useCallback(() => {
    setTime(0)
    setPlaying(true)
  }, [])
  const toggle = useCallback(() => {
    if (playing) pause()
    else play()
  }, [playing, pause, play])
  const seek = useCallback((next) => {
    setPlaying(false)
    setTime(Math.max(0, Math.min(MATCH_DURATION, next)))
  }, [])

  return { time, playing, play, pause, replay, toggle, seek }
}
