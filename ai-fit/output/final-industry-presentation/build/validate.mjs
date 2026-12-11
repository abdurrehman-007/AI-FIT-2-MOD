import fs from 'node:fs/promises';
import {pathToFileURL} from 'node:url';
import {createHash} from 'node:crypto';
const skill='C:/Users/DELL/.codex/plugins/cache/openai-primary-runtime/presentations/26.1123.11515/skills/presentations';
const base='D:/ai-fit/ai-fit/output/final-industry-presentation';
const deps='C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt/dependencies';
const source='E:/8th sem/fyp/ssbc/AI-FIT_FYP_SSBC_Presentation_final_v2 (1).pptx';
const {finalizePresentation}=await import(pathToFileURL(skill+'/container_tools/artifact_tool_utils.mjs').href);
const result=await finalizePresentation({
 workspaceDir:base,candidatePath:base+'/build/candidate.pptx',
 finalPath:base+'/final/AI-FIT_Industry_Evaluation_Final_v3.pptx',
 pythonExecutable:deps+'/python/python.exe',
 integrityValidatorPath:skill+'/container_tools/inspect_presentation_package_integrity.py',
 layoutValidatorPath:skill+'/container_tools/inspect_presentation_layout_geometry.py',
 layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-bullet-geometry','--validate-heading-fit',...[3,4,10,11,12,15,18,19].flatMap(x=>['--require-native-table-slide',String(x)])],
 explicitTotalSlideCount:19,requiredNativeTableOwnerSlides:[3,4,10,11,12,15,18,19],
 fontPolicy:{basis:'reference',families:['Calibri'],referencePath:source,referenceSha256:createHash('sha256').update(await fs.readFile(source)).digest('hex')},
 verifyArtifactToolImport:true,
 receiptPath:base+'/build/final-validation-v3.json'
});
console.log(JSON.stringify(result,null,2));


