#!/usr/bin/env node
/**
 * product-launch mechanical preflight gate & deterministic --self-test.
 * Stdlib Node only; invokes optional CLI tools (pdftotext, pdftoppm, zbarimg, ffprobe, ffmpeg) when present.
 */
import { createHash } from 'node:crypto';
import { execFileSync, spawnSync } from 'node:child_process';
import { existsSync, mkdirSync, mkdtempSync, readdirSync, readFileSync, rmSync, statSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join, relative, resolve } from 'node:path';
import vm from 'node:vm';

const TAILNET_RE = /(?:https?:\/\/[^\s"'<>)]*\.ts\.net\b|\b100\.(?:6[4-9]|[7-9]\d|1[01]\d|12[0-7])\.\d{1,3}\.\d{1,3}\b)/i;
const LOCALHOST_RE = /(?:https?:\/\/(?:localhost|127\.0\.0\.1|0\.0\.0\.0)(?::\d+)?|\b127\.0\.0\.1:\d+)/i;
const DUMMY_RE = /\b(?:TBD|lorem ipsum|John Doe|Jane Doe)\b|\[awaiting live web capture\]|example\.com|\.invalid\b/i;
const SECRET_RE = /link_token=|BEGIN (?:RSA|OPENSSH|EC) PRIVATE KEY|\bAKIA[0-9A-Z]{16}\b/i;
const TEXT_EXTS = new Set(['.md', '.html', '.htm', '.srt', '.eml', '.txt', '.svg', '.json']);
const EXCLUDED_TREE_FILES = new Set(['preflight-report.json', '.launch/preflight-report.json']);
const PRODUCT_EXEMPT_PREFIXES = ['launch/', 'docs/', '.launch/', '.qa/', 'node_modules/'];
const isExemptPath = (f) => PRODUCT_EXEMPT_PREFIXES.some((p) => f === p.slice(0, -1) || f.startsWith(p));

function parseArgs(argv) {
  const args = { selfTest: false, checkLive: false, skipGit: false, dir: '.', config: null, out: null, spec: null };
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a === '--self-test') args.selfTest = true;
    else if (a === '--check-live') args.checkLive = true;
    else if (a === '--skip-git') args.skipGit = true;
    else if (a === '--dir' && argv[i + 1]) args.dir = argv[++i];
    else if (a === '--config' && argv[i + 1]) args.config = argv[++i];
    else if (a === '--out' && argv[i + 1]) args.out = argv[++i];
    else if (a === '--spec' && argv[i + 1]) args.spec = argv[++i];
  }
  return args;
}

function which(bin) {
  const r = spawnSync('which', [bin], { encoding: 'utf8' });
  return r.status === 0 ? r.stdout.trim() : null;
}

export function computeDocsTreeHash(rootDir) {
  const absRoot = resolve(rootDir);
  const files = [];
  const walk = (cur) => {
    for (const ent of readdirSync(cur, { withFileTypes: true })) {
      if (ent.name === '.git' || ent.name === 'node_modules') continue;
      const full = join(cur, ent.name);
      const rel = relative(absRoot, full).replace(/\\/g, '/');
      if (ent.isDirectory()) walk(full);
      else if (ent.isFile() && !EXCLUDED_TREE_FILES.has(rel)) files.push(rel);
    }
  };
  walk(absRoot);
  files.sort();
  const h = createHash('sha256');
  for (const rel of files) {
    h.update(rel);
    h.update('\0');
    h.update(readFileSync(join(absRoot, rel)));
    h.update('\0');
  }
  return { sha256: h.digest('hex'), file_count: files.length };
}

function collectShippableFiles(launchDir, filesCfg) {
  const out = new Map();
  const declared = [
    filesCfg.prfaq,
    filesCfg.manual,
    filesCfg.admin_onboarding,
    filesCfg.how_to_modify,
    filesCfg.guide_html,
    filesCfg.email_html,
    filesCfg.email_review_html,
    filesCfg.email_draft_eml,
    filesCfg.video_srt,
    filesCfg.video_index,
    ...(filesCfg.qr_assets || []),
  ].filter(Boolean);

  const addFile = (f) => {
    const p = resolve(launchDir, f);
    if (!existsSync(p) || !statSync(p).isFile()) return;
    const rel = relative(resolve(launchDir), p).replace(/\\/g, '/');
    if (EXCLUDED_TREE_FILES.has(rel)) return;
    const dot = p.lastIndexOf('.');
    const ext = dot >= 0 ? p.slice(dot).toLowerCase() : '';
    if (TEXT_EXTS.has(ext)) out.set(p, readFileSync(p, 'utf8'));
  };

  if (declared.length > 0) {
    for (const f of declared) addFile(f);
  } else {
    for (const ent of readdirSync(launchDir, { withFileTypes: true })) {
      if (ent.isFile()) addFile(ent.name);
    }
  }
  return out;
}

function scanRepoSecrets(launchDir) {
  const hits = [];
  const walk = (cur) => {
    for (const ent of readdirSync(cur, { withFileTypes: true })) {
      if (ent.name === '.git' || ent.name === 'node_modules' || ent.name === '.hyperframes') continue;
      const full = join(cur, ent.name);
      if (ent.isDirectory()) walk(full);
      else if (ent.isFile()) {
        const rel = relative(resolve(launchDir), full).replace(/\\/g, '/');
        if (EXCLUDED_TREE_FILES.has(rel)) continue;
        const dot = full.lastIndexOf('.');
        const ext = dot >= 0 ? full.slice(dot).toLowerCase() : '';
        if (!TEXT_EXTS.has(ext)) continue;
        const txt = readFileSync(full, 'utf8');
        const m = txt.match(SECRET_RE);
        if (m) hits.push(`${rel}: "${m[0]}"`);
      }
    }
  };
  walk(launchDir);
  return hits;
}

