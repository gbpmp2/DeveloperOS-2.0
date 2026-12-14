// Test selected CSF stories through the same visual and accessibility gate.
import {readFileSync} from 'node:fs'
const data=JSON.parse(readFileSync(process.argv[2],'utf8'))
const ids=Object.values(data.entries).filter(s=>s.type==='story').map(s=>s.id)
if(!ids.length) throw Error('No stories')
console.log(JSON.stringify(ids.map(id=>({id:'story-'+id.replace(/[^a-z0-9-]/g,'-'),path:'/iframe.html?id='+encodeURIComponent(id)+'&viewMode=story',visible:'#storybook-root > :first-child'})),null,2))
