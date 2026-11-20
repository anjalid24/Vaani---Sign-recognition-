// Explicit allowlist: never publish the inherited gesture photos, databases,
// training data, Python files or credentials to the static preview.
import {mkdir,rm,copyFile} from 'node:fs/promises';
import {fileURLToPath} from 'node:url';
const root=fileURLToPath(new URL('../',import.meta.url));
const files=['index.html','style.css','app.js','model.mjs','assets/mark.svg','assets/connection.webp'];
await rm(root+'dist',{recursive:true,force:true});
for(const file of files){const dst=root+'dist/'+file;await mkdir(dst.slice(0,dst.lastIndexOf('/')),{recursive:true});await copyFile(root+'public/'+file,dst);}
console.log(`Built ${files.length} allowlisted static files. No backend or training data included.`);
