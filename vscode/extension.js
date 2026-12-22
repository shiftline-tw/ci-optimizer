const vscode = require('vscode');
const { execFileSync } = require('child_process');
const path = require('path');

const DIAG = vscode.languages.createDiagnosticCollection('ci-optimizer');

function findPython() {
  for (const cmd of ['python3', 'python']) {
    try {
      execFileSync(cmd, ['--version'], { stdio: 'pipe' });
      return cmd;
    } catch {}
  }
  return null;
}

function analyze(doc) {
  if (!doc.fileName.includes('.github/workflows') && !doc.fileName.includes('.github\\workflows')) return;
  if (!doc.fileName.endsWith('.yml') && !doc.fileName.endsWith('.yaml')) return;

  const python = findPython();
  if (!python) return;

  const analyzer = path.join(__dirname, '..', 'analyzer.py');
  let output;
  try {
    output = execFileSync(python, ['-I', analyzer, doc.fileName, '--json'], {
      stdio: ['pipe', 'pipe', 'pipe'],
      timeout: 10000,
    });
  } catch { return; }

  let results;
  try { results = JSON.parse(output.toString()); } catch { return; }

  const diagnostics = [];
  for (const file of results) {
    for (const f of file.findings || []) {
      const sev = f.severity === 'high' ? vscode.DiagnosticSeverity.Error
        : f.severity === 'medium' ? vscode.DiagnosticSeverity.Warning
        : vscode.DiagnosticSeverity.Information;
      const diag = new vscode.Diagnostic(new vscode.Range(0, 0, 0, 0), `[${f.rule}] ${f.message}`, sev);
      diag.source = 'ci-optimizer';
      if (f.suggestion) diag.message += `\n${f.suggestion.split('\n')[0]}`;
      diagnostics.push(diag);
    }
  }
  DIAG.set(doc.uri, diagnostics);
}

function activate(context) {
  context.subscriptions.push(DIAG);
  context.subscriptions.push(
    vscode.commands.registerCommand('ci-optimizer.analyze', () => {
      const editor = vscode.window.activeTextEditor;
      if (editor) analyze(editor.document);
      else vscode.window.showInformationMessage('Open a workflow YAML file first.');
    })
  );
  context.subscriptions.push(
    vscode.workspace.onDidSaveTextDocument(analyze),
    vscode.workspace.onDidOpenTextDocument(analyze)
  );
  vscode.workspace.textDocuments.forEach(analyze);
}

function deactivate() { DIAG.dispose(); }

module.exports = { activate, deactivate };
