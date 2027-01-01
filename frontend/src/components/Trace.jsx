import { MATCH_DURATION, tape } from '../tape.js'

const laneFor = (event) => {
  if (event.run === 2) return 2
  if (event.run === 1) return 1
  return 0
}

export function Trace({ time, onSeek }) {
  const visible = tape.filter((event) => event.t <= time)
  return (
    <section className="trace-panel panel-dark">
      <div className="trace-header"><span>THE TRACE</span><small>shared causal clock · click pin to scrub</small></div>
      <div className="trace-canvas">
        <div className="trace-lane lane-zero"><small>REFEREE</small></div>
        <div className="trace-lane lane-one"><small>RUN 1</small></div>
        <div className="trace-lane lane-two"><small>RUN 2</small></div>
        <div className="divergence-line" style={{ left: `${(21 / MATCH_DURATION) * 100}%` }}><em>divergence</em></div>
        {visible.map((event) => {
          const lane = laneFor(event)
          return (
            <button
              key={`${event.t}-${event.type}-${event.run}`}
              className={`trace-pin role-${event.role} lane-${lane}`}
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
