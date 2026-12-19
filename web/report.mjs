const $ = id => document.getElementById(id);
const pct = value => value == null ? 'N/A' : value.toFixed(1) + '%';

function node(name, text, cls) {
  const element = document.createElement(name);
  if (text != null) element.textContent = text;
  if (cls) element.className = cls;
  return element;
}

function comparison(data, active) {
  const scroll = node('div', null, 'scroll');
  const table = node('table');
  table.setAttribute('aria-label', 'Jobs ranked by match score');
  const head = table.createTHead().insertRow();
  for (const text of ['Rank', 'Job', 'Match', 'Skills']) {
    head.append(node('th', text));
  }
  const gapHeading = node('th');
  gapHeading.setAttribute('aria-label', 'Missing required skills');
  gapHeading.append(node('span', 'Missing required skills'), node('span', 'Gaps', 'compact'));
  head.append(gapHeading);
  const body = table.createTBody();
  for (const row of data.results) {
    const tr = body.insertRow();
    if (row === active) tr.className = 'selected';
    tr.insertCell().textContent = row.rank;
    const choice = node('button', 'Job ' + row.job_index);
    choice.setAttribute('aria-pressed', String(row === active));
    choice.onclick = () => {
      render(data, row);
      $('analysis').scrollIntoView({block:'start'});
      $('analysis').focus({preventScroll:true});
    };
    tr.insertCell().append(choice);
    tr.insertCell().textContent = pct(row.overall_score);
    tr.insertCell().textContent = pct(row.skills.coverage);
    const gaps = row.skills.required_gaps;
    tr.insertCell().append(node('span', gaps.join(', ') || 'None detected'), node('span', gaps.length, 'compact'));
  }
  scroll.append(table);
  const hint = 'Select a job to see its report. Gaps are required skills missing from your resume.';
  $('comparison').replaceChildren(scroll, node('p', hint, 'note'));
}

function summary(row, multiple) {
  const section = node('section', null, 'summary');
  const meter = node('div', null, 'meter');
  const skills = row.skills;
  const label = multiple ? 'Job ' + row.job_index + ' match' : 'Overall match';
  const total = skills.job.length;
  const detail = total
    ? skills.matched.length + ' of ' + total + (total === 1 ? ' technical skill matched' : ' technical skills matched')
    : 'No technical skills recognized in the listing. This score uses text alone.';
  meter.append(node('h2', label), node('strong', pct(row.overall_score)), node('p', detail));

  const breakdown = node('div', null, 'breakdown');
  for (const [name, value] of [
    ['Text similarity', row.text_similarity],
    ['Technical skills', skills.coverage],
    ['Keyword overlap', row.keywords.coverage]
  ]) {
    const bar = node('progress');
    bar.max = 100;
    bar.value = value ?? 0;
    bar.setAttribute('aria-hidden', 'true');
    if (value == null) bar.className = 'unavailable';
    breakdown.append(node('span', name), bar, node('strong', pct(value)));
  }
  section.append(meter, breakdown);
  return section;
}

function findings({skills, keywords}) {
  const details = node('div', null, 'details');
  function column(title, groups) {
    const section = node('section');
    const list = node('dl');
    for (const [label, items] of groups) {
      if (items.length) list.append(node('dt', label), node('dd', items.join(', ')));
    }
    section.append(node('h2', title), list.children.length ? list : node('p', 'None detected'));
    details.append(section);
  }
  const gaps = key => skills.priority[key].filter(item => skills.missing.includes(item));
  column('In your resume', [
    ['Matching skills', skills.matched],
    ['Shared keywords', keywords.matched],
    ['Other skills', skills.extra]
  ]);
  column('Missing from your resume', [
    ['Required skills', skills.required_gaps],
    ['Preferred skills', gaps('preferred')],
    ['Unspecified priority', gaps('uncertain')],
    ['Keywords', keywords.missing]
  ]);
  return details;
}

function guidance(row, data) {
  const section = node('section', null, 'guidance');
  const list = node('ul');
  const {skills, keywords} = row;
  const unambiguous = skill => !skills.review_context.includes(skill);
  const evidence = skills.matched.filter(unambiguous).slice(0, 2).join(' or ');
  const gaps = skills.required_gaps.filter(unambiguous);
  const other = skills.missing.filter(unambiguous);
  const missing = keywords.missing.slice(0, 2).join(' or ');
  if (skills.review_context.length) {
    const denied = data.denied_skills.filter(skill => skills.job.includes(skill));
    list.append(node('li', 'Check the wording around ' + skills.review_context.join(', ') +
      '. It may describe an alternative or a lack of experience.' +
      (denied.length ? ' The scorer excluded ' + denied.join(', ') + ' from your matched skills.' : '')));
  }
  if (gaps.length) {
    list.append(node('li', 'If you’ve used ' + gaps.slice(0, 2).join(' or ') +
      ', name the project and explain your contribution.'));
  } else if (other.length) {
    list.append(node('li', 'Check whether the role calls for experience with ' +
      other.slice(0, 2).join(' or ') + '.'));
  }
  if (evidence) list.append(node('li', 'Describe a result you achieved with ' + evidence + '.'));
  if (missing) list.append(node('li', 'Mention ' + missing + ' only if you have relevant experience.'));
  if (!list.children.length) {
    list.append(node('li', 'Choose a responsibility in the listing and describe how you handled it in a past role.'));
  }
  const method = skills.coverage == null ? 'The score uses text similarity alone.' :
    'The score combines text similarity (60%) and technical skill coverage (40%).';
  section.append(node('h2', 'What to review'), list,
    node('p', method + ' Keyword overlap is shown separately. Different wording can hide a match. This score cannot predict a hiring decision.', 'note'));
  return section;
}

function render(data, row) {
  const multiple = data.results.length > 1;
  if (multiple) comparison(data, row);
  const analysis = $('analysis');
  analysis.tabIndex = -1;
  analysis.replaceChildren(summary(row, multiple), findings(row), guidance(row, data));
}

export function showReport(data) {
  $('comparison').replaceChildren();
  render(data, data.results[0]);
}
