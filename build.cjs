const esbuild = require('esbuild')
const fs = require('node:fs')
const path = require('node:path')
esbuild.build({
 entryPoints:['./frontend/main.tsx'], bundle:true, minify:true, outfile:'public/app.js',
 write:false, define:{'process.env.NODE_ENV':'"production"'},
 plugins:[{name:'project-files',setup(build){
   build.onResolve({filter:/.*/},args=>({
     path:require.resolve(args.path,{paths:[args.importer?path.dirname(args.importer):__dirname]}),
     namespace:'project'
   }))
   build.onLoad({filter:/.*/,namespace:'project'},args=>({
     contents:fs.readFileSync(args.path,'utf8'),loader:path.extname(args.path).slice(1)
   }))
 }}]
}).then(result=>{for(const file of result.outputFiles)fs.writeFileSync(file.path,file.contents)})
.catch(()=>process.exitCode=1)
