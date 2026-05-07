#!/usr/bin/env node
'use strict';

const fs   = require('fs');
const path = require('path');

// ─── Constants ───────────────────────────────────────────────────────────────

const F0_DOCS = [
  '1.vision.md', '2.business_rules.md', '3.users.md', '4.technical_stack.md',
  '5.data_architecture.md', '6.integration_contracts.md', '7.ux_strategy.md',
  '8.ui_specification.md', '9.operational_readiness.md', '10.quality_assurance.md',
  '11.security.md', '12.scope.md',
];

const F1_ARTIFACTS = [
  'product-brief.md', 'market-research.md', 'domain-research.md', 'technical-research.md',
];

const F3_ARTIFACTS = ['architecture.md', 'epics-and-stories.md', 'sprint-plan.md'];

const KNOWN_IMPL_ARTIFACTS = new Set([...F3_ARTIFACTS, 'ux-design.md', 'sprint-status.yaml']);

const SIMPLE_PLACEHOLDER_RE = [/\[TBD\]/gi, /\{placeholder\}/gi, /_pendiente_/gi];

// ─── Helpers ─────────────────────────────────────────────────────────────────

function findRoot(dir) {
  let current = dir;
  while (true) {
    if (fs.existsSync(path.join(current, '.git'))) return { root: current, git: true };
    const parent = path.dirname(current);
    if (parent === current) return { root: dir, git: false }; // fallback: use cwd
    current = parent;
  }
}

// ─── F0 doc analysis ─────────────────────────────────────────────────────────

