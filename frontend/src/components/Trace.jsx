import { divergenceEvent, MATCH_DURATION, tape } from '../tape.js'

const laneFor = (event) => {
  if (event.run === 2) return 2
  if (event.run === 1) return 1
  return 0
}

function tapeDefenseLabel() {
  const event = divergenceEvent()
  const rule = event?.payload?.rule?.id || event?.payload?.rule
  return rule ? `patch ${String(rule).toLowerCase()}` : 'adaptation point'
}

export function Trace({ time, onSeek }) {
  return (
    <section className="trace-panel panel-dark">
      <div className="trace-header"><span>THE CLOCK</span><small>round tape · click pin to scrub</small></div>
      <div className="trace-canvas">
        <div className="trace-lane lane-zero"><small>REFEREE</small></div>
        <div className="trace-lane lane-one"><small>ROUND 1</small></div>
        <div className="trace-lane lane-two"><small>ROUND 2</small></div>
        {divergenceEvent() && (
          <div className="divergence-line" style={{ left: `${(divergenceEvent().t / MATCH_DURATION) * 100}%` }}><em>{tapeDefenseLabel()}</em></div>
        )}
        {tape.map((event) => {
          const lane = laneFor(event)
          return (
            <button
              key={`${event.t}-${event.type}-${event.run}`}
              className={`trace-pin role-${event.role} lane-${lane} ${event.t > time ? 'future' : ''}`}
              style={{ left: `${(event.t / MATCH_DURATION) * 100}%` }}
              title={event.message}
              onClick={() => onSeek(event.t)}
            >
              <i />
            </button>
          )
        })}
        <div className="now-line" style={{ left: `${(time / MATCH_DURATION) * 100}%` }} />
      </div>
    </section>
  )
}
