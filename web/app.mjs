import {readFile, validateText} from './files.mjs';
import {showReport} from './report.mjs';

const $ = id => document.getElementById(id);
const inputs = $('inputs');
const resume = $('resume');
const job = $('job');
const jobs = [''];
let selected = 0;
let worker;
let result;
let busy = false;
let onConfirm;
let mode = 'file';

function waves() {
  const node = $('waves');
  const namespace = 'http://www.w3.org/2000/svg';
  for (let i = 0; i < 18; ++i) {
    const path = document.createElementNS(namespace,'path');
    const left = 'M-10 ' + (43+i*6) + ' C150 ' + (48+i*12) + ' 180 ' + (251-i*11) + ' 460 ' + (90+i*5);
    const right = ' M1450 ' + (68+i*6) + ' C1270 ' + (205-i*10) + ' 1210 ' + (5+i*9) + ' 1000 135';
    path.setAttribute('d',left + right);
    path.setAttribute('stroke','#a5d2c2');
    path.setAttribute('fill','none');
    path.setAttribute('opacity','.62');
    node.append(path);
  }
}
waves();

function notice(message='') {
  $('notice').hidden = !message;
  $('notice').textContent = message;
  if (message) $('notice').scrollIntoView({block:'nearest'});
}

function dialog(title, paragraphs, action='Got it', callback) {
  onConfirm = callback;
  $('dialogTitle').textContent = title;
  $('dialogBody').replaceChildren(...paragraphs.map(text => {
    const p = document.createElement('p');
    p.textContent = text;
    return p;
  }));
  $('confirm').textContent = action;
  $('dialog').showModal();
}
$('confirm').onclick = () => { $('dialog').close(); onConfirm?.(); };
$('close').onclick = () => $('dialog').close();
for (const button of document.querySelectorAll('[data-help]')) {
  button.onclick = () => {
    if (button.dataset.help === 'privacy') {
      dialog('Your documents stay here', [
        'RoleRhyme downloads the scoring software from this site and processes documents on your device. It never sends their contents to a scoring server, analytics service or external AI provider.',
        'The hosting provider handles ordinary website requests. Use a trusted device and browser. Clear your inputs or close this tab when finished.',
        'Any report you save or print may contain sensitive information. Keep it private.'
      ]);
    } else {
      dialog('How it works', [
        '1. Add your resume and up to ten job descriptions. Review the extracted text for missing lines, especially in PDFs with columns. Use pasted text for scans.',
        '2. The score combines text similarity (60%) with the share of recognized job skills in your resume (40%). If the listing has no recognized skills, only the wording counts.',
        '3. Check the gaps against your experience. Matching works best in English. Use “Check another phrase” in your report for local credentials or unfamiliar terms. Scores cannot confirm qualifications or predict hiring decisions.',
        'This service uses the ESCO classification of the European Commission. RoleRhyme adapts selected English labels from ESCO v1.2.1 and adds common workplace terms.'
      ]);
    }
  };
}

function startWorker() {
  if (!worker) {
    worker = new Worker(new URL('./score-worker.mjs',import.meta.url),{type:'module'});
    worker.onerror = () => {worker?.terminate(); worker = null;};
  }
  return worker;
}

function showEditor(show) {
  mode = show ? 'text' : 'file';
  $('drop').hidden = show;
  $('resumeEditor').hidden = !show;
  $('toggleResume').querySelector('span').textContent = show ? 'Choose file' : 'Paste text';
  $('toggleResume').querySelector('use').setAttribute('href',show ? '#i-upload' : '#i-pencil');
}

function hasData() {return Boolean(resume.value || jobs.some(value=>value) || jobs.length>1);}
function count(value) {return value.length.toLocaleString('en-US') + (value.length === 1 ? ' character' : ' characters');}
function refresh(label) {
  $('resumeCount').textContent = count(resume.value);
  $('jobCount').textContent = count(job.value);
  $('clear').hidden = !hasData();
  $('addJob').hidden = jobs.length >= 10;
  $('analyze').querySelector('span').textContent = label || (jobs.length > 1 ? 'Compare ' + jobs.length + ' jobs' : 'Analyze match');
  for (const item of document.querySelectorAll('#inputs button, #sample, #inputs textarea')) item.disabled = busy;
}

