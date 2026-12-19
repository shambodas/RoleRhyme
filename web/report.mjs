const $ = id => document.getElementById(id);
const pct = value => value == null ? 'N/A' : value.toFixed(1) + '%';

function node(name, text, cls) {
  const element = document.createElement(name);
  if (text != null) element.textContent = text;
  if (cls) element.className = cls;
  return element;
}

function group(parent, title, items, tone='') {
  parent.append(node('h3',title));
  if (!items.length) {
    parent.append(node('p','None detected','empty'));
    return;
  }
  const chips = node('div',null,'chips');
  for (const item of items) {
    const chip = node('span',item,'chip ' + tone);
    if (!tone) {
      const icon = document.createElementNS('http://www.w3.org/2000/svg','svg');
      const use = document.createElementNS(icon.namespaceURI,'use');
      use.setAttribute('href','#i-check');
      icon.append(use);
      chip.prepend(icon);
    }
    chips.append(chip);
  }
  parent.append(chips);
}

function comparison(data, active) {
  const card=node('div',null,'report');
  const scroll=node('div',null,'scroll');
  const table=node('table');
  const head=table.createTHead().insertRow();
  for (const text of ['Rank','Job','Overall','Skills','Required gaps']) head.append(node('th',text));
  const body=table.createTBody();
  for (const row of data.results) {
    const tr=body.insertRow();
    if (row===active) tr.className='selected';
    tr.insertCell().textContent=row.rank;
    const choice=node('button','Job ' + row.job_index);
    choice.setAttribute('aria-pressed',String(row===active));
    choice.onclick=()=>{
      render(data,row);
      $('analysis').scrollIntoView({block:'start'});
      $('analysis').focus({preventScroll:true});
    };
    tr.insertCell().append(choice);
    tr.insertCell().textContent=pct(row.overall_score);
    tr.insertCell().textContent=pct(row.skills.coverage);
    tr.insertCell().textContent=row.skills.required_gaps.join(', ')||'None detected';
  }
  scroll.append(table);
  card.append(node('h2','Ranked jobs'),scroll,node('p','Job numbers follow your input order. Each job is scored independently. N/A means the score uses text alone.', 'note'));
  $('comparison').replaceChildren(card);
}

function summary(row, multiple) {
  const card=node('div',null,'report scorecard');
  const meter=node('div',null,'meter');
  meter.innerHTML='<svg viewBox="0 0 100 100" aria-hidden="true"><circle cx="50" cy="50" r="45" fill="none" stroke="#e6f0ec" stroke-width="8"/><circle cx="50" cy="50" r="45" fill="none" stroke="#07836a" stroke-width="8" pathLength="100" stroke-linecap="round"/></svg>';
  meter.querySelector('circle:last-child').setAttribute('stroke-dasharray',row.overall_score+' 100');
  meter.append(node('strong',pct(row.overall_score)));
  const copy=node('div');
  const skills=row.skills;
  const total=skills.job.length;
  copy.append(node('div',multiple ? 'Job ' + row.job_index + ' · Rank ' + row.rank : 'Resume to job','eyebrow'),
    node('h2','Overall match'),
    node('p',total ? skills.matched.length + ' of ' + total + ' recognized technical skills matched.' : 'No recognized technical skills in the posting. This score uses text similarity alone.'));
  const bars=node('div',null,'bars');
  for (const [label,value] of [['Text similarity',row.text_similarity],['Technical skills',skills.coverage],['Keywords',row.keywords.coverage]]) {
    const block=node('div');
    const desc=node('div',null,'row-label');
    desc.append(node('span',label),node('strong',pct(value)));
    block.append(desc);
    if (value != null) {
      const bar=node('progress');
      bar.max=100;
      bar.value=value;
      bar.setAttribute('aria-label',label);
      block.append(bar);
    }
    bars.append(block);
  }
  card.append(meter,copy,bars);
  return card;
}

function guidance(row,data) {
  const panel=node('div',null,'report');
  panel.append(node('h2','What to improve first'));
  const list=node('ol',null,'next-list');
  const skills=row.skills;
  const approved=skills.matched.filter(skill=>!skills.review_context.includes(skill));
  const gaps=skills.required_gaps.filter(skill=>!skills.review_context.includes(skill));
  const other=skills.missing.filter(skill=>!skills.review_context.includes(skill));
  const evidence=approved.slice(0,2).join(' or ');
  const missing=row.keywords.missing.slice(0,2).join(' or ');
  if (skills.review_context.length) {
    const denied=data.denied_skills.filter(skill=>skills.job.includes(skill));
    list.append(node('li','Check the wording around ' + skills.review_context.join(', ') + '. The text may describe an alternative or a lack of experience.' + (denied.length?' The scorer excluded ' + denied.join(', ') + ' from your credited skills.':'')));
  }
  if (gaps.length) {
    list.append(node('li','Check the required skills ' + gaps.slice(0,3).join(', ') + '. If you have used one, name the project and your contribution. Otherwise, consider it a learning goal.'));
  } else if (other.length) {
    list.append(node('li','Review the other gaps, starting with ' + other.slice(0,2).join(' and ') + '. Check how important they are to the role before making changes.'));
  }
  if (evidence) list.append(node('li','Strengthen your Experience or Projects section with an example of using ' + evidence + '. Describe what you did, why you did it and an outcome you can verify.'));
  if (missing) list.append(node('li','Look for relevant work involving ' + missing + '. Use the posting’s wording only if it accurately describes that work.'));
  if (!list.children.length) list.append(node('li','Choose one responsibility in the posting and describe a real project that shows how you handled it. Include an outcome you can verify.'));
  const method=skills.coverage==null ? 'Text similarity alone determines this score.' : 'The score combines 60% TF-IDF text similarity with 40% technical skill coverage.';
  panel.append(list,node('p',method + ' Keywords are diagnostic only. A missing term can mean different wording. This tool cannot verify ability or predict an ATS or hiring outcome.','note'));
  return panel;
}

function render(data,row) {
  const skills=row.skills;
  const matches=node('div',null,'report');
  const missing=node('div',null,'report');
  matches.append(node('h2','What matches'));
  missing.append(node('h2','Skills to check'));
  group(matches,'Technical skills',skills.matched);
  group(matches,'Shared keywords',row.keywords.matched);
  if (skills.extra.length) group(matches,'Other resume skills',skills.extra,'neutral');
  group(missing,'Required gaps',skills.required_gaps,'gap');
  for (const [key,label] of [['preferred','Preferred gaps'],['uncertain','Unclear priority']]) {
    const gaps=skills.priority[key].filter(item=>skills.missing.includes(item));
    if (gaps.length) group(missing,label,gaps,'gap');
  }
  group(missing,'Missing keywords',row.keywords.missing,'neutral');
  const details=node('div',null,'details');
  details.append(matches,missing);
  const multi=data.results.length>1;
  if (multi) comparison(data,row);
  const analysis=$('analysis');
  analysis.tabIndex=-1;
  analysis.replaceChildren(summary(row,multi),details,guidance(row,data));
}

export function showReport(data) {
  $('comparison').replaceChildren();
  render(data, data.results[0]);
}
