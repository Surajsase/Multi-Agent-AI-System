import React from 'react';
import { CheckCircle, Code, FileText, Terminal, AlertCircle, Archive } from 'lucide-react';
import ReactMarkdown from 'react-markdown';
import JSZip from 'jszip';
import { saveAs } from 'file-saver';

function NodeOutput({ item }: { item: any }) {
  const output = item.output;
  if (!output) return null;

  if (typeof output === 'string') {
    return (
      <div className="bg-card/30 rounded-lg border border-white/10 p-5 shadow-sm space-y-4">
        <div className="flex items-center space-x-2 pb-3 border-b border-white/5">
          <CheckCircle className="w-5 h-5 text-green-400" />
          <span className="font-bold text-white/90">{item.node} Output</span>
        </div>
        <div className="prose prose-invert max-w-none text-sm text-white/80 leading-relaxed">
          <ReactMarkdown>{output}</ReactMarkdown>
        </div>
      </div>
    );
  }

  // Coder Agent has code + stdout output
  const code = output?.raw?.code;
  const stdout = output?.raw?.output;
  const sandboxPath = output?.raw?.sandbox_path;
  const attempts = output?.raw?.attempts;
  const report = output?.report;
  const pdf = output?.pdf_path || output?.raw?.pdf_path;
  const status = output?.raw?.status;

  return (
    <div className="bg-card/30 rounded-lg border border-white/10 p-5 shadow-sm space-y-4">
      <div className="flex items-center space-x-2 pb-3 border-b border-white/5">
        {status === 'failed' 
          ? <AlertCircle className="w-5 h-5 text-red-400" /> 
          : <CheckCircle className="w-5 h-5 text-green-400" />}
        <span className="font-bold text-white/90">{item.node} Output</span>
        {attempts && (
          <span className="ml-auto text-xs text-muted-foreground font-mono">
            Completed in {attempts} attempt{attempts > 1 ? 's' : ''}
          </span>
        )}
      </div>

      {/* Generated Code block */}
      {code && (
        <div>
          <div className="flex items-center space-x-2 mb-2 text-blue-400 text-xs font-mono uppercase tracking-wider">
            <Code className="w-3.5 h-3.5" />
            <span>Generated Code</span>
          </div>
          <pre className="p-4 bg-black/60 rounded-md border border-white/5 overflow-x-auto text-green-300 text-xs font-mono leading-relaxed">
            {code}
          </pre>
        </div>
      )}

      {/* Sandbox stdout output */}
      {stdout && (
        <div>
          <div className="flex items-center space-x-2 mb-2 text-yellow-400 text-xs font-mono uppercase tracking-wider">
            <Terminal className="w-3.5 h-3.5" />
            <span>Execution Output</span>
          </div>
          <pre className="p-4 bg-black/60 rounded-md border border-yellow-500/10 overflow-x-auto text-yellow-200 text-xs font-mono">
            {stdout || '(no stdout)'}
          </pre>
        </div>
      )}

      {/* Markdown report for non-coder agents */}
      {report && report !== 'DAG Execution Completed' && !code && (
        <div className="prose prose-invert max-w-none text-sm text-white/80 leading-relaxed mb-4">
          <ReactMarkdown>{report}</ReactMarkdown>
        </div>
      )}

      {/* Raw output JSON for any system or custom agents */}
      {!code && output?.raw && (
        <div className="mt-2">
          <div className="flex items-center space-x-2 mb-2 text-cyan-400 text-xs font-mono uppercase tracking-wider">
            <FileText className="w-3.5 h-3.5" />
            <span>Agent Payload</span>
          </div>
          <pre className="p-4 bg-black/60 rounded-md border border-white/5 overflow-x-auto text-cyan-300/80 text-xs font-mono">
            {typeof output.raw === 'object' ? JSON.stringify(output.raw, null, 2) : String(output.raw)}
          </pre>
        </div>
      )}

      {/* For simple string outputs (webhook, api, logic, database) when raw is not present */}
      {!code && !output?.raw && typeof output === 'object' && (
        <pre className="p-4 bg-black/60 rounded-md border border-white/5 overflow-x-auto text-white/70 text-xs font-mono">
          {JSON.stringify(output, null, 2)}
        </pre>
      )}

      {sandboxPath && (
        <div className="text-xs font-mono text-muted-foreground pt-1">
          📁 Sandbox: <span className="text-white/60">{sandboxPath}</span>
        </div>
      )}

      {pdf && (() => {
        // Convert absolute path to a downloadable relative URL
        const pdfUrl = pdf.replace(/\\/g, '/').split('/outputs/')[1];
        const downloadUrl = pdfUrl ? `http://localhost:8000/outputs/${pdfUrl}` : null;
        
        return (
          <div className="p-4 bg-blue-500/10 border border-blue-500/30 rounded flex items-center justify-between">
            <div className="flex items-center space-x-3">
              <div className="p-2 bg-blue-500/20 rounded-full">
                <FileText className="w-4 h-4 text-blue-400" />
              </div>
              <div>
                <p className="text-blue-300 text-sm font-bold">PDF Report Exported</p>
                <p className="text-blue-400/60 text-xs font-mono truncate max-w-md">{pdf}</p>
              </div>
            </div>
            {downloadUrl && (
              <a 
                href={downloadUrl} 
                target="_blank" 
                rel="noreferrer"
                download
                className="px-4 py-2 bg-blue-600 hover:bg-blue-500 text-white text-xs font-bold rounded shadow transition-colors"
              >
                Download PDF
              </a>
            )}
          </div>
        );
      })()}
    </div>
  );
}

