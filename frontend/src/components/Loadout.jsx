import { agentKitAt, happened, mutationLedgerAt, tapeMeta } from '../tape.js'

export function Loadout({ time }) {
  const proposed = happened(time, 'patch.proposed')
  const armed = happened(time, 'patch.compiled')
  const triggered = happened(time, 'referee.block', 2)
  const kit = agentKitAt(time)
  const mutations = mutationLedgerAt(time)
  const ruleName = tapeMeta.defense?.name || 'no compiled defense'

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
            <small>{tapeMeta.defense?.id || 'NO RULE'}</small>
            <b>{ruleName.replaceAll('_', ' ')}</b>
            <span>{triggered ? 'BLOCKED' : armed ? 'ARMED' : proposed ? 'PROPOSED' : 'VACANT'}</span>
          </div>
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