function headingCategory(t) {
  if (!t.startsWith('###')) return null;
  if (/^###\s+Required\s+content/i.test(t))    return 'required';
  if (/^###\s+Optional\s+content/i.test(t))    return 'optional';
  if (/^###\s+Recommended\s+content/i.test(t)) return 'recommended';
  if (/^###\s+Client\s+sign.off/i.test(t))     return 'sign_off';
  // Thematic headings: heading text contains "optional" or "conditional" → optional
  if (/optional|conditional/i.test(t))          return 'optional';
  // All other thematic headings → required
  return 'required';
}

function parseChecklist(content) {
  const lines = content.split('\n');
  const start = lines.findIndex(l => /^##\s+Checklist/i.test(l.trim()));
  if (start === -1) return null;

  const result = {
    required:    { total: 0, incomplete: 0, items: [] },
    optional:    { total: 0, incomplete: 0, items: [] },
    recommended: { total: 0, incomplete: 0, items: [] },
    sign_off:    { total: 0, incomplete: 0, items: [] },
  };

  let cat = null;

  for (const line of lines.slice(start + 1)) {
    const t     = line.trim();
    const hCat  = headingCategory(t);
    if (hCat !== null) { cat = hCat; continue; }

    if (cat && /^- \[[ xX]\]/.test(t)) {
      result[cat].total++;
      if (t.startsWith('- [ ]')) {
        result[cat].incomplete++;
        const label = t
          .replace(/^- \[ \]\s*/, '')
          .replace(/\*\*/g, '')
          .split(' — ')[0]
          .trim()
          .slice(0, 70);
        result[cat].items.push(label);
      }
    }
  }

  return result;
}

function countUnreplacedBlocks(content) {
  let required = 0, optional = 0, recommended = 0;
  for (const line of content.split('\n')) {
    if      (/> \*\*\[REQUIRED[^\]]*\]\*\*/.test(line))    required++;
    else if (/> \*\*\[OPTIONAL[^\]]*\]\*\*/.test(line))    optional++;
    else if (/> \*\*\[RECOMMENDED[^\]]*\]\*\*/.test(line)) recommended++;
  }
  return { required, optional, recommended };
}

// Walks `## N. Title` headings in order and returns the first one whose body
// still contains a `> **[REQUIRED]**` placeholder. Returns null when every
// required section has been filled.
function findNextRequired(content) {
  let currentSection = null;

  for (const line of content.split('\n')) {
    const headingMatch = line.match(/^##\s+(\d+)\.\s+(.+?)\s*$/);
    if (headingMatch) {
      if (currentSection && currentSection.hasRequired) {
        return { index: currentSection.index, heading: currentSection.heading };
      }
      currentSection = {
        index:       parseInt(headingMatch[1], 10),
        heading:     headingMatch[2].trim(),
        hasRequired: false,
      };
      continue;
    }
    if (currentSection && /> \*\*\[REQUIRED[^\]]*\]\*\*/.test(line)) {
      currentSection.hasRequired = true;
    }
  }

  if (currentSection && currentSection.hasRequired) {
    return { index: currentSection.index, heading: currentSection.heading };
  }
  return null;
}

function analyzeDoc(filePath) {
  if (!fs.existsSync(filePath)) return { exists: false, complete: false };

  const content      = fs.readFileSync(filePath, 'utf8');
  const checklist    = parseChecklist(content);
  const unreplaced   = countUnreplacedBlocks(content);
  const nextRequired = findNextRequired(content);

  const empty = { total: 0, incomplete: 0, items: [] };
  const cl = checklist ?? { required: empty, optional: empty, recommended: empty, sign_off: empty };

  const complete =
    cl.required.incomplete === 0 &&
    unreplaced.required     === 0;

  return { exists: true, complete, checklist: cl, unreplaced_blocks: unreplaced, next_required: nextRequired };
}

function checkF0(root) {
  const dir  = path.join(root, 'docs', 'project', 'project-context-docs');
  const docs = {};

  F0_DOCS.forEach(f => {
    docs[f] = fs.existsSync(dir)
      ? analyzeDoc(path.join(dir, f))
      : { exists: false, complete: false };
  });

  const vals = Object.values(docs);

  const summary = {
    total:                          vals.length,
    missing:                        vals.filter(d => !d.exists).length,
    complete:                       vals.filter(d => d.complete).length,
    incomplete:                     vals.filter(d => d.exists && !d.complete).length,
    checklist_required_incomplete:  vals.reduce((n, d) => n + (d.checklist?.required.incomplete    ?? 0), 0),
    unreplaced_required_blocks:     vals.reduce((n, d) => n + (d.unreplaced_blocks?.required       ?? 0), 0),
    optional_incomplete:            vals.reduce((n, d) => n + (d.checklist?.optional.incomplete    ?? 0), 0),
    unreplaced_optional_blocks:     vals.reduce((n, d) => n + (d.unreplaced_blocks?.optional       ?? 0), 0),
    recommended_incomplete:         vals.reduce((n, d) => n + (d.checklist?.recommended.incomplete ?? 0), 0),
    sign_off_incomplete:            vals.reduce((n, d) => n + (d.checklist?.sign_off.incomplete    ?? 0), 0),
  };

  const blocked = summary.missing > 0 || summary.checklist_required_incomplete > 0 || summary.unreplaced_required_blocks > 0;
  return { complete: !blocked, summary, docs };
}

// ─── Simple artifact checks (F1, F2, F3) ─────────────────────────────────────

function analyzeArtifact(filePath) {
  if (!fs.existsSync(filePath)) return { exists: false, complete: false };

  const lines = fs.readFileSync(filePath, 'utf8').split('\n');
  let count = 0;

  lines.forEach(line => {
    SIMPLE_PLACEHOLDER_RE.forEach(re => {
      re.lastIndex = 0;
      if (re.test(line)) count++;
    });
  });

  return { exists: true, complete: count === 0, placeholders: count };
}

function checkPhase(dir, files) {
  const artifacts = {};
  files.forEach(f => { artifacts[f] = analyzeArtifact(path.join(dir, f)); });

  const vals     = Object.values(artifacts);
  const complete = vals.every(a => a.complete);
  const missing  = files.filter(f => !artifacts[f].exists);

  return { complete, summary: { total: files.length, missing: missing.length, complete: vals.filter(a => a.complete).length }, artifacts };
}

function checkF1(root) { return checkPhase(path.join(root, '_bmad-output', 'planning-artifacts'), F1_ARTIFACTS); }
function checkF2(root) { return checkPhase(path.join(root, '_bmad-output', 'planning-artifacts'), ['prd.md']); }
function checkF3(root) { return checkPhase(path.join(root, '_bmad-output', 'implementation-artifacts'), F3_ARTIFACTS); }

function checkF2b(root) {
  return analyzeArtifact(path.join(root, '_bmad-output', 'implementation-artifacts', 'ux-design.md'));
}

function checkF4(root) {
  const dir = path.join(root, '_bmad-output', 'implementation-artifacts');
  if (!fs.existsSync(dir)) return { summary: { total: 0, in_progress: 0, done: 0 }, stories: [], sprint_status: null };

  const stories = fs.readdirSync(dir)
    .filter(f => f.endsWith('.md') && !KNOWN_IMPL_ARTIFACTS.has(f))
    .map(f => {
      const content     = fs.readFileSync(path.join(dir, f), 'utf8');
      const statusMatch = content.match(/^status[:\s]+([a-z-]+)/mi);
      return { file: f, status: statusMatch ? statusMatch[1].toLowerCase() : 'unknown' };
    });

  const summary = {
    total:       stories.length,
    in_progress: stories.filter(s => s.status === 'in-progress').length,
    done:        stories.filter(s => s.status === 'done').length,
  };

  const sprintStatusPath = path.join(dir, 'sprint-status.yaml');

  return { summary, stories, sprint_status: fs.existsSync(sprintStatusPath) ? 'present' : null };
}

// ─── Phase determination ──────────────────────────────────────────────────────

function determinePhase(f0, f1, f2, f3) {
  if (!f0.complete) return { current: 'F0', name: 'Foundation',     blocked: true };
  if (!f1.complete) return { current: 'F1', name: 'Analysis',       blocked: true };
  if (!f2.complete) return { current: 'F2', name: 'Planning',       blocked: true };
  if (!f3.complete) return { current: 'F3', name: 'Solutioning',    blocked: true };
  return               { current: 'F4', name: 'Implementation', blocked: false };
}

// ─── Main ─────────────────────────────────────────────────────────────────────

const { root, git: gitDetected } = findRoot(path.dirname(__dirname));

const f0  = checkF0(root);
const f1  = checkF1(root);
const f2  = checkF2(root);
const f2b = checkF2b(root);
const f3  = checkF3(root);
const f4  = checkF4(root);

const { current, name, blocked } = determinePhase(f0, f1, f2, f3);
const completed = ['F0', 'F1', 'F2', 'F3'].filter((_, i) => [f0, f1, f2, f3][i].complete);

const output = {
  project_root:      root,
  git_root_detected: gitDetected,
  phase:             current,
  phase_name:        name,
  blocked,
  completed,
  phases: {
    F0: f0,
    F1: f1,
    F2: f2,
    F3: f3,
    F4: f4,
  },
  ux_design: f2b,
};

const cacheDir = path.join(root, '.sgen', 'cache');
if (!fs.existsSync(cacheDir)) fs.mkdirSync(cacheDir, { recursive: true });

const cachePath = path.join(cacheDir, 'sgen-state.json');
fs.writeFileSync(cachePath, JSON.stringify(output, null, 2));

console.log(JSON.stringify({
  ok: true,
  cache_path: cachePath,
}));
