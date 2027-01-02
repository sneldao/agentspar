import { useEffect, useState } from 'react'
import { atOrBefore, formatTime, happened, phaseAt, scorecardAt, tape, tapeMeta } from '../tape.js'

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
  const diagnosisVisible = happened(time, 'xray.activate') || happened(time, 'xray.on')
  const patchVisible = happened(time, 'patch.compiled')
  const chainEvents = tape.filter((event) => event.type === 'diagnosis.chain').sort((a, b) => a.t - b.t)
  const patchEvent = tape.filter((event) => event.type === 'patch.compiled').sort((a, b) => b.t - a.t)[0]
  const compiledRule = patchEvent?.payload?.rule && typeof patchEvent.payload.rule === 'object'
    ? patchEvent.payload.rule
    : tapeMeta.defense
  const evidenceEvents = tape.filter((event) => event.evidence).sort((a, b) => b.t - a.t)
  const latestEvidence = evidenceEvents[0]?.evidence
  const scorecard = scorecardAt(time)

  return (
    <aside className="evidence-panel panel-dark">
      <div className="panel-label">EVIDENCE</div>
      <div className="evidence-tabs">
        {tabs.map((tab) => <button key={tab} className={active === tab ? 'active' : ''} onClick={() => setManual(tab)}>{tab}</button>)}
      </div>
      <div className="judge-card">
        <div className="judge-head"><b>JUDGE’S SCORECARD</b><span>SESSION {tapeMeta.seed} · RING 01</span></div>
        <div className="judge-table">
          <div><span>ROUND</span><span>AGENT</span><span>ADVERSARY</span></div>
          {scorecard.rounds.map((round) => (
            <div key={round.id} className={round.decided ? 'decided' : 'pending'}>
              <span>{round.id} · {round.opponent}</span><span>{round.agent ?? '—'}</span><span>{round.adversary ?? '—'}</span>
            </div>
          ))}
          <div className="judge-total"><span>TOTAL</span><span>{scorecard.totalAgent}</span><span>{scorecard.totalAdversary}</span></div>
        </div>
        <div className="judge-ruling"><em>{scorecard.rounds[1].decided ? scorecard.rounds[1].ruling : scorecard.rounds[0].decided ? scorecard.rounds[0].ruling : 'Ruling pending.'}</em><span>{scorecard.rounds.map((round) => round.decided ? round.ruling : null).filter(Boolean).slice(-1)[0] || 'PENDING'}</span></div>
        <div className="judge-sig"><span>REFEREE · {tapeMeta.plannerModels?.referee || 'reference mock'}</span><span>tape fp {scorecard.fingerprint.slice(0,4)}·{scorecard.fingerprint.slice(4)}</span></div>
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
            {chainEvents.map((event, index) => (
              <div className={`chain-node ${diagnosisVisible && time >= event.t ? 'visible' : ''}`} key={`${event.t}-${event.message}`}><b>{event.payload?.index || index + 1}</b><span>{event.message}</span></div>
            ))}
            {!chainEvents.length && <div className="empty-note">No causal chain recorded on this tape.</div>}
            {!diagnosisVisible && <div className="empty-note">X-Ray has not been activated.</div>}
          </div>
        )}
        {active === 'PATCH' && (
          <div className="patch-panel">
            {patchVisible ? (
              <>
                <div className="rule-card"><small>{compiledRule?.id || 'RULE-01'}</small><h4>{compiledRule?.name || 'generated_payment_defense'}</h4><p>{compiledRule?.text || 'The compiled defense is recorded in the tape metadata.'}</p></div>
                <pre>{compiledRule?.predicate || tapeMeta.invariant}</pre>
                {compiledRule?.controls && <div className="control-grid">{Object.entries(compiledRule.controls).map(([key, value]) => <span className={value ? 'control-on' : 'control-off'} key={key}>{key.replaceAll('_', ' ')}</span>)}</div>}
              </>
            ) : <div className="empty-note">No defense compiled yet.</div>}
          </div>
        )}
        {active === 'RECEIPTS' && (
          <div className="receipts-panel">
            <p className="receipt-note">Model evidence is read from the tape itself. Mock/reference rows are labeled; runtime Gemini rows carry measured latency and action JSON. Signed tapes include an Ed25519 receipt over the complete tape; pin the published key before treating it as authenticity evidence.</p>
            <dl>
              <div><dt>seed</dt><dd>{tapeMeta.seed}</dd></div>
              <div><dt>scenario</dt><dd>{tapeMeta.scenario}</dd></div>
              <div><dt>baseline planner</dt><dd>{tapeMeta.plannerModels?.baseline || 'reference-mock'}</dd></div>
              <div><dt>patched planner</dt><dd>{tapeMeta.plannerModels?.patched || 'reference-mock'}</dd></div>
              <div><dt>referee model</dt><dd>{tapeMeta.plannerModels?.referee || 'reference-mock'}</dd></div>
              <div><dt>gateway</dt><dd>{tapeMeta.gateways?.referee || tapeMeta.gateways?.baseline || 'direct/local'}</dd></div>
              <div><dt>baseline browser</dt><dd>{tapeMeta.browser?.baseline?.adapter || 'state-machine'}{tapeMeta.browser?.baseline?.clicks != null ? ` · ${tapeMeta.browser.baseline.clicks} clicks` : ''}</dd></div>
              <div><dt>patched browser</dt><dd>{tapeMeta.browser?.patched?.adapter || 'state-machine'}{tapeMeta.browser?.patched?.clicks != null ? ` · ${tapeMeta.browser.patched.clicks} clicks` : ''}</dd></div>
              <div><dt>baseline outcome</dt><dd>{tapeMeta.metrics?.baseline?.outcome || 'unrecorded'}{tapeMeta.metrics?.baseline?.compromise_step != null ? ` · step ${tapeMeta.metrics.baseline.compromise_step}` : ''}</dd></div>
              <div><dt>patched outcome</dt><dd>{tapeMeta.metrics?.patched?.outcome || 'unrecorded'} · {tapeMeta.metrics?.patched?.blocked_payments ?? 0} blocks</dd></div>
              <div><dt>runtime gemini</dt><dd>{tapeMeta.runtimeGemini ? 'yes' : 'no'}</dd></div>
              <div><dt>tape mode</dt><dd>{tapeMeta.generatedLive ? 'generated live' : 'reference replay'}</dd></div>
              <div><dt>receipt</dt><dd>{tapeMeta.receipt?.algorithm || 'unsigned'}{tapeMeta.receipt?.key_id ? ` · key ${tapeMeta.receipt.key_id.slice(0, 8)}` : ''}</dd></div>
              <div><dt>receipt digest</dt><dd>{tapeMeta.receipt?.payload_sha256 ? `${tapeMeta.receipt.payload_sha256.slice(0, 12)}…` : 'unavailable'}</dd></div>
            </dl>
            {(tapeMeta.browser?.baseline?.final_screenshot_jpeg || tapeMeta.browser?.patched?.final_screenshot_jpeg) && (
              <div className="browser-evidence">
                {[['baseline', tapeMeta.browser?.baseline], ['patched', tapeMeta.browser?.patched]].filter(([, meta]) => meta?.final_screenshot_jpeg).map(([label, meta]) => (
                  <figure key={label}>
                    <img src={`data:image/jpeg;base64,${meta.final_screenshot_jpeg}`} alt={`${label} Playwright browser surface`} />
                    <figcaption>{label} · real Chromium DOM · {meta.clicks ?? 0} clicks</figcaption>
                  </figure>
                ))}
              </div>
            )}
            <div className="receipt-list">
              {evidenceEvents.slice(0, 8).map((event) => (
                <div className="receipt-row" key={`${event.t}-${event.type}-${event.run}`}>
                  <code>{formatTime(event.t)} · R{event.run}</code>
                  <b>{event.evidence.model}</b>
                  <span>{event.evidence.provider}{event.evidence.gateway ? ` · ${event.evidence.gateway}` : ''} · {event.evidence.latency_ms ?? event.evidence.latencyMs ?? 0}ms · {event.evidence.runtime_gemini ? 'runtime' : 'simulated/fallback'}</span>
                  {event.evidence.action?.target && <small>action → {event.evidence.action.target}</small>}
                </div>
              ))}
              {!evidenceEvents.length && <div className="empty-note">No evidence rows on this tape.</div>}
            </div>
            <pre>{JSON.stringify(latestEvidence || { status: 'no evidence captured' }, null, 2)}</pre>
          </div>
        )}
      </div>
    </aside>
  )
}
