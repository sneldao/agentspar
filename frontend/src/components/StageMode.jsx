import { forwardRef } from 'react'
import { tapeMeta } from '../tape.js'

const StageMode = forwardRef(function StageMode({ liveStatus, onRunLive, onInspect, onReplay, onBeat, onLoad }, ref) {
  const trigger = (name) => () => {
    ref.current?.contentWindow?.AgentSparStage?.[name]?.()
    onBeat?.(name)
  }
  return (
    <section className="stage-mode">
      <iframe ref={ref} className="stage-frame" src="/stage.html" title="AgentSpar cinematic match stage" onLoad={onLoad} />
      <div className="stage-command">
        <div className="stage-id">
          <b>AGENTSPAR</b>
          <span>GYMNASIUM · RING 01 · SEED {tapeMeta.seed} · CINEMATIC TAPE REPLAY</span>
        </div>
        <div className="stage-actions">
          <button className="bell-button" onClick={onRunLive}>RING THE BELL <kbd>L</kbd></button>
          <button onClick={onReplay}>REPLAY ROUND <kbd>R</kbd></button>
          <button className="inspect-button" onClick={onInspect}>THE BENCH <kbd>I</kbd></button>
          <a className="evidence-link" href="/evaluation.html">EVIDENCE MATRIX</a>
        </div>
        <div className={`stage-status ${liveStatus.startsWith('generating') ? 'generating' : ''}`}>{liveStatus}</div>
      </div>
    </section>
  )
})

export default StageMode
