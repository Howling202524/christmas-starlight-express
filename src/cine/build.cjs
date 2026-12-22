const fs=require("fs"),esbuild=require("esbuild");
const app=esbuild.buildSync({entryPoints:['personal.js'],minify:true,bundle:true,platform:'browser',target:'es2020',write:false,format:'iife',charset:'utf8',legalComments:'eof'});
const src=app.outputFiles[0].text.replace(/<\/script/gi,'<\\/script');
const css=fs.readFileSync('card.css','utf8');
let doc=fs.readFileSync('card.html','utf8').replace('/*APP*/',()=>src).replace('/*STYLE*/',()=>css);
const license=fs.readFileSync('../node_modules/mediabunny/LICENSE','utf8')+'\n\ngifenc 1.0.3\n'+fs.readFileSync('../node_modules/gifenc/LICENSE.md','utf8');
doc=doc.replace('</body>',()=>'<script type="text/plain" id="license">Mediabunny 1.66.8 — Copyright (c) Vanilagy and contributors.\nThe original library is available at https://www.npmjs.com/package/mediabunny/v/1.66.8 and https://github.com/Vanilagy/mediabunny/tree/v1.66.8 .\n'+license+'</script></body>');
for(const [name,token] of [
 ['cine-cover.bin','PORTRAIT_COVER'],['wide-cover.bin','WIDE_COVER'],
 ['cine-planes.bin','PORTRAIT_PLANE'],['wide-planes.bin','WIDE_PLANE'],
 ['cine-pendant.mp4','PORTRAIT_FILM'],['wide-pendant.mp4','WIDE_FILM'],
 ['editor-gif.bin','GIFDATA'],['poster.jpg','IMGDATA'],['cinebase.mp4','MOVDATA'],['wide-editor.bin','WGIFDATA'],['wideposter.jpg','WIMGDATA'],['widebase.mp4','WMOVDATA']]){
 const text=fs.readFileSync(name).toString('base64');doc=doc.replace(token,()=>text);
}
fs.writeFileSync('../../index.html',doc);
console.log('脚本字节数',src.length,'页面总字节数',doc.length)
