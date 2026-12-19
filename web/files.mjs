// Local text extraction. No file data is sent to the server.
const MAX_CHARS = 50_000;

export class DocumentError extends Error {}

export function validateText(text) {
  if (!text.trim()) throw new DocumentError('No readable text found. Paste the text instead. Scans may need OCR.');
  if (text.length > MAX_CHARS) throw new DocumentError('Each document can contain up to 50,000 characters. Please shorten it.');
  if (/[\x00-\x08\x0b\x0c\x0e-\x1f\ufffd]/u.test(text)) {
    throw new DocumentError('This text has unreadable characters. Try pasting clean text.');
  }
  return text;
}

async function readPdf(bytes) {
  const pdf = await import('./reader/pdf.min.mjs');
  pdf.GlobalWorkerOptions.workerSrc = new URL('./reader/pdf.worker.min.mjs', import.meta.url).href;
  const task = pdf.getDocument({
    data: bytes, isEvalSupported: false, useWorkerFetch: false,
    useSystemFonts: false, disableFontFace: true, verbosity: 0,
  });
  try {
    const doc = await task.promise;
    if (doc.numPages > 50) throw new DocumentError('Use a PDF with at most 50 pages or paste the relevant text.');
    let text = '';
    for (let index = 1; index <= doc.numPages; index++) {
      const page = await doc.getPage(index);
      const pageText = await page.getTextContent();
      for (const item of pageText.items) {
        if (typeof item.str !== 'string') continue;
        text += item.str + (item.hasEOL ? '\n' : ' ');
        if (text.length > MAX_CHARS) validateText(text);
      }
      text += '\n';
      page.cleanup();
    }
    return text.trim();
  } finally {
    await task.destroy();
  }
}

async function readDocx(bytes) {
  const {unzipSync} = await import('./reader/fflate.mjs');
  // Decompress only the main Word XML, never media, macros or embedded links.
  let count = 0;
  const parts = unzipSync(bytes, {filter: entry => {
    if (entry.name !== 'word/document.xml') return false;
    count++;
    if (count > 1 || !entry.originalSize || entry.originalSize > 6_000_000) {
      throw new DocumentError('This Word document is too complex. Paste its text instead.');
    }
    return true;
  }});
  const part = parts['word/document.xml'];
  if (!part) throw new Error('Missing body');
  const source = new TextDecoder('utf-8', {fatal:true}).decode(part);
  if (/<!DOCTYPE|<!ENTITY/i.test(source)) throw new Error('Unexpected XML');
  const xml = new DOMParser().parseFromString(source,'application/xml');
  if (xml.querySelector('parsererror') || xml.documentElement.localName !== 'document') {
    throw new Error('Invalid document');
  }
  const ns = xml.documentElement.namespaceURI;
  const paragraphs = xml.getElementsByTagNameNS(ns,'p');
  let text = '';
  for (const p of paragraphs) {
    for (const run of p.getElementsByTagNameNS(ns,'t')) text += run.textContent;
    text += '\n';
    if (text.length > MAX_CHARS) validateText(text);
  }
  return text.trim();
}

export async function readFile(file) {
  const extension = file.name.split('.').pop().toLowerCase();
  if (!['txt','pdf','docx'].includes(extension)) throw new DocumentError('Choose a PDF, DOCX or TXT file.');
  if (file.size > 5_000_000) throw new DocumentError('Choose a smaller file. The limit is 5 MB.');
  if (file.size === 0) throw new DocumentError('The selected file is empty.');
  try {
    const bytes = new Uint8Array(await file.arrayBuffer());
    let text;
    if (extension === 'pdf') text = await readPdf(bytes);
    if (extension === 'docx') text = await readDocx(bytes);
    if (extension === 'txt') text = new TextDecoder('utf-8',{fatal:true}).decode(bytes);
    return validateText(text);
  } catch (error) {
    if (error instanceof DocumentError) throw error;
    throw new DocumentError('Unable to read this file. Try an unlocked PDF, a DOCX or UTF-8 text, or paste the content.');
  }
}
