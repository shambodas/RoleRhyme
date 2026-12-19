// Deploy an explicit list of assets, never the working directory.
import { mkdir, copyFile, readFile, writeFile } from 'node:fs/promises';
import { dirname, join } from 'node:path';

const out = 'web-dist';
async function copy(from, relative) {
  const to = join(out, relative);
  await mkdir(dirname(to), {recursive: true});
  await copyFile(from, to);
}

for (const name of ['index.html', 'app.css', 'app.mjs', 'report.mjs', 'files.mjs', 'score-worker.mjs', 'mark.svg']) {
  await copy('web/' + name, name);
}
await copy('resume-scorer/scripts/resume_scorer.py', 'runtime/engine.txt');
for (const file of ['pyodide.mjs', 'pyodide.asm.mjs', 'pyodide.asm.wasm', 'python_stdlib.zip', 'pyodide-lock.json']) {
  await copy('node_modules/pyodide/' + file, 'runtime/' + file);
}
for (const file of ['pdf.min.mjs', 'pdf.worker.min.mjs']) {
  await copy('node_modules/pdfjs-dist/build/' + file, 'reader/' + file);
}
await copy('node_modules/fflate/esm/browser.js', 'reader/fflate.mjs');
for (const font of ['manrope', 'dm-sans']) {
  await copy('node_modules/@fontsource-variable/' + font + '/files/' + font + '-latin-wght-normal.woff2', font + '.woff2');
}

const example = await Promise.all(['sample_resume', 'sample_job_description', 'second_job_description']
  .map(file => readFile('examples/' + file + '.txt', 'utf8')));
await writeFile(join(out, 'sample.json'), JSON.stringify(example));
const roles = JSON.parse(await readFile('web/examples.json', 'utf8'));
roles.unshift({title:'Backend developer', resume:example[0], job:example[1]});
await writeFile(join(out, 'examples.json'), JSON.stringify(roles));

const {dependencies} = JSON.parse(await readFile('package.json', 'utf8'));
const licenses = [
  'RoleRhyme browser components',
  'This service uses the ESCO classification of the European Commission.',
  'Adapted English labels from ESCO v1.2.1. https://esco.ec.europa.eu/en/use-esco/download',
  'Pyodide ' + dependencies.pyodide + ' (MPL-2.0). Unmodified runtime source and license: https://github.com/pyodide/pyodide/tree/' + dependencies.pyodide,
  'CPython 3.14.2. Source: https://github.com/python/cpython/tree/v3.14.2',
  await readFile('web/PYTHON-LICENSE.txt', 'utf8'),
];
for (const name of ['pdfjs-dist', 'fflate', '@fontsource-variable/manrope', '@fontsource-variable/dm-sans']) {
  licenses.push(name + ' ' + dependencies[name], await readFile('node_modules/' + name + '/LICENSE', 'utf8'));
}
await writeFile(join(out, 'credits.txt'), licenses.join('\n\n'));
console.log('RoleRhyme browser build complete.');
