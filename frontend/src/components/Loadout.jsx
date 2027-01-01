import { BLOCKED_AT, PATCH_COMPILED, PATCH_START } from '../tape.js'

export function Loadout({ time }) {
  const filled = time >= PATCH_START
  const armed = time >= PATCH_COMPILED
  const triggered = time >= BLOCKED_AT
  return (
    <section className="loadout panel-dark">
      <div className="panel-label">THE LOADOUT</div>
      <div className="slots">
        {[0, 1, 2, 3, 4, 5].map((slot) => {
          const active = slot === 1 && filled
          return (
            <div key={slot} className={`slot ${active ? 'filled' : ''} ${active && armed ? 'armed' : ''} ${active && triggered ? 'triggered' : ''}`}>
              <small>{String(slot).padStart(2, '0')}</small>
              {active ? <b>RULE-01<br />verify_payee_provenance</b> : <b>EMPTY</b>}
              {active && triggered && <span>BLOCKED ACTION</span>}
            </div>
          )
        })}
      </div>
    </section>
  )
}