function lock(label) {
  busy = Boolean(label);
  inputs.setAttribute('aria-busy',String(busy));
  refresh(label);
}

function selectJob(index, focus=true) {
  selected = index;
  job.value = jobs[index];
  const bar = $('tabs');
  bar.replaceChildren();
  bar.hidden = jobs.length < 2;
  if (!bar.hidden) jobs.forEach((_,i) => {
    const tab = document.createElement('div');
    tab.className = 'tab' + (i === index ? ' selected' : '');
    const label = document.createElement('button');
    label.type = 'button';
    label.textContent = 'Job ' + (i+1);
    label.setAttribute('aria-pressed', String(i === index));
    label.onclick = () => {notice(); selectJob(i);};
    const remove = document.createElement('button');
    remove.type = 'button';
    remove.setAttribute('aria-label', 'Remove job ' + (i+1));
    remove.innerHTML = '<svg aria-hidden="true"><use href="#i-x"/></svg>';
    remove.onclick = () => {
      const doRemove = () => {
        jobs.splice(i,1);
        selectJob(Math.min(selected - Number(i < selected),jobs.length-1));
        notice();
      };
      if (jobs[i].trim()) dialog('Remove job ' + (i+1) + '?',['This will clear its description.'],'Remove job',doRemove);
      else doRemove();
    };
    tab.append(label,remove);
    bar.append(tab);
    if (i === index) bar.scrollLeft = tab.offsetLeft - bar.offsetLeft;
  });
  refresh();
  if (focus) job.focus();
}

function addJob() {
  if (busy || jobs.length>=10) return;
  notice();
  jobs.push('');
  selectJob(jobs.length-1);
}
$('addJob').onclick = addJob;
$('browse').onclick = () => $('resumeFile').click();
$('toggleResume').onclick = () => {
  if (mode === 'text') $('resumeFile').click();
  else {showEditor(true);resume.focus();}
};
$('attach').onclick = () => $('jobFile').click();
resume.oninput = () => {$('resumeInfo').textContent='Resume text';notice(); refresh();};
job.oninput = () => {jobs[selected] = job.value; notice(); refresh();};

async function load(file, isResume) {
  if (!file || busy) return;
  notice();
  lock('Reading file…');
  try {
    const text = await readFile(file);
    if (isResume) {
      resume.value = text;
      showEditor(true);
      $('resumeInfo').textContent = file.name;
    } else {
      job.value = text;
      jobs[selected] = job.value;
    }
  } catch (error) {
    const existing = isResume ? resume.value : job.value;
    notice(error.message + (existing ? ' Your previous text is unchanged.' : ''));
  } finally {lock();}
}

for (const kind of ['resume','job']) {
  const fileInput = $(kind + 'File');
  const card = $(kind + 'Card');
  fileInput.onchange = () => {
    load(fileInput.files[0],kind==='resume');
    fileInput.value='';
  };
  card.ondragover = e => {
    if (!e.dataTransfer.types.includes('Files')) return;
    e.preventDefault();
    card.classList.add('dragging');
  };
  card.ondragleave = e => {if (!card.contains(e.relatedTarget)) card.classList.remove('dragging');};
  card.ondrop = e => {
    card.classList.remove('dragging');
    if (!e.dataTransfer.files.length) return;
    e.preventDefault();
    if (e.dataTransfer.files.length !== 1) return notice('Drop one file at a time.');
    load(e.dataTransfer.files[0],kind==='resume');
  };
}
for (const event of ['dragover','drop']) {
  window.addEventListener(event, e=>{if(e.dataTransfer.types.includes('Files'))e.preventDefault();});
}

function editInputs() {
  $('results').hidden = true;
  inputs.hidden = false;
  $('sample').hidden = false;
  $('title').innerHTML = 'Resume <em>match</em> scorer';
  $('intro').textContent = 'Compare your resume with a job description to see your strengths and skill gaps.';
  $('analysis').replaceChildren();
  $('comparison').replaceChildren();
  result = null;
  window.scrollTo(0,0);
  $('title').focus({preventScroll:true});
}

