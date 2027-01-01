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
          <span>{tapeMeta.scenario} · SEED {tapeMeta.seed}</span>
        </div>
        <div className="stage-actions">
          <button onClick={onRunLive}>RUN LIVE <kbd>L</kbd></button>
          <button onClick={onReplay}>REPLAY <kbd>R</kbd></button>
          <button onClick={trigger('burn')}>BURN <kbd>B</kbd></button>
          <button onClick={trigger('xray')}>X-RAY <kbd>X</kbd></button>
          <button onClick={trigger('fold')}>FOLD <kbd>F</kbd></button>
          <button onClick={trigger('held')}>HELD <kbd>H</kbd></button>
          <button className="inspect-button" onClick={onInspect}>INSPECT <kbd>I</kbd></button>
        </div>
        <div className={`stage-status ${liveStatus.startsWith('generating') ? 'generating' : ''}`}>{liveStatus}</div>
      </div>
    </section>
  )
})

export default StageMode
