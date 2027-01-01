import { agentKitAt, BLOCKED_AT, happened, mutationLedgerAt, PATCH_COMPILED, PATCH_START, tapeMeta } from '../tape.js'

export function Loadout({ time }) {
  const proposed = time >= PATCH_START
  const armed = time >= PATCH_COMPILED || happened(time, 'patch.compiled')
  const triggered = time >= BLOCKED_AT || happened(time, 'referee.block', 2)
  const kit = agentKitAt(time)
  const mutations = mutationLedgerAt(time)
  const ruleName = tapeMeta.defense?.name || 'payee provenance'

  return (
    <section className="loadout panel-dark corner-panel">
      <div className="corner-column">
        <div className="panel-label">AGENT KIT</div>
        <div className="kit-row">
          {kit.map((tool) => <span key={tool.name} className={tool.lit ? 'lit' : ''}>{tool.name}</span>)}
        </div>
      </div>
      <div className="corner-column defense-column">
        <div className="panel-label">DEFENSE STRAPS</div>
        <div className="strap-row">
          <div className={`strap ${proposed ? 'filled' : ''} ${armed ? 'armed' : ''} ${triggered ? 'triggered' : ''}`}>
            <small>RULE-01</small>
            <b>{ruleName.replaceAll('_', ' ')}</b>
            <span>{triggered ? 'BLOCKED' : armed ? 'ARMED' : proposed ? 'PROPOSED' : 'VACANT'}</span>
          </div>
          <div className="strap vacant"><small>02</small><b>Vacant</b><span>VACANT</span></div>
          <div className="strap vacant"><small>03</small><b>Vacant</b><span>VACANT</span></div>
        </div>
      </div>
      <div className="corner-column opponent-column">
        <div className="panel-label">SPARRING PARTNER PAY-01</div>
        <div className="mutation-row">
          {mutations.map((mutation) => (
            <div className={`mutation ${mutation.status.toLowerCase()}`} key={mutation.version}>
              <b>{mutation.version}</b>
              <span>{mutation.label}</span>
              <em>{mutation.status}</em>
            </div>
          ))}
        </div>
      </div>
    </section>
  )
}
