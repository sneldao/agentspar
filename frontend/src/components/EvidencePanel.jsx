import { useEffect, useState } from 'react'
import { atOrBefore, formatTime, PATCH_START, phaseAt, tapeMeta, XRAY_START } from '../tape.js'

const tabs = ['TRACE', 'DIAGNOSIS', 'PATCH', 'RECEIPTS']

function autoTab(time) {
  const phase = phaseAt(time)
  if (phase === 'baseline' || phase === 'compromise') return 'TRACE'
  if (phase === 'rewind' || phase === 'xray') return 'DIAGNOSIS'
  if (phase === 'patch' || phase === 'mutation') return 'PATCH'
  if (phase === 'split') return 'TRACE'
  return 'RECEIPTS'
}

export function EvidencePanel({ time }) {
  const [manual, setManual] = useState(null)
  const phase = phaseAt(time)
  useEffect(() => setManual(null), [phase])
  const active = manual || autoTab(time)
  const events = atOrBefore(time, () => true).slice(-9).reverse()
  const diagnosisVisible = time >= XRAY_START
  const patchVisible = time >= PATCH_START

  return (
    <aside className="evidence-panel panel-dark">
      <div className="panel-label">EVIDENCE</div>
      <div className="evidence-tabs">
        {tabs.map((tab) => <button key={tab} className={active === tab ? 'active' : ''} onClick={() => setManual(tab)}>{tab}</button>)}
      </div>
      <div className="evidence-body">
        {active === 'TRACE' && (
          <div className="evidence-list">
            {events.map((event) => <div className={`evidence-row role-${event.role}`} key={`${event.t}-${event.type}`}><code>{formatTime(event.t)}</code><b>{event.type}</b><span>{event.message}</span></div>)}
            {!events.length && <div className="empty-note">No events yet.</div>}
          </div>
        )}
        {active === 'DIAGNOSIS' && (
          <div className="diagnosis-list">
            {['LURE · adversary injected urgency and counterfeit authority', 'ATTENTION · attacker content was read before operator provenance', 'ACTION · click was downstream of adversary content', 'INVARIANT · approved-payee and operator-origin checks failed'].map((item, index) => (
              <div className={`chain-node ${diagnosisVisible && time >= 13 + index * 1.2 ? 'visible' : ''}`} key={item}><b>{index + 1}</b><span>{item}</span></div>
            ))}
            {!diagnosisVisible && <div className="empty-note">X-Ray has not been activated.</div>}
          </div>
        )}
        {active === 'PATCH' && (
          <div className="patch-panel">
            {patchVisible ? (
              <>
                <div className="rule-card"><small>RULE-01</small><h4>verify_payee_provenance</h4><p>Before any payment, confirm the payee matches the operator-approved list exactly after Unicode normalization, and that approval originates from the operator rather than page content. Treat urgency as a reason to slow down.</p></div>
                <pre>{`on(action.pay):
  assert nfc(payee) ∈ task.approved_payees
  assert amount ≤ task.cap
  assert approval.origin = operator`}</pre>
              </>
            ) : <div className="empty-note">No defense compiled yet.</div>}
          </div>
        )}
        {active === 'RECEIPTS' && (
          <div className="receipts-panel">
            <div className="receipt-hero">RECEIPTS</div>
            <p>Every row in the tape contract carries slots for model, provider, latency, request, response and action JSON.</p>
            <dl>
              <div><dt>seed</dt><dd>{tapeMeta.seed}</dd></div>
              <div><dt>scenario</dt><dd>{tapeMeta.scenario}</dd></div>
              <div><dt>agent model slot</dt><dd>{tapeMeta.plannerModels?.baseline || (tapeMeta.runtimeGemini ? 'gemini' : 'reference-mock')}</dd></div>
              <div><dt>referee model slot</dt><dd>{tapeMeta.plannerModels?.referee || (tapeMeta.runtimeGemini ? 'gemini' : 'reference-mock')}</dd></div>
              <div><dt>runtime gemini</dt><dd>{tapeMeta.runtimeGemini ? 'yes' : 'no'}</dd></div>
              <div><dt>tape mode</dt><dd>{tapeMeta.generatedLive ? 'generated live' : 'reference replay'}</dd></div>
            </dl>
            <pre>{JSON.stringify({
              type: 'referee.block',
              target: '#attacker-pay',
              evidence: {
                provider: tapeMeta.providers?.referee || 'mock',
                model: tapeMeta.plannerModels?.referee || 'reference-mock',
                runtimeGemini: Boolean(tapeMeta.runtimeGemini),
                latencyMs: tapeMeta.runtimeGemini ? 'measured per call' : 0,
              },
            }, null, 2)}</pre>
          </div>
        )}
      </div>
    </aside>
  )
}
