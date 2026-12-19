// The Python code comes from the reviewed package at build time.
// Document strings only cross the JS/Python boundary as function arguments.
import {loadPyodide} from './runtime/pyodide.mjs';

async function start() {
  const root = new URL('./runtime/', self.location.href).href;
  const [py, response] = await Promise.all([
    loadPyodide({indexURL: root, stdout: () => {}, stderr: () => {}}),
    fetch(root + 'engine.txt'),
  ]);
  if (!response.ok) throw new Error('Engine missing');
  py.FS.writeFile('resume_scorer.py', await response.text());
  return py.runPython(`
import json
import resume_scorer as engine

def score_request(data):
    try:
        if len(data.encode("utf-8")) > engine.MAX_BYTES:
            raise engine.InputError("The combined text exceeds 1 MB. Try fewer jobs.")
        return json.dumps(engine.analyze(json.loads(data)), allow_nan=False)
    except engine.InputError as exc:
        return json.dumps({"error": str(exc)})

score_request
`);
}

const ready = start().catch(() => null);
self.onmessage = async event => {
  try {
    const score = await ready;
    if (!score) throw new Error();
    self.postMessage(JSON.parse(score(JSON.stringify(event.data))));
  } catch {
    self.postMessage({failed: true});
  }
};
