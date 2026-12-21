function usdCents(text) {
  const parts = /^(-?)([0-9]*)(?:\.([0-9]{1,2}))?$/.exec(text)
  if (!parts || !(parts[2] || parts[3])) throw Error('Use dollars with at most two decimal places.')
  const amount = Number(parts[2] + (parts[3] || '').padEnd(2,'0'))
  if (!Number.isSafeInteger(amount) || amount < 1 || amount > 100000000)
    throw Error('Enter a nonzero amount up to $1,000,000.')
  return parts[1] ? -amount : amount
}
const el = id => document.getElementById(id)
const money = cents => (cents / 100).toLocaleString('en-US', {style:'currency',currency:'USD'})
let pending
async function request(body) {
  const response = await fetch('/entries', {
    method:body ? 'POST' : 'GET',
    headers:{Authorization:'Bearer ' + el('key').value,'Content-Type':'application/json'},
    body:JSON.stringify(body)
  })
  if (!response.ok) throw Error('Check the workspace key or entry and try again.')
  return response.json()
}
async function refresh() {
  const data = await request()
  el('team').textContent = data.workspace
  el('net').textContent = money(data.balance)
  el('rows').replaceChildren()
  for (const [ref, cents] of data.entries) {
    const row = document.createElement('li')
    const name = document.createElement('span')
    const value = document.createElement('b')
    name.textContent = ref
    value.textContent = money(cents)
    row.append(name,value)
    el('rows').append(row)
  }
  if (!data.entries.length) el('rows').textContent = 'No entries yet'
  el('login').hidden = true
  el('book').hidden = false
  el('ref').focus()
}
for (const id of ['login','entry']) el(id).onsubmit = async event => {
  event.preventDefault()
  const button = el(id).querySelector('button')
  button.disabled = true
  el('error').textContent = ''
  try {
    if (id === 'entry') {
      const reference = el('ref').value
      const cents = usdCents(el('amount').value)
      if (pending?.reference !== reference || pending.cents !== cents)
        pending = {reference,cents,key:crypto.randomUUID()}
      await request(pending)
    }
    await refresh()
    pending = undefined
    el('entry').reset()
  } catch (error) {
    el('error').textContent = error.message
  } finally {
    button.disabled = false
  }
}
el('exit').onclick = async () => {
  try {
    const result = await fetch('/logout',{method:'POST',headers:{Authorization:'Bearer ' + el('key').value}})
    if (!result.ok && result.status !== 401) throw Error()
    el('login').reset()
    location.reload()
  } catch {
    el('error').textContent = 'Sign out failed. Retry to revoke this key.'
  }
}
