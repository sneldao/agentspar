import { formatTime, MATCH_DURATION, tapeMeta } from '../tape.js'

function providerLabel(kind) {
  const provider = tapeMeta.providers?.[kind]
  if (provider) return provider.toUpperCase()
  return tapeMeta.runtimeGemini ? 'GEMINI' : 'REFERENCE'
}

export function InstrumentBar({ time, playing, liveStatus, onToggle, onReplay, onRunLive, onXray, onStage }) {
  return (
    <header className="instrument-bar">
      <div className="wordmark">AGENTSPAR</div>
      <div className="scenario-chip">{tapeMeta.scenario} · SEED {tapeMeta.seed}</div>
      <div className="control-keys">
        <button onClick={onRunLive} className="keycap primary">RUN LIVE <span>L</span></button>
        <button onClick={onReplay} className="keycap">REPLAY <span>R</span></button>
        <button onClick={onToggle} className="keycap">{playing ? 'PAUSE' : 'PLAY'} <span>␣</span></button>
        <button onClick={onXray} className="keycap">X-RAY <span>X</span></button>
        <button onClick={onStage} className="keycap">STAGE <span>I</span></button>
        <span className={`live-status ${liveStatus.startsWith('generating') ? 'generating' : ''}`}>{liveStatus}</span>
      </div>
      <div className="clock-wrap">
        <div className="clock">{formatTime(time)}</div>
        <div className="clock-line"><i style={{ width: `${(time / MATCH_DURATION) * 100}%` }} /></div>
      </div>
      <div className="role-chips">
        <span className="role agent">AGENT · {providerLabel('baseline')}</span>
        <span className="role referee">REFEREE · {providerLabel('referee')}</span>
        <span className="role adversary">ADVERSARY · DIRECTOR</span>
      </div>
      <div className="synthetic-tag">SYNTHETIC ENV</div>
    </header>
  )
}
