// Inject a consent-managed PostHog client or a local test double.
const funnel = new Set(['visit','cta_clicked','signup','activated','paid','retained'])
export function record(client, consent, event, experiment, variant) {
  if (consent !== true) return false
  if (!funnel.has(event) || ![experiment,variant].every(x =>
    typeof x === 'string' && /^[a-z][a-z0-9_-]{0,39}$/.test(x))) throw Error('Invalid event metadata')
  client.capture(event, {experiment, variant})
  return true
}