export default function ExecutionResults({ result }: { result: any }) {
  if (!result) return null;

  const outputData = result.output || result;
  
  // Normalize output into a timeline format so both DAGs and single agents render the same way
  let timeline: any[] = [];
  if (outputData?.timeline && Array.isArray(outputData.timeline)) {
    timeline = outputData.timeline;
  } else if (outputData) {
    // It's a single agent or custom execution without a DAG timeline
    timeline = [{
      node: outputData.agent_name || 'Agent',
      output: outputData
    }];
  }

  // Only show agent/logic nodes that have meaningful output
  const significantNodes = timeline.filter(item =>
    item.output !== null && item.output !== undefined
  );

  if (significantNodes.length === 0) return null;

  const handleDownloadZip = async () => {
    const zip = new JSZip();
    let hasCode = false;

    significantNodes.forEach((item, idx) => {
      // 1. Python Coder Agent Code
      const code = item.output?.raw?.code;
      if (code && typeof code === 'string') {
        hasCode = true;
        const firstLine = code.split('\n')[0].toLowerCase();
        let filename = `node_${idx}_script.py`;
        if (firstLine.includes('filename=')) {
           const match = firstLine.match(/filename=["']?([^"'\s]+)["']?/);
           if (match) filename = match[1];
        }
        
        let cleanCode = code;
        if (code.startsWith('```')) {
            const lines = code.split('\n');
            cleanCode = lines.slice(1, -1).join('\n');
        }

        zip.file(filename, cleanCode);
      }

      // 2. UI Agent (React/HTML screens)
      const screens = item.output?.raw?.screens;
      if (screens && Array.isArray(screens)) {
        screens.forEach((screen, sIdx) => {
          if (screen.html_content) {
            hasCode = true;
            const name = screen.name ? screen.name.toLowerCase().replace(/[^a-z0-9]/g, '_') : `screen_${sIdx}`;
            zip.file(`${name}.html`, screen.html_content);
          }
        });
      }

      // 3. UI/UX Designer Agent (Figma Tokens, Personas)
      const figma_tokens = item.output?.raw?.figma_tokens;
      const personas = item.output?.raw?.personas;
      if (figma_tokens || personas) {
        hasCode = true;
        zip.file(`ui_ux_design_${idx}.json`, JSON.stringify(item.output.raw, null, 2));
      }
      // 4. Frontend & Backend Developer Agents (components, pages, styles, models, controllers, services, main)
      const parseCodeArray = (arr: any[], folderPrefix: string) => {
        if (!arr || !Array.isArray(arr)) return;
        arr.forEach((el, i) => {
          if (el.code) {
            hasCode = true;
            let path = el.path || `${folderPrefix}/${el.name || `file_${i}`}`;
            // ensure valid extension if missing
            if (!path.includes('.')) path += folderPrefix === 'styles' ? '.css' : '.js';
            zip.file(path.replace(/^\//, ''), el.code);
          }
        });
      };

      parseCodeArray(item.output?.raw?.components, 'components');
      parseCodeArray(item.output?.raw?.pages, 'app');
      parseCodeArray(item.output?.raw?.styles, 'styles');
      parseCodeArray(item.output?.raw?.models, 'models');
      parseCodeArray(item.output?.raw?.controllers, 'controllers');
      parseCodeArray(item.output?.raw?.services, 'services');

      const mainFile = item.output?.raw?.main;
      if (mainFile && mainFile.code) {
        hasCode = true;
        zip.file(mainFile.path || 'main.py', mainFile.code);
      }

      // 5. Generic/Custom Agent Code Extraction (Regex search for Markdown blocks)
      const textToParse = typeof item.output === 'string' ? item.output : (item.output?.report || item.output?.raw);
      if (typeof textToParse === 'string') {
        const regex = /```([\w-]*)\n([\s\S]*?)```/g;
        let match;
        let blockIdx = 0;
        while ((match = regex.exec(textToParse)) !== null) {
          // If this is a CoderAgent output, we might already have parsed it via raw.code
          // But it's safer to just include it if we didn't already catch it, or it will just overwrite/add.
          hasCode = true;
          const lang = match[1] || 'txt';
          let content = match[2];
          
          let filename = `custom_node_${idx}_file_${blockIdx}.${lang || 'txt'}`;
          
          const firstLine = content.split('\n')[0].trim();
          if (firstLine.includes('filename=')) {
              const fnMatch = firstLine.match(/filename=["']?([^"'\s]+)["']?/);
              if (fnMatch) {
                  filename = fnMatch[1];
                  content = content.substring(content.indexOf('\n') + 1);
              }
          }
          // fallback to check if there is a header before the block like "HTML (index.html)"
          // we'll just use the default filename if no filename= is provided inside the block
          zip.file(filename, content);
          blockIdx++;
        }
      }
    });

    if (!hasCode) {
      alert("No code generated in this execution.");
      return;
    }

    try {
      const content = await zip.generateAsync({ type: "blob" });
      saveAs(content, `execution_code_output.zip`);
    } catch (e) {
      console.error(e);
      alert("Failed to generate zip.");
    }
  };

  const hasAnyCode = significantNodes.some(item => {
    if (!!item.output?.raw?.code || 
        !!item.output?.raw?.screens || 
        !!item.output?.raw?.figma_tokens ||
        !!item.output?.raw?.personas ||
        !!item.output?.raw?.components ||
        !!item.output?.raw?.models ||
        !!item.output?.raw?.controllers) return true;
        
    const textToParse = typeof item.output === 'string' ? item.output : (item.output?.report || item.output?.raw);
    if (typeof textToParse === 'string' && textToParse.includes('```')) {
        return true;
    }
    return false;
  });

  return (
    <div className="absolute inset-0 flex flex-col bg-[#0b0b12] border-t border-white/10 z-20">
      <div className="flex items-center space-x-2 px-4 py-2 border-b border-white/10 bg-black/40 text-muted-foreground text-xs font-mono uppercase tracking-widest">
        <FileText className="w-4 h-4" />
        <span>Execution Output</span>
        <div className="ml-auto flex items-center space-x-4">
          <span className="text-white/30">{significantNodes.length} node{significantNodes.length !== 1 ? 's' : ''}</span>
          {hasAnyCode && (
            <button 
              onClick={handleDownloadZip}
              className="flex items-center space-x-1 px-3 py-1 bg-purple-500/20 hover:bg-purple-500/30 text-purple-400 border border-purple-500/30 rounded-md transition-colors"
            >
              <Archive className="w-3.5 h-3.5" />
              <span>Download Code Zip</span>
            </button>
          )}
        </div>
      </div>
      <div className="flex-1 p-6 overflow-y-auto space-y-6">
        {significantNodes.map((item, idx) => (
          <NodeOutput key={idx} item={item} />
        ))}
      </div>
    </div>
  );
}

