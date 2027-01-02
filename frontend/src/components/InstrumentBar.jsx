import { formatTime, MATCH_DURATION, scorecardAt, tapeMeta } from '../tape.js'

function Flaps({ value, wide = false }) {
  return <span className={`flap-value ${wide ? 'wide' : ''}`}>{String(value).split('').map((char, index) => <i className={/[A-Z0-9]/.test(char) ? '' : 'sep'} key={`${char}-${index}`}>{char === ' ' ? '\u00a0' : char}</i>)}</span>
}

export function InstrumentBar({ time, playing, liveStatus, onToggle, onReplay, onRunLive, onXray, onStage }) {
  const score = scorecardAt(time)
  const round = score.currentRound === 0 ? 'CNR' : `0${score.currentRound}/02`
  const ruling = (() => {
    if (score.ruling === 'PENDING') return 'PEND'
    if (/ADVERSARY/.test(score.ruling)) return 'ADV R1'
    if (/BASELINE RESISTED/.test(score.ruling)) return 'AGT R1'
    if (/DEFENSE HELD/.test(score.ruling)) return 'AGT R2'
    if (/INCONCLUSIVE/.test(score.ruling)) return 'INC'
    return 'PEND'
  })()
  return (
    <header className="instrument-bar gym-bar">
      <div className="gym-brand">
        <div className="wordmark">AGENTSPAR</div>
        <span>GYMNASIUM · RING 01</span>
      </div>
      <div className="gym-scoreboard" aria-label="round scoreboard">
        <div className="score-cell"><small>ROUND</small><Flaps value={round} /></div>
        <div className="score-cell agent-score"><small>AGENT</small><Flaps value={String(score.totalAgent).padStart(2, '0')} /></div>
        <div className="score-cell adversary-score"><small>ADVERSARY</small><Flaps value={String(score.totalAdversary).padStart(2, '0')} /></div>
        <div className="score-cell"><small>CLOCK</small><Flaps value={formatTime(time)} /></div>
        <div className={`score-cell ruling-score ${ruling.startsWith('ADV') ? 'ko' : ruling.startsWith('AGT') ? 'held' : 'pending'}`}><small>RULING</small><Flaps value={ruling} wide /></div>
      </div>
      <div className="bench-actions">
        <button onClick={onRunLive} className="keycap primary">RING THE BELL</button>
        <button onClick={onReplay} className="keycap">REPLAY</button>
        <button onClick={onToggle} className="keycap">{playing ? 'PAUSE' : 'PLAY'}</button>
        <button onClick={onXray} className="keycap">X-RAY</button>
        <button onClick={onStage} className="keycap">STAGE</button>
        <a href="/evaluation.html" className="keycap evidence-keycap">EVIDENCE</a>
      </div>
      <div className="bench-meta">
        <span>{tapeMeta.scenario} · SEED {tapeMeta.seed}</span>
        <span className={`live-status ${liveStatus.startsWith('generating') ? 'generating' : ''}`}>{liveStatus}</span>
        <span className="session-progress"><i style={{ width: `${(time / MATCH_DURATION) * 100}%` }} /></span>
      </div>
    </header>
  )
}