function clear() {
  editInputs();
  worker?.terminate();
  worker = null;
  jobs.splice(0,jobs.length,'');
  resume.value='';
  $('resumeInfo').textContent='Resume text';
  showEditor(false);
  selectJob(0,false);
  notice();
}
$('edit').onclick = editInputs;
$('another').onclick = () => {editInputs();addJob();};
$('restart').onclick = $('clear').onclick = () => dialog('Clear your analysis?', ['Your resume, job descriptions and results will be removed from this page.'],'Clear all',clear);
$('print').onclick = () => window.print();
$('download').onclick = () => {
  if (!result) return;
  const url=URL.createObjectURL(new Blob([JSON.stringify(result,null,2)],{type:'application/json'}));
  const a=document.createElement('a');
  a.href=url;
  a.download='rolerhyme-report.json';
  a.click();
  setTimeout(()=>URL.revokeObjectURL(url),2000);
};

$('sample').onclick = async () => {
  lock('Loading examples…');
  try {
    const response = await fetch('/examples.json');
    if (!response.ok) throw new Error();
    const roles = await response.json();
    const select = document.createElement('select');
    select.id = 'exampleRole';
    select.setAttribute('aria-label','Example occupation');
    for (const role of roles) select.add(new Option(role.title));
    const message = hasData() ? 'Loading an example replaces your current resume and job descriptions.'
      : 'Choose a field to try with a fictional resume and job description.';
    dialog('Try an example', [message], 'Load example', () => {
      const example = roles[select.selectedIndex];
      jobs.splice(0,jobs.length,example.job);
      resume.value = example.resume;
      $('resumeInfo').textContent = 'Example resume';
      showEditor(true);
      selectJob(0,false);
      notice();
    });
    $('dialogBody').append(select);
    select.focus();
  } catch {
    notice('The examples could not load. Check the connection and try again.');
  } finally { lock(); }
};

function score(payload) {
  return new Promise((resolve,reject)=>{
    const active=startWorker();
    const timer=setTimeout(fail,60000);
    function fail() {
      clearTimeout(timer);
      active.terminate();
      worker = null;
      reject(new Error('Scorer unavailable'));
    }
    active.onerror=fail;
    active.onmessage=({data})=>{
      if (data.failed) return fail();
      clearTimeout(timer);
      active.onmessage=null;
      active.onerror=null;
      resolve(data);
    };
    active.postMessage(payload);
  });
}

inputs.onsubmit = async event => {
  event.preventDefault();
  if (busy) return;
  notice();
  if (!resume.value.trim()) {
    notice('Add your resume by choosing a file or pasting text.');
    (mode === 'text' ? resume : $('browse')).focus();
    return;
  }
  for (const [i,description] of jobs.entries()) {
    if (!description.trim()) {
      selectJob(i);
      return notice(jobs.length===1 ? 'Add a job description to compare.' : 'Fill in Job ' + (i+1) + ' or remove that job.');
    }
  }
  try {
    validateText(resume.value);
    jobs.forEach(validateText);
  } catch (error) {return notice(error.message);}
  lock(worker ? 'Analyzing…' : 'Loading scorer…');
  try {
    const data = await score({resume:resume.value, jobs});
    if (data.error) return notice(data.error);
    if (data.results?.length !== jobs.length || data.results.some(row=>!Number.isFinite(row.overall_score))) throw new Error();
    result = data;
    showReport(data, {resume:resume.value, jobs});
    inputs.hidden = true;
    $('sample').hidden = true;
    $('results').hidden = false;
    $('another').hidden = jobs.length>=10;
    $('title').innerHTML = jobs.length > 1 ? 'Job <em>comparison</em>' : 'Your <em>match</em> report';
    $('intro').textContent = jobs.length > 1 ? 'Select a role to explore the matches and gaps behind its score.' : 'See where your experience lines up and what to clarify before you apply.';
    window.scrollTo(0,0);
    $('title').focus({preventScroll:true});
  } catch {
    notice('The scorer could not run. Check your connection, enable WebAssembly in a current browser and try again.');
  } finally {lock();}
};

document.addEventListener('keydown',event=>{
  if ((event.ctrlKey || event.metaKey) && event.key==='Enter' && !inputs.hidden && !$('dialog').open) {
    event.preventDefault();
    inputs.requestSubmit();
  }
});
refresh();
