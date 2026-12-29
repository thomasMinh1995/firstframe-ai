const fs=require('node:fs'),os=require('node:os'),path=require('node:path'),{spawnSync}=require('node:child_process');
const root=path.resolve(__dirname,'..'),output=fs.mkdtempSync(path.join(os.tmpdir(),'firstframe-tests-'));
function run(args){
 const result=spawnSync(process.execPath,args,{cwd:root,stdio:'inherit',env:{...process.env,NODE_PATH:path.join(root,'node_modules')}});
 if(result.error)throw result.error;
 if(result.status!==0)throw Error(`Check failed (${result.status}): ${args[0]}`);
}
try{
 const tsc = path.join(path.dirname(require.resolve('typescript-native/package.json')), 'bin', 'tsc');
 run([
  tsc, '--ignoreConfig', '--rootDir', 'app', '--outDir', output,
  '--module', 'node16', '--moduleResolution', 'node16', '--target', 'es2020',
  '--lib', 'esnext,dom,dom.iterable', '--types', 'node', '--jsx', 'react-jsx',
  '--esModuleInterop', '--skipLibCheck', 'css.d.ts',
  'app/screenplayImport/review.ts', 'app/Workspace.tsx', 'app/datasetApi.ts', 'app/LandingPage.tsx', 'app/draftWorkflowState.ts', 'app/OnboardingTour.tsx',
 ]);
 for(const file of fs.readdirSync(path.join(root,'app')).filter(file=>file.endsWith('.css')))fs.copyFileSync(path.join(root,'app',file),path.join(output,file));
 const suites=fs.readdirSync(path.join(root,'tests')).filter(file=>file.endsWith('.cjs')&&!file.endsWith('.browser.cjs')&&!file.endsWith('browser-helpers.cjs')).sort();
 for(const suite of suites)run([path.join('tests',suite),output]);
 console.log(`${suites.length} frontend suites passed`);
}catch(error){console.error(error.message);process.exitCode=1}finally{fs.rmSync(output,{recursive:true,force:true})}
