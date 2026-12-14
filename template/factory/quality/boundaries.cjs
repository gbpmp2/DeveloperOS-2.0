module.exports = {
  forbidden: [
    {name:'cycles', severity:'error', from:{}, to:{circular:true}},
    {name:'client-cannot-import-server', severity:'error',
     from:{path:'(^|/)(client|frontend|ui)/'}, to:{path:'(^|/)(server|db|secrets)/'}},
    {name:'domain-is-independent', severity:'error',
     from:{path:'(^|/)domain/'}, to:{path:'(^|/)(ui|infra|routes|db)/'}}
  ],
  options:{doNotFollow:{path:'node_modules'}, exclude:{path:'(^|/)node_modules/'}}
}
