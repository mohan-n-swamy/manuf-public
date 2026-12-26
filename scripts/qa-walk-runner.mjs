#!/usr/bin/env node
/**
 * Generic data-driven Click-by-Click QA runner (qa-walk).
 *
 * Usage:
 *   qa-walk-runner.mjs <manifest.json> [--repo <dir>] [--report <path>] [--shots <dir>]
 *                      [--validate-only] [--replay-traces <traces.json>] [--retries 1]
 *
 * Exit codes:
 *   0  PASS (live run computed_grade >= A, or --validate-only with 0 static violations)
 *   1  FAIL (defects, flaky step, un-allowlisted browser script, coverage gap, or P0 not_verified)
 *   2  Usage or runtime error
 */
import { execFileSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { existsSync, mkdirSync, readdirSync, readFileSync, statSync, writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const SWEEP_PY = [
  path.resolve(HERE, '../viewport-audit/sweep.py'),
  path.resolve(HERE, '../skills/manuf-qa/viewport-audit/sweep.py'),
  path.resolve(HERE, '../../manuf-qa/viewport-audit/sweep.py'),
].find((p) => existsSync(p)) || path.resolve(HERE, '../viewport-audit/sweep.py');

const FORBIDDEN_DSL_KEYS = new Set([
  'if', 'else', 'elif', 'for', 'while', 'loop', 'switch', 'case',
  'eval', 'code', 'script', 'fn', 'condition', 'branch',
]);

const ALLOWED_OPS = new Set([
  'goto', 'click', 'fill', 'select', 'check', 'uncheck', 'press',
  'upload', 'wait_text', 'set_offline', 'hook', 'api_probe', 'switch_context',
]);

const VALID_SEVERITIES = new Set(['P0', 'P1', 'P2', 'P3']);
const BROWSER_IMPORT_RE = /(?:from\s+['"]|require\(\s*['"]|import\(\s*['"])(?:@playwright\/test|playwright-core|playwright|puppeteer)(?:['"\/])/m;
const PLAYWRIGHT_CONFIG_RE = /^playwright\.config\.(?:ts|mts|cts|js|mjs|cjs)$/;

const EXCLUDED_SEGMENTS = new Set(['.qa', '.git', 'node_modules', '__pycache__']);

function toPosix(p) {
  return p.split(path.sep).join('/');
}

function globToRegExp(pattern) {
  const norm = toPosix(pattern).replace(/^\.\//, '');
  let re = '^';
  for (let i = 0; i < norm.length; i++) {
    const ch = norm[i];
    if (ch === '*' && norm[i + 1] === '*') {
      if (norm[i + 2] === '/') { re += '(?:.*/)?'; i += 2; }
      else { re += '.*'; i += 1; }
    } else if (ch === '*') {
      re += '[^/]*';
    } else if (ch === '?') {
      re += '[^/]';
    } else if ('\\^$.|+()[]{}'.includes(ch)) {
      re += '\\' + ch;
    } else {
      re += ch;
    }
  }
  return new RegExp(re + '$');
}

function normalizeRouteKey(route) {
  return String(route || '').replace(/\{\{([A-Za-z_]\w*)\}\}/g, ':$1');
}

function isExcludedRel(rel) {
  const posix = toPosix(rel).replace(/^\.\//, '');
  if (!posix) return true;
  if (posix === 'launch' || posix.startsWith('launch/')) return true;
  const parts = posix.split('/');
  return parts.some(seg => EXCLUDED_SEGMENTS.has(seg));
}

export function resolveRepoRoot(startDir) {
  try {
    return execFileSync('git', ['-C', startDir, 'rev-parse', '--show-toplevel'], {
      encoding: 'utf8', stdio: ['ignore', 'pipe', 'ignore'],
    }).trim();
  } catch {
    return path.resolve(startDir);
  }
}

export function getGitCommit(repoRoot) {
  try {
    return execFileSync('git', ['-C', repoRoot, 'rev-parse', 'HEAD'], {
      encoding: 'utf8', stdio: ['ignore', 'pipe', 'ignore'],
    }).trim();
  } catch {
    return '';
  }
}

function walkFiles(dir, root, out = []) {
  for (const ent of readdirSync(dir, { withFileTypes: true })) {
    const full = path.join(dir, ent.name);
    const rel = toPosix(path.relative(root, full));
    if (isExcludedRel(rel)) continue;
    if (ent.isDirectory()) walkFiles(full, root, out);
    else if (ent.isFile()) out.push(rel);
  }
  return out;
}

/**
 * Canonical product_tree SHA-256 hash (matches manuf-qa-stamp.sh byte-for-byte).
 * Excludes any `.qa/` segment, top-level `launch/`, `.git/`, `node_modules/`, `__pycache__/`.
 */
export function computeProductTreeHash(repoDir) {
  const root = resolveRepoRoot(repoDir);
  let rels = [];
  let isGit = false;
  try {
    const tracked = execFileSync('git', ['-C', root, 'ls-files', '-z'], {
      encoding: 'utf8', maxBuffer: 64 * 1024 * 1024, stdio: ['ignore', 'pipe', 'ignore'],
    });
    const untracked = execFileSync('git', ['-C', root, 'ls-files', '-o', '--exclude-standard', '-z'], {
      encoding: 'utf8', maxBuffer: 64 * 1024 * 1024, stdio: ['ignore', 'pipe', 'ignore'],
    });
    isGit = true;
    const set = new Set();
    for (const chunk of [tracked, untracked]) {
      for (const raw of chunk.split('\0')) {
        if (!raw) continue;
        const rel = toPosix(raw);
        if (!isExcludedRel(rel)) set.add(rel);
      }
    }
    rels = [...set];
  } catch {
    isGit = false;
  }
  if (!isGit) rels = walkFiles(root, root, []);

  // Lexicographic UTF-8 codepoint sort (matches Python sorted())
  rels.sort((a, b) => (a < b ? -1 : a > b ? 1 : 0));

  const outer = createHash('sha256');
  for (const rel of rels) {
    const full = path.join(root, rel);
    let st;
    try { st = statSync(full); } catch { continue; }
    if (!st.isFile()) continue;
    const fileSha = createHash('sha256').update(readFileSync(full)).digest('hex');
    outer.update(`${rel}\0${fileSha}\n`, 'utf8');
  }
  return outer.digest('hex');
}

export function scanUnallowlistedScripts(repoRoot, manifest, manifestDir) {
  const allowMatchers = (manifest.allowlisted_scripts || []).map(p => globToRegExp(p));
  if (manifest.meta?.hooks_file) {
    const absHook = path.resolve(manifestDir, '..', manifest.meta.hooks_file);
    allowMatchers.push(globToRegExp(toPosix(path.relative(repoRoot, absHook))));
    allowMatchers.push(globToRegExp(manifest.meta.hooks_file));
  }

  const hits = [];
  function scan(dir) {
    let entries;
    try { entries = readdirSync(dir, { withFileTypes: true }); } catch { return; }
    for (const ent of entries) {
      const full = path.join(dir, ent.name);
      const rel = toPosix(path.relative(repoRoot, full));
      if (ent.name === '.git' || ent.name === 'node_modules' || ent.name === '__pycache__' || ent.name === 'viewport-audit') continue;
      if (ent.isDirectory()) { scan(full); continue; }
      if (!ent.isFile() || !/\.(mjs|cjs|js|ts|tsx)$/.test(ent.name)) continue;
      if (ent.name === 'qa-hooks.mjs' || ent.name === 'qa-walk-runner.mjs' || PLAYWRIGHT_CONFIG_RE.test(ent.name)) continue;
      if (allowMatchers.some(re => re.test(rel))) continue;
      const src = readFileSync(full, 'utf8');
      if (BROWSER_IMPORT_RE.test(src)) hits.push(rel);
    }
  }
  scan(repoRoot);
  hits.sort();
  return hits;
}

function findForbiddenKeys(obj, trail = 'manifest', out = []) {
  if (!obj || typeof obj !== 'object') return out;
  if (Array.isArray(obj)) {
    obj.forEach((item, idx) => findForbiddenKeys(item, `${trail}[${idx}]`, out));
    return out;
  }
  for (const [k, v] of Object.entries(obj)) {
    if (FORBIDDEN_DSL_KEYS.has(k)) out.push(`${trail}.${k}`);
    findForbiddenKeys(v, `${trail}.${k}`, out);
  }
  return out;
}

export function validateManifest(manifest) {
  const errors = [];
  if (!manifest || typeof manifest !== 'object') return ['manifest must be a JSON object'];
  if (manifest.schema_version !== 1) errors.push(`unsupported schema_version: ${manifest.schema_version}`);
  if (!manifest.meta || typeof manifest.meta !== 'object') errors.push('missing meta object');
  if (!Array.isArray(manifest.roles) || manifest.roles.length === 0) errors.push('roles[] must be non-empty');
  if (!Array.isArray(manifest.screens) || manifest.screens.length === 0) errors.push('screens[] must be non-empty');
  if (!Array.isArray(manifest.steps)) errors.push('steps[] must be an array');

  for (const bad of findForbiddenKeys(manifest.steps, 'steps')) {
    errors.push(`forbidden control-flow DSL key at ${bad} (manifests must be pure data, no if/loop)`);
  }

  for (const [i, step] of (manifest.steps || []).entries()) {
    if (!step.id) errors.push(`steps[${i}] missing id`);
    if (!step.role) errors.push(`steps[${i}] missing role`);
    if (!step.screen) errors.push(`steps[${i}] missing screen`);
    for (const [j, act] of (step.act || []).entries()) {
      if (!ALLOWED_OPS.has(act.op)) errors.push(`steps[${i}].act[${j}] unknown op "${act.op}"`);
    }
    for (const [j, m] of (step.shot?.mask_selectors || []).entries()) {
      if (!m?.selector || !String(m?.reason || '').trim()) {
        errors.push(`steps[${i}].shot.mask_selectors[${j}] requires selector and non-empty reason`);
      }
    }
  }

  // Validate not_verified entries
  const nvErrors = [];
  let p0NotVerified = 0;
  for (const [i, nv] of (manifest.not_verified || []).entries()) {
    if (!String(nv?.owner || '').trim()) nvErrors.push(`not_verified[${i}] (${nv?.id || '?'}) missing required owner`);
    if (!String(nv?.reason || '').trim()) nvErrors.push(`not_verified[${i}] (${nv?.id || '?'}) missing required reason`);
    if (!String(nv?.manual_check || '').trim()) nvErrors.push(`not_verified[${i}] (${nv?.id || '?'}) missing required manual_check`);
    if (!VALID_SEVERITIES.has(nv?.severity)) nvErrors.push(`not_verified[${i}] (${nv?.id || '?'}) invalid severity "${nv?.severity}"`);
    if (nv?.severity === 'P0') p0NotVerified++;
  }

  return { errors, nvErrors, p0NotVerified };
}

function parseRoutesFromSource(src) {
  const routes = new Set();
  for (const m of src.matchAll(/S\(\s*['"][A-Z]+-\d+['"]\s*,\s*['"]([^'"]+)['"]/g)) routes.add(m[1]);
  for (const m of src.matchAll(/\bpaths\s*:\s*\[([^\]]+)\]/g)) {
    for (const pm of m[1].matchAll(/['"](\/[^'"\s]*)['"]/g)) {
      if (!pm[1].includes('*')) routes.add(pm[1]);
    }
  }
  for (const m of src.matchAll(/\bpath\s*[:=]\s*['"](\/[^'"\s]*)['"]/g)) {
    if (!m[1].includes('*')) routes.add(m[1]);
  }
  return [...routes].sort();
}

function expandRouteSpecs(repoRoot, specs) {
  const files = new Set();
  const allRepoFiles = [];
  let walked = false;
  function ensureWalk() {
    if (walked) return;
    walked = true;
    walkFiles(repoRoot, repoRoot, allRepoFiles);
  }
  for (const spec of specs) {
    if (!spec) continue;
    if (/[*?[\]]/.test(spec)) {
      ensureWalk();
      const re = globToRegExp(spec);
      for (const rel of allRepoFiles) if (re.test(rel)) files.add(path.resolve(repoRoot, rel));
    } else {
      const full = path.resolve(repoRoot, spec);
      if (!existsSync(full)) continue;
      const st = statSync(full);
      if (st.isDirectory()) {
        for (const rel of walkFiles(full, repoRoot, [])) {
          if (/\.(ts|tsx|js|jsx|mjs)$/.test(rel)) files.add(path.resolve(repoRoot, rel));
        }
      } else if (st.isFile()) {
        files.add(full);
      }
    }
  }
  return [...files].sort();
}

export function diffCoverage(manifest, repoRoot) {
  const waivers = manifest.coverage_waivers || {};
  const waivedRoutes = new Set((waivers.routes || []).map(w => normalizeRouteKey(typeof w === 'string' ? w : w.id || w.route)));
  const waivedRoles = new Set((waivers.roles || []).map(w => (typeof w === 'string' ? w : w.id)));
  const waivedMns = new Set((waivers.must_nots || []).map(w => (typeof w === 'string' ? w : w.id)));

  const coveredRoutes = new Set((manifest.screens || []).map(s => normalizeRouteKey(s.route)));
  const coveredRoles = new Set((manifest.roles || []).map(r => r.id));
  const coveredMns = new Set();
  for (const st of manifest.steps || []) {
    for (const id of st.covers_must_not || []) coveredMns.add(id);
  }

  const missing_routes = [];
  const missing_roles = [];
  const missing_must_nots = [];

  const routeSpecs = [
    ...(manifest.meta?.routes_file ? [manifest.meta.routes_file] : []),
    ...(Array.isArray(manifest.meta?.routes_files) ? manifest.meta.routes_files : []),
  ];
  if (routeSpecs.length > 0) {
    const discovered = new Set();
    for (const rf of expandRouteSpecs(repoRoot, routeSpecs)) {
      for (const r of parseRoutesFromSource(readFileSync(rf, 'utf8'))) discovered.add(r);
    }
    for (const r of [...discovered].sort()) {
      const key = normalizeRouteKey(r);
      if (!coveredRoutes.has(key) && !waivedRoutes.has(key)) missing_routes.push(r);
    }
  }

  if (manifest.meta?.map_file) {
    const mf = path.resolve(repoRoot, manifest.meta.map_file);
    if (existsSync(mf)) {
      const mdata = JSON.parse(readFileSync(mf, 'utf8'));
      for (const p of mdata.people || []) {
        if (p?.id && !coveredRoles.has(p.id) && !waivedRoles.has(p.id)) missing_roles.push(p.id);
      }
      for (const mn of mdata.must_not || []) {
        if (mn?.id && !coveredMns.has(mn.id) && !waivedMns.has(mn.id)) missing_must_nots.push(mn.id);
      }
    }
  }

  return {
    missing_routes,
    missing_roles,
    missing_must_nots,
    total_gaps: missing_routes.length + missing_roles.length + missing_must_nots.length,
  };
}

function regexListMatches(text, patterns) {
  const hits = [];
  for (const pat of patterns || []) {
    if (!pat) continue;
    const re = new RegExp(pat, 'i');
    const m = String(text || '').match(re);
    if (m) hits.push({ pattern: pat, match: m[0] });
  }
  return hits;
}

/**
 * Pure deterministic evaluator for all core + extended step oracles.
 */
export function evaluateStepOracles(step, screen, manifest, obs) {
  const defects = [];
  const expectStatus = new Set(step.expect_status || []);
  const globalOracles = manifest.global_oracles || {};
  const add = (oracle, severity, message) => defects.push({ step_id: step.id, oracle, severity, message });

  // Oracle 1: Refusal & Negative RBAC
  if (step.kind === 'negative_rbac') {
    const rbac = obs.negative_rbac || {};
    if (!rbac.denied_text_matched) {
      add('refusal_rbac', 'P0', `Negative RBAC failed on ${step.screen} for role ${step.role}: denial text/redirect not observed`);
    }
    if ((rbac.privileged_controls_found || []).length > 0) {
      add('refusal_rbac', 'P0', `Negative RBAC leak on ${step.screen}: privileged controls visible (${rbac.privileged_controls_found.join(', ')})`);
    }
    if (rbac.api_status !== undefined) {
      const allowedDenied = new Set(rbac.expect_api_status || [403, 404]);
      if (!allowedDenied.has(rbac.api_status)) {
        add('refusal_rbac', 'P0', `Negative RBAC API leak on ${step.screen}: expected ${[...allowedDenied].join('/')}, got HTTP ${rbac.api_status}`);
      }
    }
  }
  if (step.zero_writes) {
    const writes = (obs.responses || []).filter(r => r.method && r.method.toUpperCase() !== 'GET' && r.method.toUpperCase() !== 'HEAD' && r.method.toUpperCase() !== 'OPTIONS');
    if (writes.length > 0) {
      add('refusal_rbac', 'P1', `Client refusal step sent ${writes.length} unexpected write(s): ${writes.map(w => `${w.method} ${w.path || w.url}`).join('; ')}`);
    }
  }

  // Oracle 2: Broken Runtime & Blank Install
  for (const pe of obs.page_errors || []) {
    add('runtime_blank', 'P0', `pageerror: ${String(pe).slice(0, 200)}`);
  }
  for (const ce of obs.console_errors || []) {
    if (expectStatus.size > 0 && /Failed to load resource/.test(ce)) continue;
    add('runtime_blank', 'P0', `console.error: ${String(ce).slice(0, 200)}`);
  }
  for (const r of obs.responses || []) {
    if (r.status >= 400 && !expectStatus.has(r.status)) {
      add('runtime_blank', r.status >= 500 ? 'P0' : 'P1', `unexpected HTTP ${r.status} on ${r.method} ${r.path || r.url}`);
    }
  }
  if (globalOracles.check_images_loaded !== false) {
    for (const img of obs.images || []) {
      if (!img.complete || !(img.naturalWidth > 0)) {
        add('runtime_blank', 'P1', `broken image (naturalWidth=${img.naturalWidth ?? 0}): ${img.alt || img.src || 'unknown'}`);
      }
    }
  }

  // Oracle 3: Forbidden & Dummy Copy
  const forbiddenPatterns = [
    ...(globalOracles.forbidden_text_regex || []),
    ...(screen?.must_not_show || []),
    ...(step.assert?.absent_re || []),
  ];
  for (const hit of regexListMatches(obs.body_text || '', forbiddenPatterns)) {
    add('forbidden_copy', 'P0', `forbidden text "${hit.match}" matched /${hit.pattern}/`);
  }

  // Oracle 4: Expected DOM text, API writes, Reload Persistence, DB read-only assert
  for (const pat of step.assert?.text_re || []) {
    if (!new RegExp(pat, 'i').test(obs.body_text || '')) {
      add('dom_assert', 'P1', `expected text /${pat}/ not found`);
    }
  }
  for (const reqWrite of step.assert?.api_writes || []) {
    const statuses = new Set(Array.isArray(reqWrite.status) ? reqWrite.status : [reqWrite.status]);
    const pathRe = new RegExp(reqWrite.path_re);
    const matched = (obs.responses || []).some(
      r => r.method?.toUpperCase() === reqWrite.method.toUpperCase() && pathRe.test(r.path || r.url || '') && statuses.has(r.status)
    );
    if (!matched) {
      add('dom_assert', 'P1', `expected API write ${reqWrite.method} /${reqWrite.path_re}/ -> ${[...statuses].join('|')} not observed`);
    }
  }
  if (step.assert?.reload_persist) {
    const ro = obs.reload_obs;
    if (!ro) {
      add('reload_persist', 'P0', 'reload_persist required but reload was not executed');
    } else {
      for (const pe of ro.page_errors || []) add('reload_persist', 'P0', `post-reload pageerror: ${pe}`);
      for (const pat of step.assert.reload_persist.text_re || []) {
        if (!new RegExp(pat, 'i').test(ro.body_text || '')) {
          add('reload_persist', 'P0', `state did not persist after reload: missing /${pat}/`);
        }
      }
      for (const hit of regexListMatches(ro.body_text || '', step.assert.reload_persist.absent_re || [])) {
        add('reload_persist', 'P0', `stale state returned after reload: "${hit.match}"`);
      }
    }
  }
  if (obs.db_assert_error) {
    add('reload_persist', 'P0', `read-only DB assert failed: ${obs.db_assert_error}`);
  }

  // Oracle 5: N+1 fetch bans
  for (const ban of globalOracles.n_plus_one_bans || []) {
    const re = new RegExp(ban.path_re);
    const count = (obs.responses || []).filter(r => re.test(r.path || r.url || '')).length;
    if (count > (ban.max_calls ?? 0)) {
      add('n_plus_one', 'P1', `N+1 ban triggered: ${count} calls matched /${ban.path_re}/ (max ${ban.max_calls ?? 0})`);
    }
  }

  // Oracle 6: Dual-theme screenshot parity (byte-identical light/dark PNGs mean theme never switched)
  if (obs.theme_shot_hashes && obs.theme_shot_hashes.light && obs.theme_shot_hashes.dark) {
    if (obs.theme_shot_hashes.light === obs.theme_shot_hashes.dark) {
      add('theme_parity', 'P1', 'dual-theme light and dark screenshots are byte-identical (theme did not switch)');
    }
  }

  return defects;
}

export function computeGrade({
  mode, env, summary, defects, schemaErrors,
  liveProbeVerified = false, overflowClean = true, overflowEnabled = true, hasUiScreens = true,
}) {
  const reasons = [];
  if (schemaErrors.length > 0) {
    reasons.push(`invalid manifest schema (${schemaErrors.length} error(s))`);
    return { computed_grade: 'F', grade_reasons: reasons };
  }
  if (mode === 'run' && summary.total === 0) {
    reasons.push('zero steps executed in run mode');
    return { computed_grade: 'F', grade_reasons: reasons };
  }

  const hasP0 = defects.some(d => d.severity === 'P0');
  const hasP1 = defects.some(d => d.severity === 'P1');
  const hasP2 = defects.some(d => d.severity === 'P2');
  const hasP3 = defects.some(d => d.severity === 'P3');

  if (summary.unallowlisted_scripts > 0) reasons.push(`${summary.unallowlisted_scripts} un-allowlisted browser script(s)`);
  if (summary.coverage_gaps > 0) reasons.push(`${summary.coverage_gaps} coverage gap(s) vs routes/roles/must_not`);
  if (summary.p0_not_verified > 0) reasons.push(`${summary.p0_not_verified} P0 not_verified blocker(s)`);
  if (summary.failed > 0) reasons.push(`${summary.failed} failed step(s)`);
  if (hasP0) reasons.push('P0 defect(s) present');
  if (hasP1) reasons.push('P1 defect(s) present');

  if (reasons.length > 0) {
    return { computed_grade: 'C', grade_reasons: reasons };
  }

  if (summary.flaky > 0) reasons.push(`${summary.flaky} flaky step(s) (flaky != green, caps below A)`);
  if (hasP2) reasons.push('P2 defect(s) present');
  if (mode === 'validate-only') reasons.push('validate-only: browser steps not executed');

  if (reasons.length > 0) {
    return { computed_grade: 'B', grade_reasons: reasons };
  }

  const overflowSwept = !hasUiScreens || (overflowEnabled && overflowClean);
  if ((env === 'prod' || (env === 'staging' && liveProbeVerified)) && !hasP3 && overflowSwept) {
    return { computed_grade: 'A+++', grade_reasons: ['all oracles clean on live env with 0 P0-P3 defects and viewport sweep clean'] };
  }
  const aReasons = ['all executed steps passed on attempt 1 with 0 P0-P2 defects'];
  if (hasUiScreens && !overflowEnabled && env === 'prod') {
    aReasons.push('overflow_sweep disabled: capped at A (cannot award A+++ without viewport sweep)');
  }
  return { computed_grade: 'A', grade_reasons: aReasons };
}

function interpolate(str, vars) {
  if (typeof str !== 'string') return str;
  return str.replace(/\{\{(\w+)\}\}/g, (_, k) => (vars[k] !== undefined ? String(vars[k]) : `{{${k}}}`));
}

function resolvePlaywright(repoRoot) {
  const candidates = [
    process.env.PLAYWRIGHT_PATH,
    path.join(repoRoot, 'package.json'),
    path.join(repoRoot, 'web/package.json'),
    path.join(repoRoot, 'apps/web/package.json'),
    path.join(repoRoot, 'tools/shot/package.json'),
    path.join(process.cwd(), 'package.json'),
    path.join(process.env.MANUF_HOME || path.join(os.homedir(), '.local/share/manuf'), 'playwright/package.json'),
  ].filter(Boolean);
  for (const c of candidates) {
    if (!existsSync(c)) continue;
    const req = createRequire(c);
    for (const pkg of ['playwright', 'playwright-core']) {
      try { return req(pkg); } catch {}
    }
  }
  throw new Error('Playwright not found. Install playwright or playwright-core in the repo, or set PLAYWRIGHT_PATH.');
}

function findCachedChromium() {
  const cache = path.join(os.homedir(), '.cache/ms-playwright');
  if (!existsSync(cache)) return undefined;
  const dirs = readdirSync(cache).filter(d => /^chromium-\d+$/.test(d)).sort();
  if (!dirs.length) return undefined;
  const bin = path.join(cache, dirs.at(-1), 'chrome-linux64', 'chrome');
  return existsSync(bin) ? bin : undefined;
}

async function runLiveStep(page, step, manifest, hooks, vars, shotsDir, screen) {
  const console_errors = [];
  const page_errors = [];
  const responses = [];
  const onConsole = m => { if (m.type() === 'error') console_errors.push(m.text().slice(0, 240)); };
  const onPageErr = e => page_errors.push(String(e).slice(0, 240));
  const onResp = r => {
    const u = r.url();
    const p = u.replace(/^https?:\/\/[^/]+/, '').split('?')[0];
    responses.push({ method: r.request().method(), url: u, path: p, status: r.status() });
  };
  page.on('console', onConsole);
  page.on('pageerror', onPageErr);
  page.on('response', onResp);

  try {
    const baseUrl = (manifest.meta.base_url || '').replace(/\/$/, '');
    for (const act of step.act || []) {
      const val = interpolate(act.value, vars);
      const name = interpolate(act.name, vars);
      const label = interpolate(act.label, vars);
      if (act.op === 'goto') {
        const route = interpolate(act.route, vars);
        await page.goto(route.startsWith('http') ? route : `${baseUrl}${route}`, { waitUntil: 'domcontentloaded' });
      } else if (act.op === 'click') {
        if (act.role === 'text') await page.getByText(name).first().click();
        else await page.getByRole(act.role || 'button', { name, exact: Boolean(act.exact) }).first().click();
      } else if (act.op === 'fill') {
        await page.getByLabel(label, { exact: Boolean(act.exact) }).first().fill(val ?? '');
      } else if (act.op === 'select') {
        await page.getByLabel(label, { exact: Boolean(act.exact) }).first().selectOption({ label: val });
      } else if (act.op === 'check') {
        await page.getByLabel(label, { exact: Boolean(act.exact) }).first().check();
      } else if (act.op === 'uncheck') {
        await page.getByLabel(label, { exact: Boolean(act.exact) }).first().uncheck();
      } else if (act.op === 'press') {
        await page.keyboard.press(val || 'Escape');
      } else if (act.op === 'wait_text') {
        await page.getByText(new RegExp(name, 'i')).first().waitFor({ timeout: act.timeout_ms || 15000 });
      } else if (act.op === 'set_offline') {
        await page.context().setOffline(Boolean(act.value));
      } else if (act.op === 'hook') {
        const fn = hooks[act.name];
        if (typeof fn !== 'function') throw new Error(`hook "${act.name}" not exported by hooks file`);
        const res = await fn({ page, context: page.context(), baseUrl, vars, step });
        if (res && typeof res === 'object') Object.assign(vars, res.vars || {});
      }
    }

    const body_text = await page.locator('body').innerText();
    const images = await page.evaluate(() =>
      [...document.querySelectorAll('img')].filter(i => i.offsetParent !== null).map(i => ({
        src: i.getAttribute('src') || '', alt: i.getAttribute('alt') || '', complete: i.complete, naturalWidth: i.naturalWidth,
      }))
    );

    let reload_obs = null;
    if (step.assert?.reload_persist) {
      const rPageErr = [];
      const onRPE = e => rPageErr.push(String(e).slice(0, 240));
      page.on('pageerror', onRPE);
      await page.reload({ waitUntil: 'domcontentloaded' });
      const rBody = await page.locator('body').innerText();
      page.off('pageerror', onRPE);
      reload_obs = { body_text: rBody, page_errors: rPageErr };
    }

    let db_assert_error = null;
    if (step.assert?.db_assert_hook) {
      const fn = hooks[step.assert.db_assert_hook];
      if (typeof fn !== 'function') db_assert_error = `db_assert_hook "${step.assert.db_assert_hook}" not found`;
      else {
        try { await fn({ vars, step }); } catch (e) { db_assert_error = String(e.message || e); }
      }
    }

    let theme_shot_hashes = undefined;
    if (step.shot && shotsDir) {
      mkdirSync(shotsDir, { recursive: true });
      const themes = step.shot.themes || ['light'];
      const masks = (step.shot.mask_selectors || []).map(m => page.locator(m.selector));
      const toggleSel = manifest.themes?.toggle_selector;
      const hasToggle = toggleSel ? (await page.locator(toggleSel).count()) > 0 : false;
      theme_shot_hashes = {};
      for (const theme of themes) {
        if (!hasToggle && (theme === 'light' || theme === 'dark')) {
          await page.emulateMedia({ colorScheme: theme });
          await page.waitForTimeout(150);
        }
        const fname = `${step.id}-${step.screen.toLowerCase()}-${step.shot.slug || 'view'}-${step.role}-${step.viewport || 'desk'}-${theme}.png`;
        const shotPath = path.join(shotsDir, fname);
        await page.screenshot({ path: shotPath, fullPage: Boolean(step.shot.full_page), mask: masks });
        theme_shot_hashes[theme] = createHash('sha256').update(readFileSync(shotPath)).digest('hex');
        if (hasToggle && themes.length > 1) {
          await page.locator(toggleSel).first().click({ timeout: 2000 }).catch(() => {});
          await page.waitForTimeout(200);
        }
      }
      if (!hasToggle && themes.length > 1) {
        await page.emulateMedia({ colorScheme: 'light' });
      }
    }

    let negative_rbac = undefined;
    if (step.kind === 'negative_rbac') {
      const deniedExpect = step.denied_expect || screen?.denied_expect || {};
      const denied_text_matched = deniedExpect.text_re
        ? new RegExp(deniedExpect.text_re, 'i').test(body_text)
        : !page.url().includes(screen?.route || '__never__');
      const privileged_controls_found = [];
      for (const ctrl of deniedExpect.forbidden_controls || []) {
        if (await page.getByRole('button', { name: ctrl }).count()) privileged_controls_found.push(ctrl);
      }
      let api_status = undefined;
      if (deniedExpect.api_probe?.path) {
        const probeUrl = deniedExpect.api_probe.path.startsWith('http')
          ? deniedExpect.api_probe.path
          : `${baseUrl}${deniedExpect.api_probe.path}`;
        const resp = await page.request.fetch(probeUrl, { method: deniedExpect.api_probe.method || 'GET' });
        api_status = resp.status();
      }
      negative_rbac = {
        denied_text_matched,
        privileged_controls_found,
        api_status,
        expect_api_status: deniedExpect.api_probe?.expect_status || [403, 404],
      };
    }

    return { console_errors, page_errors, responses, body_text, images, url: page.url(), reload_obs, db_assert_error, negative_rbac, theme_shot_hashes };
  } finally {
    page.off('console', onConsole);
    page.off('pageerror', onPageErr);
    page.off('response', onResp);
  }
}

function parseArgs(argv) {
  const args = { manifest: '', repo: '', report: '', shots: '', validateOnly: false, replayTraces: '', retries: 1 };
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a === '--repo') args.repo = argv[++i] || '';
    else if (a === '--report') args.report = argv[++i] || '';
    else if (a === '--shots') args.shots = argv[++i] || '';
    else if (a === '--validate-only') args.validateOnly = true;
    else if (a === '--replay-traces') args.replayTraces = argv[++i] || '';
    else if (a === '--retries') args.retries = Math.max(0, Number(argv[++i] ?? 1));
    else if (!a.startsWith('-') && !args.manifest) args.manifest = a;
    else { console.error(`unknown arg: ${a}`); process.exit(2); }
  }
  return args;
}

export async function runCli(argv = process.argv.slice(2)) {
  const args = parseArgs(argv);
  if (!args.manifest || !existsSync(args.manifest)) {
    console.error('usage: qa-walk-runner.mjs <manifest.json> [--repo <dir>] [--report <path>] [--shots <dir>] [--validate-only] [--replay-traces <file>] [--retries N]');
    return 2;
  }

  const manifestPath = path.resolve(args.manifest);
  const manifestDir = path.dirname(manifestPath);
  const repoRoot = resolveRepoRoot(args.repo || path.resolve(manifestDir, '..'));
  const reportPath = path.resolve(args.report || path.join(manifestDir, 'qa-walk-report.json'));
  const shotsDir = path.resolve(args.shots || path.join(manifestDir, 'shots'));

  let manifest;
  try {
    manifest = JSON.parse(readFileSync(manifestPath, 'utf8'));
  } catch (e) {
    console.error(`failed to parse manifest: ${e.message}`);
    return 2;
  }

  const { errors: schemaErrors, nvErrors, p0NotVerified } = validateManifest(manifest);
  const unallowlisted = scanUnallowlistedScripts(repoRoot, manifest, manifestDir);
  const coverage = diffCoverage(manifest, repoRoot);
  const product_tree = computeProductTreeHash(repoRoot);
  const commit_sha = getGitCommit(repoRoot);

  // Verify referenced hook names exist as named exports when hooks_file exists on disk
  if (manifest.meta?.hooks_file) {
    const hf = path.resolve(manifestDir, '..', manifest.meta.hooks_file);
    if (existsSync(hf)) {
      const hsrc = readFileSync(hf, 'utf8');
      const exported = new Set();
      for (const m of hsrc.matchAll(/export\s+(?:async\s+)?function\s+([A-Za-z_$][\w$]*)/g)) exported.add(m[1]);
      for (const m of hsrc.matchAll(/export\s+(?:const|let|var)\s+([A-Za-z_$][\w$]*)/g)) exported.add(m[1]);
      for (const m of hsrc.matchAll(/export\s*\{([^}]+)\}/g)) {
        for (const item of m[1].split(',')) {
          const alias = item.trim().split(/\s+as\s+/).at(-1)?.trim();
          if (alias) exported.add(alias);
        }
      }
      const referenced = new Set();
      for (const r of manifest.roles || []) if (r?.auth_hook) referenced.add(r.auth_hook);
      for (const st of manifest.steps || []) {
        for (const a of st.act || []) if (a?.op === 'hook' && a.name) referenced.add(a.name);
        if (st.assert?.db_assert_hook) referenced.add(st.assert.db_assert_hook);
      }
      for (const name of referenced) {
        if (!exported.has(name)) schemaErrors.push(`hook "${name}" referenced in manifest is not exported by ${manifest.meta.hooks_file}`);
      }
    }
  }

  const defects = [];
  for (const err of schemaErrors) defects.push({ step_id: '_schema', oracle: 'schema', severity: 'P0', message: err });
  for (const err of nvErrors) defects.push({ step_id: '_not_verified', oracle: 'not_verified', severity: 'P0', message: err });
  if (p0NotVerified > 0) {
    for (const nv of (manifest.not_verified || []).filter(x => x.severity === 'P0')) {
      defects.push({ step_id: '_not_verified', oracle: 'not_verified', severity: 'P0', message: `P0 not_verified blocks release: ${nv.id} (${nv.reason})` });
    }
  }
  for (const s of unallowlisted) {
    defects.push({ step_id: '_allowlist', oracle: 'allowlist', severity: 'P0', message: `un-allowlisted browser script: ${s}` });
  }
  for (const r of coverage.missing_routes) defects.push({ step_id: '_coverage', oracle: 'coverage', severity: 'P1', message: `uncovered route: ${r}` });
  for (const r of coverage.missing_roles) defects.push({ step_id: '_coverage', oracle: 'coverage', severity: 'P1', message: `uncovered role from map.json: ${r}` });
  for (const m of coverage.missing_must_nots) defects.push({ step_id: '_coverage', oracle: 'coverage', severity: 'P1', message: `uncovered must_not from map.json: ${m}` });

  const stepResults = [];
  let passed = 0, failed = 0, flaky = 0, skipped = 0;
  let overflowClean = true;
  const screenById = new Map((manifest.screens || []).map(s => [s.id, s]));
  const mode = args.validateOnly ? 'validate-only' : 'run';

  if (args.replayTraces && schemaErrors.length === 0) {
    const traces = JSON.parse(readFileSync(path.resolve(args.replayTraces), 'utf8'));
    for (const step of manifest.steps || []) {
      const screen = screenById.get(step.screen);
      const trace = traces[step.id];
      if (!trace) {
        skipped++;
        stepResults.push({ id: step.id, status: 'skipped', flaky: false, defects: [] });
        continue;
      }
      const attempts = Array.isArray(trace.attempts) ? trace.attempts : [trace];
      let attemptDefects = [];
      let succeededOn = -1;
      for (let a = 0; a < attempts.length; a++) {
        attemptDefects = evaluateStepOracles(step, screen, manifest, attempts[a]);
        if (attemptDefects.length === 0) { succeededOn = a; break; }
      }
      if (succeededOn === 0) {
        passed++;
        stepResults.push({ id: step.id, status: 'passed', flaky: false, attempts: 1, defects: [] });
      } else if (succeededOn > 0) {
        flaky++;
        const note = { step_id: step.id, oracle: 'flaky', severity: 'P2', message: `step passed only on retry #${succeededOn} (flaky != green)` };
        defects.push(note);
        stepResults.push({ id: step.id, status: 'flaky', flaky: true, attempts: succeededOn + 1, defects: [note] });
      } else {
        failed++;
        defects.push(...attemptDefects);
        stepResults.push({ id: step.id, status: 'failed', flaky: false, attempts: attempts.length, defects: attemptDefects });
      }
    }
  } else if (!args.validateOnly && schemaErrors.length === 0) {
    // Live Playwright mode
    const { chromium } = resolvePlaywright(repoRoot);
    let hooks = {};
    if (manifest.meta?.hooks_file) {
      const hf = path.resolve(manifestDir, '..', manifest.meta.hooks_file);
      if (existsSync(hf)) hooks = await import(pathToFileURL(hf).href);
    }
    const exe = findCachedChromium();
    const browser = await chromium.launch({
      ...(exe ? { executablePath: exe } : {}),
      args: ['--use-fake-device-for-media-stream', '--use-fake-ui-for-media-stream', '--no-sandbox'],
    });
    const contexts = new Map();
    const vars = {};
    const vpById = new Map((manifest.viewports || []).map(v => [v.id, v]));

    async function getPage(roleId, vpId) {
      const key = `${roleId}:${vpId}`;
      if (contexts.has(key)) return contexts.get(key).page;
      const vp = vpById.get(vpId) || { width: 1440, height: 900 };
      const ctx = await browser.newContext({ viewport: { width: vp.width, height: vp.height }, reducedMotion: 'reduce' });
      const page = await ctx.newPage();
      if (manifest.meta?.frozen_clock) {
        await page.clock?.install?.({ time: new Date(manifest.meta.frozen_clock) });
      }
      const roleObj = (manifest.roles || []).find(r => r.id === roleId);
      if (roleObj?.auth_hook && typeof hooks[roleObj.auth_hook] === 'function') {
        await hooks[roleObj.auth_hook]({ page, context: ctx, baseUrl: manifest.meta.base_url, vars });
      }
      contexts.set(key, { ctx, page });
      return page;
    }

    try {
      for (const step of manifest.steps || []) {
        const screen = screenById.get(step.screen);
        const page = await getPage(step.role, step.viewport || 'desk');
        let lastDefects = [];
        let succeededOn = -1;
        for (let attempt = 0; attempt <= args.retries; attempt++) {
          try {
            const obs = await runLiveStep(page, step, manifest, hooks, vars, shotsDir, screen);
            lastDefects = evaluateStepOracles(step, screen, manifest, obs);
            if (lastDefects.length === 0) { succeededOn = attempt; break; }
          } catch (e) {
            lastDefects = [{ step_id: step.id, oracle: 'runtime_blank', severity: 'P0', message: String(e.message || e).slice(0, 240) }];
          }
        }
        if (succeededOn === 0) {
          passed++;
          stepResults.push({ id: step.id, status: 'passed', flaky: false, attempts: 1, defects: [] });
        } else if (succeededOn > 0) {
          flaky++;
          const note = { step_id: step.id, oracle: 'flaky', severity: 'P2', message: `step passed only on retry #${succeededOn} (flaky != green)` };
          defects.push(note);
          stepResults.push({ id: step.id, status: 'flaky', flaky: true, attempts: succeededOn + 1, defects: [note] });
        } else {
          failed++;
          defects.push(...lastDefects);
          mkdirSync(shotsDir, { recursive: true });
          await page.screenshot({ path: path.join(shotsDir, `fail-${step.id}-${step.role}.png`) }).catch(() => {});
          const txt = await page.locator('body').innerText().catch(() => '');
          writeFileSync(path.join(shotsDir, `fail-${step.id}-${step.role}.txt`), txt.slice(0, 6000));
          stepResults.push({ id: step.id, status: 'failed', flaky: false, attempts: args.retries + 1, defects: lastDefects });
        }
      }

      // Reuse viewport-audit/sweep.py if enabled
      if (manifest.overflow_sweep?.enabled && existsSync(SWEEP_PY) && manifest.meta?.base_url) {
        const routes = [...new Set((manifest.screens || []).map(s => s.route))];
        try {
          execFileSync('python3', [SWEEP_PY, manifest.meta.base_url, ...routes, '--step', String(manifest.overflow_sweep.step || 40)], { stdio: 'pipe' });
        } catch {
          overflowClean = false;
          defects.push({ step_id: '_viewport', oracle: 'viewport_sweep', severity: 'P1', message: 'viewport-audit/sweep.py reported horizontal overflow or clipping' });
        }
      }
    } finally {
      for (const { ctx } of contexts.values()) await ctx.close().catch(() => {});
      await browser.close().catch(() => {});
    }
  }

  // Oracle 7: Server log error scan if configured
  if (manifest.global_oracles?.server_log_path) {
    const logPath = path.resolve(repoRoot, manifest.global_oracles.server_log_path);
    if (existsSync(logPath)) {
      const errLines = readFileSync(logPath, 'utf8').split('\n').filter(l => /\b(error|Error|ERR)\b/.test(l)).length;
      if (errLines > 0) {
        defects.push({ step_id: '_server_log', oracle: 'server_log', severity: 'P0', message: `${errLines} error line(s) in ${manifest.global_oracles.server_log_path}` });
      }
    }
  }

  const summary = {
    total: stepResults.length,
    passed,
    failed,
    flaky,
    skipped,
    p0_not_verified: p0NotVerified,
    coverage_gaps: coverage.total_gaps,
    unallowlisted_scripts: unallowlisted.length,
  };

  const { computed_grade, grade_reasons } = computeGrade({
    mode,
    env: manifest.meta?.env || 'local',
    summary,
    defects,
    schemaErrors,
    overflowClean,
    overflowEnabled: manifest.overflow_sweep?.enabled !== false,
    hasUiScreens: (manifest.screens || []).length > 0,
  });

  const report = {
    schema_version: 1,
    commit_sha,
    product_tree,
    env: manifest.meta?.env || 'local',
    at: new Date().toISOString().replace(/\.\d{3}Z$/, 'Z'),
    mode,
    summary,
    computed_grade,
    grade_reasons,
    defects,
    not_verified: manifest.not_verified || [],
    coverage,
    unallowlisted_scripts: unallowlisted,
    steps: stepResults,
  };

  mkdirSync(path.dirname(reportPath), { recursive: true });
  writeFileSync(reportPath, JSON.stringify(report, null, 2) + '\n', 'utf8');

  console.log(`qa-walk [${mode}] grade=${computed_grade} passed=${passed} failed=${failed} flaky=${flaky} gaps=${coverage.total_gaps} unallowlisted=${unallowlisted.length} p0_nv=${p0NotVerified} tree=${product_tree.slice(0, 12)}`);
  for (const d of defects) console.log(`  [${d.severity}] ${d.step_id} (${d.oracle}): ${d.message}`);

  if (mode === 'validate-only') {
    const staticFail = schemaErrors.length > 0 || nvErrors.length > 0 || p0NotVerified > 0 || unallowlisted.length > 0 || coverage.total_gaps > 0;
    return staticFail ? 1 : 0;
  }
  return ['A', 'A+++'].includes(computed_grade) ? 0 : 1;
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  runCli().then(rc => process.exit(rc)).catch(e => { console.error(e); process.exit(2); });
}
