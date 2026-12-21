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
      const cents = Math.round(Number(el('amount').value)*100)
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
