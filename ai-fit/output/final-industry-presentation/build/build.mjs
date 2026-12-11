import fs from 'node:fs/promises';
import {pathToFileURL} from 'node:url';
const deps='C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt/dependencies';
const {FileBlob,Presentation,PresentationFile}=await import(pathToFileURL(deps+'/node/node_modules/@oai/artifact-tool/dist/artifact_tool.mjs').href);
const edits=await import(pathToFileURL('D:/ai-fit/ai-fit/scripts/finalize_industry_deck.mjs').href);
const presentation=await PresentationFile.importPptx(await FileBlob.load('E:/8th sem/fyp/ssbc/AI-FIT_FYP_SSBC_Presentation_final_v2 (1).pptx'));
for(const name of ['batch1','batch2','batch3','evidence','appendix','finish']){
 console.log(name);await edits[name]({presentation});
}
const base='D:/ai-fit/ai-fit/output/final-industry-presentation/build';
await(await PresentationFile.exportPptx(presentation)).save(base+'/candidate.pptx');
console.log('exported candidate',presentation.slides.items.length);
for(let i=0;i<presentation.slides.items.length;i++){
 const blob=await presentation.export({slide:presentation.slides.getItem(i),format:'png',scale:1});
 await fs.writeFile(base+'/slide-'+(i+1)+'.png',new Uint8Array(await blob.arrayBuffer()));
}