function stripHtmlCodeAndOnerror(fpath, text) {
  if (!/\.(?:html?|eml)$/i.test(fpath)) return text;
  return text
    .replace(/<style\b[^>]*>[\s\S]*?<\/style>/gi, ' ')
    .replace(/<script\b[^>]*>[\s\S]*?<\/script>/gi, ' ')
    .replace(/<!--[\s\S]*?-->/g, ' ')
    .replace(/\sonerror\s*=\s*(?:"[^"]*"|'[^']*')/gi, ' ');
}

function extractPdfText(pdfPath) {
  if (!which('pdftotext')) return { ok: false, skipped: 'pdftotext not installed', text: '' };
  const r = spawnSync('pdftotext', [pdfPath, '-'], { encoding: 'utf8', maxBuffer: 1 << 24 });
  return r.status === 0 ? { ok: true, text: r.stdout } : { ok: false, error: r.stderr, text: '' };
}

function checkPdfQrCodes(pdfPath, audience, owner) {
  const pdftoppm = which('pdftoppm');
  const zbarimg = which('zbarimg');
  if (!pdftoppm || !zbarimg) {
    const missing = !pdftoppm ? 'pdftoppm' : 'zbarimg';
    return {
      status: 'not_verified',
      reason: `${missing} not installed`,
      owner: owner || 'launch-owner',
      manual_check: 'Scan QR in PDF on phone and confirm URL matches base_url and audience',
    };
  }
  const tmp = mkdtempSync(join(tmpdir(), 'launch-qr-'));
  try {
    const r = spawnSync(pdftoppm, ['-png', '-r', '180', pdfPath, join(tmp, 'page')], { encoding: 'utf8' });
    if (r.status !== 0) return { status: 'fail', detail: `pdftoppm failed: ${r.stderr}` };
    const pages = readdirSync(tmp).filter((f) => f.endsWith('.png')).sort();
    const decoded = [];
    for (const pg of pages) {
      const z = spawnSync(zbarimg, ['--quiet', '--raw', join(tmp, pg)], { encoding: 'utf8' });
      if (z.status === 0 && z.stdout.trim()) {
        for (const line of z.stdout.trim().split(/\r?\n/)) decoded.push({ page: pg, value: line.trim() });
      }
    }
    const bad = decoded.filter((d) => LOCALHOST_RE.test(d.value) || (audience === 'public' && TAILNET_RE.test(d.value)));
    return bad.length
      ? { status: 'fail', detail: `Bad QR URL: ${bad.map((b) => `${b.page}:${b.value}`).join(', ')}` }
      : { status: 'pass', detail: `Decoded ${decoded.length} QR(s) across ${pages.length} PDF page(s)` };
  } finally {
    rmSync(tmp, { recursive: true, force: true });
  }
}

export function extractIndexCues(idxHtml) {
  const marked = idxHtml.match(/\/\*CUES\*\/(\[[\s\S]*?\])\/\*END\*\//);
  const plain = marked ? null : idxHtml.match(/\bconst\s+CUES\s*=\s*(\[[\s\S]*?\])\s*;/);
  const raw = marked ? marked[1] : plain ? plain[1] : null;
  if (!raw) return { ok: false, reason: 'missing CUES array in video_index' };
  try {
    return { ok: true, cues: JSON.parse(raw) };
  } catch {
    if (/[()`\\]|=>|\b(?:import|require|process|global|fetch|function|new)\b/.test(raw)) {
      return { ok: false, reason: 'unsafe expression in CUES array' };
    }
    try {
      const parsed = vm.runInNewContext(`(${raw})`, Object.create(null), { timeout: 100 });
      if (!Array.isArray(parsed)) return { ok: false, reason: 'CUES did not evaluate to an array' };
      return { ok: true, cues: parsed };
    } catch (e) {
      return { ok: false, reason: `unparseable CUES array: ${e.message}` };
    }
  }
}

function checkVideoAndSrt(cfg, launchDir, results) {
  const files = cfg.files || {};
  const webMp4 = files.video_web ? resolve(launchDir, files.video_web) : null;
  const srtPath = files.video_srt ? resolve(launchDir, files.video_srt) : null;
  const idxPath = files.video_index ? resolve(launchDir, files.video_index) : null;

  if (!webMp4 || !existsSync(webMp4)) {
    results.add('video-web-exists', false, `missing ${files.video_web || 'files.video_web'}`);
  } else {
    const mb = statSync(webMp4).size / (1024 * 1024);
    results.add('video-web-under-15mb', mb <= 15, `${mb.toFixed(2)} MB`);
    if (which('ffprobe')) {
      const pr = spawnSync('ffprobe', [
        '-v', 'error', '-show_entries', 'stream=codec_type,codec_name,width,height,r_frame_rate,sample_rate,channels', '-of', 'json', webMp4,
      ], { encoding: 'utf8' });
      if (pr.status === 0) {
        const streams = JSON.parse(pr.stdout).streams || [];
        const v = streams.find((s) => s.codec_type === 'video');
        const a = streams.find((s) => s.codec_type === 'audio');
        results.add('video-stream-1080p30', Boolean(v && v.width === 1920 && v.height === 1080 && v.r_frame_rate === '30/1'),
          v ? `${v.width}x${v.height}@${v.r_frame_rate}` : 'no video stream');
        results.add('audio-stream-48k-stereo', Boolean(a && Number(a.sample_rate) === 48000 && a.channels === 2),
          a ? `${a.sample_rate}Hz/${a.channels}ch` : 'no audio stream');
      }
    } else {
      results.skip('video-ffprobe', 'ffprobe not installed');
    }
    if (which('ffmpeg')) {
      const eb = spawnSync('ffmpeg', ['-hide_banner', '-nostats', '-i', webMp4, '-af', 'ebur128=peak=true', '-f', 'null', '-'], { encoding: 'utf8' });
      const sum = (eb.stderr || '').split('Summary:')[1] || '';
      const lufs = parseFloat((sum.match(/I:\s+(-?[\d.]+) LUFS/) || [])[1]);
      const tp = parseFloat((sum.match(/Peak:\s+(-?[\d.]+) dBFS/) || [])[1]);
      if (!Number.isNaN(lufs) && !Number.isNaN(tp)) {
        results.add('video-loudness-14lufs', Math.abs(lufs + 14) <= 0.6 && tp <= -1.0, `${lufs} LUFS, TP ${tp} dBFS`);
      }
    }
  }

  if (!srtPath || !existsSync(srtPath)) {
    results.add('srt-exists', false, `missing ${files.video_srt || 'files.video_srt'}`);
  } else {
    const raw = readFileSync(srtPath, 'utf8').trim();
    const blocks = raw ? raw.split(/\r?\n\r?\n/) : [];
    const toS = (t) => {
      const m = t.match(/(\d+):(\d+):(\d+),(\d+)/);
      return m ? +m[1] * 3600 + +m[2] * 60 + +m[3] + +m[4] / 1000 : NaN;
    };
    let ordered = blocks.length > 0;
    const cues = blocks.map((b) => {
      const l = b.split(/\r?\n/);
      const m = (l[1] || '').match(/(\S+)\s+-->\s+(\S+)/);
      if (!m) { ordered = false; return null; }
      return { s: toS(m[1]), e: toS(m[2]), t: l.slice(2).join(' ') };
    });
    for (let i = 0; i < cues.length; i++) {
      if (!cues[i] || Number.isNaN(cues[i].s) || cues[i].e <= cues[i].s || (i > 0 && cues[i].s < cues[i - 1].e)) {
        ordered = false;
      }
    }
    results.add('srt-ordered-cues', ordered, `${cues.length} cues`);
    if (files.video_index) {
      if (!idxPath || !existsSync(idxPath)) {
        results.add('srt-burned-cues-parity', false, `missing ${files.video_index}`);
      } else {
        const parsed = extractIndexCues(readFileSync(idxPath, 'utf8'));
        if (!parsed.ok) {
          results.add('srt-burned-cues-parity', false, parsed.reason);
        } else {
          const burned = parsed.cues;
          const parity = burned.length === cues.length && cues.every((c, i) =>
            c && Math.abs(c.s - Number(burned[i].s)) < 0.002 && Math.abs(c.e - Number(burned[i].e)) < 0.002 &&
            c.t.replace(/\s+/g, ' ') === String(burned[i].t || '').replace(/\s+/g, ' '));
          results.add('srt-burned-cues-parity', parity, `srt=${cues.length} html=${burned.length}`);
        }
      }
    }
  }
}

async function probeLiveUrls(cfg, results) {
  for (const url of cfg.links || []) {
    try {
      const res = await fetch(url, { redirect: 'manual' });
      const ok = res.status === 200 || (res.status >= 300 && res.status < 400);
      results.add(`live-link:${url}`, ok, `HTTP ${res.status}`);
    } catch (e) {
      results.add(`live-link:${url}`, false, e.message);
    }
  }
  const target = String(cfg.target_sha || '');
  for (const url of cfg.health_urls || []) {
    try {
      const res = await fetch(url);
      const txt = await res.text();
      let sha = '';
      try { const j = JSON.parse(txt); sha = j.git_sha || j.sha || j.commit || ''; } catch { /* plain text */ }
      const match = res.status === 200 && target.length >= 7 && (sha.startsWith(target.slice(0, 7)) || txt.includes(target.slice(0, 7)));
      results.add(`live-health:${url}`, match, `HTTP ${res.status} sha=${sha || 'n/a'}`);
    } catch (e) {
      results.add(`live-health:${url}`, false, e.message);
    }
  }
}

function findStaleProseShas(text, targetSha) {
  if (!targetSha || targetSha.length < 7) return [];
  const want = targetSha.toLowerCase();
  const hits = new Set();
  const patterns = [
    /\b(?:main|upstream\/main|master|HEAD|git_sha)\s*[@:=]\s*[`"]?([0-9a-f]{7,40})\b/gi,
    /\b(?:captured\s+from|roll\s+from|rolled\s+to)\s+[^\n()]{0,40}?(?:\(|`|\b)([0-9a-f]{7,40})\b/gi,
  ];
  for (const re of patterns) {
    let m;
    while ((m = re.exec(text)) !== null) {
      const sha = m[1].toLowerCase();
      if (!want.startsWith(sha.slice(0, 7)) && !sha.startsWith(want.slice(0, 7))) {
        hits.add(sha);
      }
    }
  }
  return [...hits];
}

export async function runPreflight({ dir, configPath = null, checkLive = false, skipGit = false, specDir = null }) {
  const launchDir = resolve(dir);
  const cfgFile = configPath ? resolve(configPath) : join(launchDir, 'launch.config.json');
  const cfg = existsSync(cfgFile) ? JSON.parse(readFileSync(cfgFile, 'utf8')) : { mode: 'mini', audience: 'public', files: {} };
  const mode = cfg.mode || 'mini';
  const audience = cfg.audience || 'public';
  const allowLocal = new Set((cfg.allow_local_urls_in || []).map((x) => x.replace(/\\/g, '/')));

  const checks = [];
  const skipped = [];
  const notVerified = [];
  const results = {
    add(name, ok, detail = '') { checks.push({ name, status: ok ? 'pass' : 'fail', detail }); },
    skip(name, reason) { skipped.push({ name, reason }); },
    notVerified(item) { notVerified.push(item); },
  };

  // 1. Deterministic docs_tree hash (excludes preflight-report.json)
  const tree = computeDocsTreeHash(launchDir);

  // 2. Zero product-path diff between target_sha and HEAD / main_ref / dirty tree
  if (!skipGit && cfg.target_sha) {
    const repoRoot = resolve(launchDir, cfg.repo_root || '.');
    try {
      const refs = ['HEAD'];
      if (cfg.main_ref) refs.push(cfg.main_ref);
      const drifted = new Set();
      for (const ref of refs) {
        const diffOut = execFileSync('git', ['-C', repoRoot, 'diff', '--name-only', cfg.target_sha, ref], { encoding: 'utf8' }).trim();
        for (const f of diffOut ? diffOut.split(/\r?\n/) : []) {
          if (!isExemptPath(f)) drifted.add(`${ref}:${f}`);
        }
      }
      const statusOut = execFileSync('git', ['-C', repoRoot, 'status', '--porcelain'], { encoding: 'utf8' }).trimEnd();
      for (const line of statusOut ? statusOut.split(/\r?\n/) : []) {
        const f = line.slice(3).replace(/^.* -> /, '');
        if (f && !isExemptPath(f)) drifted.add(`dirty:${f}`);
      }
      const arr = [...drifted];
      results.add('zero-product-diff-since-target-sha', arr.length === 0,
        arr.length ? `drifted: ${arr.slice(0, 6).join(', ')}` : `target_sha=${cfg.target_sha.slice(0, 8)} clean (${refs.join('+')})`);
    } catch (e) {
      results.add('zero-product-diff-since-target-sha', false, e.message);
    }
  } else {
    results.skip('zero-product-diff-since-target-sha', skipGit ? '--skip-git' : 'no target_sha');
  }

  // 3. Scan ONLY shippable artifacts for dummy/tailnet/prose-SHA, and repo-wide for secret keys/tokens
  const filesCfg = cfg.files || {};
  const shippable = collectShippableFiles(launchDir, filesCfg);

  if (filesCfg.guide_pdf) {
    const pdfPath = resolve(launchDir, filesCfg.guide_pdf);
    const pdfOk = existsSync(pdfPath) && statSync(pdfPath).size > 1000;
    results.add('guide-pdf-exists', pdfOk, pdfPath);
    if (pdfOk) {
      const ext = extractPdfText(pdfPath);
      if (ext.ok) shippable.set(pdfPath, ext.text);
      else results.skip('pdf-text-scan', ext.skipped || ext.error);
      const qr = checkPdfQrCodes(pdfPath, audience, cfg.owner);
      if (qr.status === 'not_verified') results.notVerified({ check: 'pdf-qr-decode', reason: qr.reason, owner: qr.owner, manual_check: qr.manual_check });
      else results.add('pdf-qr-decode', qr.status === 'pass', qr.detail);
    }
  }

  const badUrlHits = [];
  const badDummyHits = [];
  const staleShaHits = [];
  const proseTargets = new Set(
    [filesCfg.prfaq, filesCfg.manual, filesCfg.guide_html, filesCfg.guide_pdf, filesCfg.email_html, filesCfg.email_review_html]
      .filter(Boolean).map((p) => resolve(launchDir, p)),
  );
  for (const [fpath, rawText] of shippable.entries()) {
    const rel = relative(launchDir, fpath).replace(/\\/g, '/');
    const text = stripHtmlCodeAndOnerror(fpath, rawText);
    const isAllowLocal = allowLocal.has(rel);
    if (!isAllowLocal && LOCALHOST_RE.test(text)) badUrlHits.push(`${rel}: localhost/127.0.0.1`);
    if (audience === 'public' && TAILNET_RE.test(text)) badUrlHits.push(`${rel}: tailnet URL in public launch`);
    const dm = text.match(DUMMY_RE);
    if (dm) badDummyHits.push(`${rel}: "${dm[0]}"`);
    if (proseTargets.has(fpath) && cfg.target_sha) {
      const stale = findStaleProseShas(text, cfg.target_sha);
      if (stale.length) staleShaHits.push(`${rel}: ${stale.join(',')}`);
    }
  }
  const secretHits = scanRepoSecrets(launchDir);
  results.add(`audience-url-hygiene(${audience})`, badUrlHits.length === 0, badUrlHits.join('; '));
  results.add('zero-dummy-or-secret-tokens', badDummyHits.length === 0 && secretHits.length === 0, [...badDummyHits, ...secretHits].join('; '));
  if (cfg.target_sha && proseTargets.size > 0) {
    results.add('prose-sha-freshness', staleShaHits.length === 0, staleShaHits.join('; '));
  }

  // 4. PR/FAQ promise-to-qa-walk mapping
  const promises = cfg.prfaq_promises || [];
  if (promises.length > 0) {
    const qaPath = cfg.qa_walk_report ? resolve(launchDir, cfg.qa_walk_report) : null;
    const qa = qaPath && existsSync(qaPath) ? JSON.parse(readFileSync(qaPath, 'utf8')) : null;
    const stepItems = qa?.steps || qa?.results || [];
    const passedSteps = new Set([
      ...stepItems.filter((s) => s.status === 'passed' || s.passed === true).map((s) => s.id || s.step_id),
      ...(qa?.passed_steps || []),
    ].filter(Boolean));
    const shaOk = !cfg.target_sha || !qa?.commit_sha || String(qa.commit_sha).startsWith(String(cfg.target_sha).slice(0, 7));
    const unmapped = [];
    for (const pr of promises) {
      if (pr.status === 'coming') continue;
      if (!pr.qa_step_id || !qa || qa.failed > 0 || !shaOk || !passedSteps.has(pr.qa_step_id)) {
        unmapped.push(pr.id || pr.claim || 'unnamed');
      }
    }
    results.add('prfaq-promises-mapped', unmapped.length === 0,
      unmapped.length ? `unmapped/failing: ${unmapped.join(', ')}` : `${promises.length} promise(s) mapped`);
  }

  // 4b. Stage 5 Statistical Proof Claim Gate (scans ALL shippable files + guide_pdf)
  const COMP_W = '(?:cut|cuts|cutting|reduce[sd]?|reducing|reduction|improv(?:e[sd]?|ing)|drop(?:s|ped|ping)?|fell|fall(?:s|ing)?|rose|ris(?:e[sd]?|ing)|shrank|shrink(?:s|ing)?|boost(?:s|ed|ing)?|increas(?:e[sd]?|ing)|lower(?:s|ed|ing)?|sav(?:e[sd]?|ing)|faster|quicker|slower|fewer|better|halved|doubled|tripled)';
  const METRIC_N = '(?:\\d+(?:\\.\\d+)?\\s*(?:%|percent)|\\d+(?:\\.\\d+)?x|(?:Rs\\.?|INR|₹|\\$)\\s*[\\d,]+(?:\\.\\d+)?)';
  const CLAIM_A = new RegExp(`\\b${COMP_W}\\b[\\s\\S]{0,50}?${METRIC_N}`, 'i');
  const CLAIM_B = new RegExp(`${METRIC_N}[\\s\\S]{0,50}?\\b${COMP_W}\\b`, 'i');
  const CLAIM_DIR_NUM = /\b(?:down|up|less|more)\s+(?:by\s+)?(?:\d+(?:\.\d+)?\s*(?:%|percent)|(?:Rs\.?|INR|₹|\$)\s*[\d,]+(?:\.\d+)?)|\b\d+(?:\.\d+)?\s*(?:%|percent)\s+(?:less|more)\b/i;
  const CLAIM_FROM_TO = /\b(?:went|dropped|fell|rose|cut|reduced|improved|moved|shifted)\s+from\s+\d+(?:\.\d+)?%?\s+to\s+\d+(?:\.\d+)?%?(?:\s*(?:minutes?|mins?|hours?|hrs?|days?|seconds?|secs?|%|percent))?/i;
  const CLAIM_MULT = /\b(?:twice\s+as\s+(?:fast|quick)|(?:halved|doubled|tripled)\s+(?:turnaround|waits?|wait time|time|errors?|defects?|steps?|costs?|visits?|latency|throughput|capacity|load|clicks?))\b/i;
  const CLAIM_TIME_SAVED = /\b(?:sav(?:e[sd]?|ing)|cut(?:s|ting)?|reduc(?:e[sd]?|ing))\s+(?:about\s+|over\s+|nearly\s+)?\d+(?:\.\d+)?\s*(?:hours?|hrs?|minutes?|mins?|days?|weeks?|seconds?|secs?)\b/i;
  const CLAIM_FRAC = /\b(?:dropped|fell|cut|reduced|down|lowered|shrank|slashed)\s+(?:by\s+)?(?:a\s+third|a\s+quarter|one[- ]third|one[- ]quarter|half)\b/i;
  const INNOCENT_RE = /\b(?:below|under)\s+\d+(?:\.\d+)?%\s*,?\s*continue\b|\b\d+(?:\.\d+)?%\s+opacity\b|\bup\s+to\s+\d+(?:\.\d+)?\s*(?:%|percent)\b|\b(?:more|less)\s+than\s+\d+(?:\.\d+)?\s*(?:%|percent)\b|\b\d+(?:\.\d+)?\s*(?:%|percent)\s+or\s+(?:more|less)\b|\b(?:Rs\.?|INR|₹|\$)\s*[\d,]+(?:\.\d+)?\s+or\s+(?:more|less)\b|>\s*\d+(?:\.\d+)?%\s+count-drop/i;
  const CAVEAT_RE = /\bpilot\s*(?:—|–|-|:)\s*baseline\s+pending\b/i;

  const decodeEmlBase64 = (raw) => {
    const out = [];
    const blocks = raw.split(/\r?\n\r?\n/);
    for (let i = 0; i < blocks.length; i++) {
      const b = blocks[i];
      if (/content-transfer-encoding:\s*base64/i.test(b) && i + 1 < blocks.length) {
        try {
          const b64 = blocks[i + 1].replace(/\s+/g, '');
          if (/^[A-Za-z0-9+/=]{16,}$/.test(b64)) {
            out.push(Buffer.from(b64, 'base64').toString('utf8'));
            continue;
          }
        } catch { /* fall through */ }
      }
      out.push(b);
    }
    return out.join('\n\n');
  };

  const claimScanExts = new Set(['.md', '.html', '.htm', '.eml', '.srt', '.txt', '.pdf']);
  const unprovedClaims = [];
  let scannedClaimDocs = 0;
  for (const [fpath, rawText] of shippable.entries()) {
    const ext = fpath.slice(fpath.lastIndexOf('.')).toLowerCase();
    if (!claimScanExts.has(ext)) continue;
    scannedClaimDocs++;
    const rel = relative(launchDir, fpath).replace(/\\/g, '/');
    const prepped = ext === '.eml' ? decodeEmlBase64(rawText) : rawText;
    const cleanText = stripHtmlCodeAndOnerror(fpath, prepped).replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ').trim();
    const sentences = cleanText.split(/(?<=[.!?])\s+|\s*\|\s*/);
    for (const s of sentences) {
      const cleaned = s.replace(INNOCENT_RE, ' ');
      const hit = CLAIM_A.test(cleaned) || CLAIM_B.test(cleaned) || CLAIM_DIR_NUM.test(cleaned) || CLAIM_FROM_TO.test(cleaned) || CLAIM_MULT.test(cleaned) || CLAIM_TIME_SAVED.test(cleaned) || CLAIM_FRAC.test(cleaned);
      if (hit && !CAVEAT_RE.test(s)) {
        unprovedClaims.push(`${rel}: "${s.trim().slice(0, 90)}"`);
      }
    }
  }
  if (unprovedClaims.length > 0) {
    // C3: when --spec is given, use ONLY that spec's .qa/dmaic-report.json (no repo fallback!)
    const dmaicCandidates = specDir
      ? [resolve(specDir, '.qa/dmaic-report.json')]
      : [
          cfg.dmaic_report ? resolve(launchDir, cfg.dmaic_report) : null,
          resolve(launchDir, '.qa/dmaic-report.json'),
          resolve(launchDir, '../.qa/dmaic-report.json'),
        ].filter(Boolean);
    const dmaicPath = dmaicCandidates.find((p) => existsSync(p)) || null;
    let dmaicOk = false;
    let dmaicReason = 'missing dmaic-report.json';
    let dmaicWarns = [];
    if (dmaicPath) {
      try {
        const d = JSON.parse(readFileSync(dmaicPath, 'utf8'));
        const validCmd = d.command === 'compare' || d.command === 'proportions';
        const validBetter = d.better === 'lower' || d.better === 'higher';
        const validCi = Array.isArray(d.ci_95)
          && d.ci_95.length === 2
          && d.ci_95.every((v) => typeof v === 'number' && Number.isFinite(v))
          && d.ci_95[0] <= d.ci_95[1];
        const ciAgrees = validCi && ((d.better === 'lower' && d.ci_95[1] < 0) || (d.better === 'higher' && d.ci_95[0] > 0));
        const validSha = typeof d.data_sha256 === 'string' && /^[0-9a-f]{64}$/i.test(d.data_sha256);
        dmaicOk = d.verdict === 'IMPROVED'
          && validCmd
          && validBetter
          && Number.isInteger(d.n_pre) && d.n_pre >= 20
          && Number.isInteger(d.n_post) && d.n_post >= 20
          && typeof d.alpha === 'number' && d.alpha > 0 && d.alpha <= 0.05
          && d.p90_regressed === false
          && d.zero_variance === false
          && ciAgrees
          && validSha;
        if (d.autocorr_warn === true) dmaicWarns.push('AUTOCORR_WARN');
        if (d.p90_inconclusive === true) dmaicWarns.push('P90_INCONCLUSIVE');
        if (!dmaicOk) {
          dmaicReason = `verdict=${d.verdict || 'missing'} better=${d.better} ci=${JSON.stringify(d.ci_95)} n=${d.n_pre}/${d.n_post} alpha=${d.alpha} p90_regressed=${d.p90_regressed} zero_variance=${d.zero_variance}`;
        }
      } catch (e) {
        dmaicReason = `invalid dmaic-report.json: ${e.message}`;
      }
    }
    const warnSuffix = dmaicWarns.length ? ` [WARN: ${dmaicWarns.join(', ')}]` : '';
    results.add('stage5-claim-gate', dmaicOk,
      dmaicOk ? `verified ${unprovedClaims.length} claim(s) via ${relative(launchDir, dmaicPath)}${warnSuffix}` : `${dmaicReason} (${unprovedClaims[0]})`);
  } else if (scannedClaimDocs > 0) {
    results.add('stage5-claim-gate', true, 'no unproved comparative claims');
  }

  // 5. Email 600px layout + DRAFT safety
  if (filesCfg.email_html) {
    const ep = resolve(launchDir, filesCfg.email_html);
    const html = existsSync(ep) ? readFileSync(ep, 'utf8') : '';
    results.add('email-html-600px-table', html.length > 0 && /width="600"|max-width:\s*600px/.test(html), ep);
  }
  if (filesCfg.email_draft_eml) {
    const dp = resolve(launchDir, filesCfg.email_draft_eml);
    const eml = existsSync(dp) ? readFileSync(dp, 'utf8') : '';
    results.add('team-eml-marked-draft', eml.length > 0 && /^X-Status:\s*DRAFT\b/im.test(eml), dp);
  }

  // 6. Full-mode gates: music licence + video/SRT
  if (mode === 'full') {
    const lic = cfg.music_licence;
    const validUse = new Set(['internal-only', 'licensed', 'royalty-free-verified']);
    const licFile = lic?.file ? resolve(launchDir, lic.file) : null;
    const licOk = Boolean(lic && validUse.has(lic.permitted_use) && lic.source && licFile && existsSync(licFile));
    results.add('full-music-licence', licOk, licOk ? `${lic.permitted_use} (${lic.file})` : 'missing music_licence or licence file');
    checkVideoAndSrt(cfg, launchDir, results);
  }

  if (checkLive) await probeLiveUrls(cfg, results);

  const failed = checks.filter((c) => c.status === 'fail');
  return {
    mode,
    audience,
    target_sha: cfg.target_sha || null,
    docs_tree: tree,
    passed: checks.filter((c) => c.status === 'pass').length,
    failed: failed.length,
    skipped,
    not_verified: notVerified,
    checks,
  };
}

async function runSelfTest() {
  const base = mkdtempSync(join(tmpdir(), 'launch-preflight-test-'));
  const cases = [];
  const assert = (name, ok, detail = '') => {
    cases.push({ name, ok, detail });
    console.log(`${ok ? 'PASS' : 'FAIL'}  ${name}${detail ? ' :: ' + detail : ''}`);
  };
  try {
    // Fixture A: tailnet URL in public vs internal + director/ exemption
    const dirA = join(base, 'case-a');
    mkdirSync(join(dirA, 'director'), { recursive: true });
    writeFileSync(join(dirA, 'director/CAPTURE-PLAN.md'), 'Delete prod.cookie; note .invalid synthetic user.\n');
    writeFileSync(join(dirA, 'HELP-MANUAL.md'), `Open https://app.internal-demo.${'ts'}.${'net'}/ for ops.\n`);
    writeFileSync(join(dirA, 'team-rollout-email.html'), '<table width="600"><tr><td>Hi</td></tr></table>');
    writeFileSync(join(dirA, 'launch.config.json'), JSON.stringify({ mode: 'mini', audience: 'public', files: { manual: 'HELP-MANUAL.md', email_html: 'team-rollout-email.html' } }));
    const resAPub = await runPreflight({ dir: dirA, skipGit: true });
    assert('a1-tailnet-fails-in-public', resAPub.checks.some((c) => c.name === 'audience-url-hygiene(public)' && c.status === 'fail'));
    assert('a3-director-docs-no-false-positive', resAPub.checks.some((c) => c.name === 'zero-dummy-or-secret-tokens' && c.status === 'pass'));

    writeFileSync(join(dirA, 'launch.config.json'), JSON.stringify({ mode: 'mini', audience: 'internal', files: { manual: 'HELP-MANUAL.md', email_html: 'team-rollout-email.html' } }));
    const resAInt = await runPreflight({ dir: dirA, skipGit: true });
    assert('a2-tailnet-passes-in-internal', resAInt.checks.some((c) => c.name === 'audience-url-hygiene(internal)' && c.status === 'pass'));

    // Fixture B: dummy tokens fail in shippable PR-FAQ, repo-wide link_token= fails even inside director/
    const dirB = join(base, 'case-b');
    mkdirSync(join(dirB, 'director'), { recursive: true });
    writeFileSync(join(dirB, 'PR-FAQ.md'), 'Quote: TBD — [awaiting live web capture] at example.com\n');
    writeFileSync(join(dirB, 'launch.config.json'), JSON.stringify({ mode: 'mini', audience: 'public', files: { prfaq: 'PR-FAQ.md' } }));
    const resB = await runPreflight({ dir: dirB, skipGit: true });
    assert('b1-dummy-tokens-fail', resB.checks.some((c) => c.name === 'zero-dummy-or-secret-tokens' && c.status === 'fail'));
    writeFileSync(join(dirB, 'PR-FAQ.md'), 'Clean shipped PR-FAQ.\n');
    writeFileSync(join(dirB, 'director/leaked.txt'), 'https://x.test/#/set-password?link_token=secret123\n');
    const resBSec = await runPreflight({ dir: dirB, skipGit: true });
    assert('b2-secret-token-fails-repo-wide', resBSec.checks.some((c) => c.name === 'zero-dummy-or-secret-tokens' && c.status === 'fail'));

    // Fixture C: unmapped PR/FAQ promise fails; mapped + coming pass
    const dirC = join(base, 'case-c');
    mkdirSync(dirC, { recursive: true });
    writeFileSync(join(dirC, 'qa-walk-report.json'), JSON.stringify({ failed: 0, steps: [{ id: 'step-login', status: 'passed' }] }));
    writeFileSync(join(dirC, 'launch.config.json'), JSON.stringify({
      mode: 'mini', audience: 'public', qa_walk_report: 'qa-walk-report.json',
      prfaq_promises: [{ id: 'p1', claim: 'Unmapped claim' }],
    }));
    const resCFail = await runPreflight({ dir: dirC, skipGit: true });
    assert('c1-unmapped-prfaq-promise-fails', resCFail.checks.some((c) => c.name === 'prfaq-promises-mapped' && c.status === 'fail'));
    writeFileSync(join(dirC, 'launch.config.json'), JSON.stringify({
      mode: 'mini', audience: 'public', qa_walk_report: 'qa-walk-report.json',
      prfaq_promises: [{ id: 'p1', qa_step_id: 'step-login' }, { id: 'p2', status: 'coming' }],
    }));
    const resCPass = await runPreflight({ dir: dirC, skipGit: true });
    assert('c2-mapped-and-coming-pass', resCPass.checks.some((c) => c.name === 'prfaq-promises-mapped' && c.status === 'pass'));

    // Fixture D: missing music licence file fails in full mode
    const dirD = join(base, 'case-d');
    mkdirSync(dirD, { recursive: true });
    writeFileSync(join(dirD, 'launch.config.json'), JSON.stringify({
      mode: 'full', audience: 'public',
      music_licence: { track: 'Score', source: 'score.py', permitted_use: 'licensed', file: 'MISSING-LICENCE.md' },
    }));
    const resD = await runPreflight({ dir: dirD, skipGit: true });
    assert('d-missing-music-licence-fails-full', resD.checks.some((c) => c.name === 'full-music-licence' && c.status === 'fail'));

    // Fixture E: docs_tree hash excludes preflight-report.json
    const h1 = computeDocsTreeHash(dirA).sha256;
    writeFileSync(join(dirA, 'preflight-report.json'), '{"changed":true}\n');
    mkdirSync(join(dirA, '.launch'), { recursive: true });
    writeFileSync(join(dirA, '.launch/preflight-report.json'), '{"changed":true}\n');
    const h2 = computeDocsTreeHash(dirA).sha256;
    writeFileSync(join(dirA, 'HELP-MANUAL.md'), 'Updated manual.\n');
    const h3 = computeDocsTreeHash(dirA).sha256;
    assert('e-docs-tree-excludes-report-json', h1 === h2 && h1 !== h3, `h1=${h1.slice(0, 8)} h2=${h2.slice(0, 8)} h3=${h3.slice(0, 8)}`);

    // Fixture F: git diff target_sha vs main_ref catches drift even when HEAD == target_sha
    const repoF = join(base, 'repo-f');
    mkdirSync(join(repoF, 'src'), { recursive: true });
    execFileSync('git', ['init', '-b', 'main', repoF]);
    execFileSync('git', ['-C', repoF, 'config', 'user.email', 'test@example.invalid']);
    execFileSync('git', ['-C', repoF, 'config', 'user.name', 'Test']);
    writeFileSync(join(repoF, 'src/app.js'), 'export const v = 1;\n');
    execFileSync('git', ['-C', repoF, 'add', '.']);
    execFileSync('git', ['-C', repoF, 'commit', '-m', 'v1']);
    const sha1 = execFileSync('git', ['-C', repoF, 'rev-parse', 'HEAD'], { encoding: 'utf8' }).trim();
    execFileSync('git', ['-C', repoF, 'checkout', '-b', 'feature']);
    execFileSync('git', ['-C', repoF, 'checkout', 'main']);
    writeFileSync(join(repoF, 'src/app.js'), 'export const v = 2;\n');
    execFileSync('git', ['-C', repoF, 'commit', '-am', 'v2 on main']);
    execFileSync('git', ['-C', repoF, 'checkout', 'feature']);
    mkdirSync(join(repoF, 'launch'), { recursive: true });
    writeFileSync(join(repoF, 'launch/launch.config.json'), JSON.stringify({
      mode: 'mini', audience: 'public', repo_root: '..', target_sha: sha1, main_ref: 'main', files: {},
    }));
    const resF = await runPreflight({ dir: join(repoF, 'launch') });
    assert('f-main-ref-product-drift-fails', resF.checks.some((c) => c.name === 'zero-product-diff-since-target-sha' && c.status === 'fail'));

    // Fixture G: unquoted JS const CUES = [{ s: ... }] parity + stale prose SHA check
    const dirG = join(base, 'case-g');
    mkdirSync(dirG, { recursive: true });
    writeFileSync(join(dirG, 'guide.html'), '<p>Compiled from main @ deadbeef (ec2cc59354b7)</p>');
    writeFileSync(join(dirG, 'video.srt'), '1\n00:00:00,250 --> 00:00:02,400\nHello world.\n');
    writeFileSync(join(dirG, 'index.html'), '<script>const CUES = [{ s: 0.25, e: 2.40, t: "Hello world." }];</script>');
    writeFileSync(join(dirG, 'LICENCE.md'), 'Royalty-free\n');
    writeFileSync(join(dirG, 'video-web.mp4'), Buffer.alloc(1024));
    writeFileSync(join(dirG, 'launch.config.json'), JSON.stringify({
      mode: 'full', audience: 'public', target_sha: '0f876856160c',
      music_licence: { track: 'T', source: 's.mp3', permitted_use: 'royalty-free-verified', file: 'LICENCE.md' },
      files: { guide_html: 'guide.html', video_web: 'video-web.mp4', video_srt: 'video.srt', video_index: 'index.html' },
    }));
    const resG = await runPreflight({ dir: dirG, skipGit: true });
    assert('g1-unquoted-js-cues-pass', resG.checks.some((c) => c.name === 'srt-burned-cues-parity' && c.status === 'pass'));
    assert('g2-stale-prose-sha-fails', resG.checks.some((c) => c.name === 'prose-sha-freshness' && c.status === 'fail'));

    // Fixture H: Stage 5 statistical proof claim gate (N3, C2-residual, N4)
    const dirH = join(base, 'case-h');
    mkdirSync(dirH, { recursive: true });
    writeFileSync(join(dirH, 'PR-FAQ.md'), 'FieldApp cut turnaround\nby 42%.\n');
    writeFileSync(join(dirH, 'launch.config.json'), JSON.stringify({
      mode: 'mini', audience: 'public', dmaic_report: 'dmaic-report.json', files: { prfaq: 'PR-FAQ.md' },
    }));
    const resH1 = await runPreflight({ dir: dirH, skipGit: true });
    assert('h1-cross-line-unproved-claim-fails', resH1.checks.some((c) => c.name === 'stage5-claim-gate' && c.status === 'fail'));

    // Loose "target" must NOT exempt; exact "pilot — baseline pending" MUST pass
    writeFileSync(join(dirH, 'PR-FAQ.md'), 'Target: FieldApp cut turnaround by 42%.\n');
    const resH1b = await runPreflight({ dir: dirH, skipGit: true });
    assert('h1b-loose-target-still-fails', resH1b.checks.some((c) => c.name === 'stage5-claim-gate' && c.status === 'fail'));

    writeFileSync(join(dirH, 'PR-FAQ.md'), 'FieldApp cut turnaround by 42% (pilot — baseline pending).\n');
    const resH2 = await runPreflight({ dir: dirH, skipGit: true });
    assert('h2-pilot-baseline-pending-passes', resH2.checks.some((c) => c.name === 'stage5-claim-gate' && c.status === 'pass'));

    // M6: "saves 12 hours" and word fractions ("dropped by a third") must FAIL without report/caveat
    writeFileSync(join(dirH, 'PR-FAQ.md'), 'Tool saves 12 hours per feature.\n');
    const resH2c = await runPreflight({ dir: dirH, skipGit: true });
    assert('h10a-saves-hours-caught', resH2c.checks.some((c) => c.name === 'stage5-claim-gate' && c.status === 'fail'));
    writeFileSync(join(dirH, 'PR-FAQ.md'), 'Rework dropped by a third.\n');
    const resH2d = await runPreflight({ dir: dirH, skipGit: true });
    assert('h10b-word-fraction-caught', resH2d.checks.some((c) => c.name === 'stage5-claim-gate' && c.status === 'fail'));

    // Split HTML tags, .eml currency claim, halved noun, and 3.5h-before-42% decimal spacing
    const validDmaic = {
      command: 'compare', better: 'lower', verdict: 'IMPROVED', alpha: 0.05,
      n_pre: 25, n_post: 25, ci_95: [-5.1, -2.3], data_sha256: 'a'.repeat(64),
      commit: null, p90_regressed: false, zero_variance: false, autocorr_warn: false,
    };
    writeFileSync(join(dirH, 'PR-FAQ.md'), 'Cut from 3.5 hours by 42% and halved turnaround.\n');
    writeFileSync(join(dirH, 'guide.html'), '<style>/* cut 99% */ .a{opacity:87%}</style><div>42%</div><div>faster</div>');
    writeFileSync(join(dirH, 'draft.eml'), 'X-Status: DRAFT\n\nSaved Rs 15,000/day across sites.\n');
    writeFileSync(join(dirH, 'launch.config.json'), JSON.stringify({
      mode: 'mini', audience: 'public', dmaic_report: 'dmaic-report.json',
      files: { prfaq: 'PR-FAQ.md', guide_html: 'guide.html', email_draft_eml: 'draft.eml' },
    }));
    const resH2b = await runPreflight({ dir: dirH, skipGit: true });
    assert('h2b-eml-and-split-html-and-rs-halved-caught', resH2b.checks.some((c) => c.name === 'stage5-claim-gate' && c.status === 'fail'));

    writeFileSync(join(dirH, 'dmaic-report.json'), JSON.stringify(validDmaic));
    const resH3 = await runPreflight({ dir: dirH, skipGit: true });
    assert('h3-valid-improved-report-passes', resH3.checks.some((c) => c.name === 'stage5-claim-gate' && c.status === 'pass'));

    // C2-residual: REGRESSED or wrong-sign CI [+1, +2] for better="lower" must fail
    writeFileSync(join(dirH, 'dmaic-report.json'), JSON.stringify({ ...validDmaic, verdict: 'REGRESSED' }));
    const resH4 = await runPreflight({ dir: dirH, skipGit: true });
    assert('h4-regressed-report-fails', resH4.checks.some((c) => c.name === 'stage5-claim-gate' && c.status === 'fail'));

    writeFileSync(join(dirH, 'dmaic-report.json'), JSON.stringify({ ...validDmaic, ci_95: [1.0, 2.0] }));
    const resH5 = await runPreflight({ dir: dirH, skipGit: true });
    assert('h5-ci-disagrees-with-better-fails', resH5.checks.some((c) => c.name === 'stage5-claim-gate' && c.status === 'fail'));

    // Innocent prose ("below 80%, continue", "87% opacity", CSS comment) must NOT require dmaic-report.json
    rmSync(join(dirH, 'dmaic-report.json'));
    writeFileSync(join(dirH, 'PR-FAQ.md'), 'If disk stays below 80%, continue normal runs.\n');
    writeFileSync(join(dirH, 'guide.html'), '<!-- reduced by 90% -->\n<style>.x { width: 50%; /* cut by 50% */ }</style><p>Badge renders at 87% opacity.</p>');
    writeFileSync(join(dirH, 'draft.eml'), 'X-Status: DRAFT\n\nAll systems live.\n');
    const resH6 = await runPreflight({ dir: dirH, skipGit: true });
    assert('h6-innocent-prose-and-css-ignored', resH6.checks.some((c) => c.name === 'stage5-claim-gate' && c.status === 'pass'));

    // N4: --spec <dir> resolves <spec>/.qa/dmaic-report.json automatically
    const specH = join(base, 'spec-h');
    mkdirSync(join(specH, '.qa'), { recursive: true });
    writeFileSync(join(specH, '.qa/dmaic-report.json'), JSON.stringify(validDmaic));
    writeFileSync(join(dirH, 'PR-FAQ.md'), 'Saved Rs 15,000/day.\n');
    writeFileSync(join(dirH, 'launch.config.json'), JSON.stringify({
      mode: 'mini', audience: 'public', files: { prfaq: 'PR-FAQ.md' },
    }));
    const resH7 = await runPreflight({ dir: dirH, skipGit: true, specDir: specH });
    assert('h7-spec-dir-resolves-dmaic-report', resH7.checks.some((c) => c.name === 'stage5-claim-gate' && c.status === 'pass'));

    // C3: --spec with missing report MUST NOT fall back to repo/.qa/dmaic-report.json
    const emptySpecH = join(base, 'spec-empty');
    mkdirSync(emptySpecH, { recursive: true });
    mkdirSync(join(dirH, '.qa'), { recursive: true });
    writeFileSync(join(dirH, '.qa/dmaic-report.json'), JSON.stringify(validDmaic));
    const resH8 = await runPreflight({ dir: dirH, skipGit: true, specDir: emptySpecH });
    assert('h8-spec-ignores-unrelated-repo-report', resH8.checks.some((c) => c.name === 'stage5-claim-gate' && c.status === 'fail'));
    rmSync(join(dirH, '.qa/dmaic-report.json'));

    // N3: ordinary sentences pass; missed verbs & base64 .eml body caught
    writeFileSync(join(dirH, 'PR-FAQ.md'), 'Uptime is more than 99.9%. Files up to 50% of quota are allowed. The app costs Rs 500 or less.\n');
    writeFileSync(join(dirH, 'draft.eml'), 'X-Status: DRAFT\n\nAll normal.\n');
    const resH9a = await runPreflight({ dir: dirH, skipGit: true });
    assert('h9a-ordinary-bounds-sentences-pass', resH9a.checks.some((c) => c.name === 'stage5-claim-gate' && c.status === 'pass'));
    for (const badTxt of ['Turnaround fell 42%.', 'Queue shrank by 42%.', 'Went from 40 to 23 minutes.', '42% better.', 'Boosted throughput by 30%.', 'Twice as fast.']) {
      writeFileSync(join(dirH, 'PR-FAQ.md'), badTxt + '\n');
      const r = await runPreflight({ dir: dirH, skipGit: true });
      if (!r.checks.some((c) => c.name === 'stage5-claim-gate' && c.status === 'fail')) {
        assert(`h9b-missed-claim`, false, badTxt);
      }
    }
    const b64Body = Buffer.from('Turnaround fell 42% after launch.').toString('base64');
    writeFileSync(join(dirH, 'PR-FAQ.md'), 'All normal.\n');
    writeFileSync(join(dirH, 'draft.eml'), `X-Status: DRAFT\nContent-Transfer-Encoding: base64\n\n${b64Body}\n`);
    writeFileSync(join(dirH, 'launch.config.json'), JSON.stringify({ mode: 'mini', audience: 'public', files: { prfaq: 'PR-FAQ.md', email_draft_eml: 'draft.eml' } }));
    const resH9b = await runPreflight({ dir: dirH, skipGit: true });
    assert('h9b-verbs-and-base64-eml-caught', resH9b.checks.some((c) => c.name === 'stage5-claim-gate' && c.status === 'fail'));

    const fails = cases.filter((c) => !c.ok).length;
    console.log(`\nself-test: ${cases.length - fails} passed, ${fails} failed`);
    return fails === 0 ? 0 : 1;
  } finally {
    rmSync(base, { recursive: true, force: true });
  }
}

const isMain = process.argv[1] && resolve(process.argv[1]) === resolve(new URL(import.meta.url).pathname);
if (isMain) {
  const args = parseArgs(process.argv.slice(2));
  if (args.selfTest) {
    process.exit(await runSelfTest());
  }
  const report = await runPreflight({ dir: args.dir, configPath: args.config, checkLive: args.checkLive, skipGit: args.skipGit, specDir: args.spec });
  if (args.out) {
    mkdirSync(dirname(resolve(args.out)), { recursive: true });
    writeFileSync(resolve(args.out), JSON.stringify(report, null, 2) + '\n');
  }
  for (const c of report.checks) {
    console.log(`${c.status.toUpperCase().padEnd(4)}  ${c.name}${c.detail ? ' :: ' + c.detail : ''}`);
  }
  for (const n of report.not_verified || []) {
    console.log(`NOT_VERIFIED  ${n.check} :: ${n.reason} (owner: ${n.owner})`);
  }
  for (const s of report.skipped) {
    console.log(`SKIP  ${s.name} :: ${s.reason}`);
  }
  console.log(`\ndocs_tree=${report.docs_tree.sha256} (${report.docs_tree.file_count} files) | ${report.passed} passed, ${report.failed} failed, ${(report.not_verified || []).length} not_verified`);
  process.exit(report.failed === 0 ? 0 : 1);
}
