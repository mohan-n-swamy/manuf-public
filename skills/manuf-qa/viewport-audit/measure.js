// Adapted from jakubkrehel/skills viewport-audit (https://github.com/jakubkrehel/skills @2c72762), MIT
// Rendered DOM overflow, clipped-content, and container-query sweep probe (golden-rule U5 mobile-first).
(() => {
  const state = { width: null, sizes: null, marks: null };
  const scrollClip = /auto|scroll|hidden|clip/;
  const hardClip = /hidden|clip/;
  const freeze = '*,*::before,*::after{animation:none!important;transition:none!important;scroll-behavior:auto!important;caret-color:transparent!important}';

  const label = (el) => {
    const id = el.id ? `#${CSS.escape(el.id)}` : '';
    const classes = [...el.classList].slice(0, 2).map((c) => `.${CSS.escape(c)}`).join('');
    return el.localName + id + classes;
  };

  const hasScrollAncestor = (el) => {
    for (let p = el.parentElement; p && p !== document.body && p !== document.documentElement; p = p.parentElement) {
      if (scrollClip.test(getComputedStyle(p).overflowX)) return true;
    }
    return false;
  };

  const isVisuallyHidden = (el, r, cs) => {
    if (cs.visibility === 'hidden' || cs.display === 'none') return true;
    if (r.width <= 2 && r.height <= 2 && hardClip.test(cs.overflow)) return true;
    if (cs.clip === 'rect(0px, 0px, 0px, 0px)') return true;
    return false;
  };

  const isEllipsisTruncated = (el, cs) => (
    cs.textOverflow === 'ellipsis' && cs.whiteSpace === 'nowrap'
  );

  const overflowOffenders = () => {
    const edge = document.documentElement.clientWidth;
    const hits = [];
    for (const el of document.body.querySelectorAll('*')) {
      if (el.ownerSVGElement) continue;
      const r = el.getBoundingClientRect();
      if (!r.width || !r.height || (r.right <= edge + 0.5 && r.left >= -0.5)) continue;
      const cs = getComputedStyle(el);
      if (isVisuallyHidden(el, r, cs) || hasScrollAncestor(el)) continue;
      const overflowPx = Math.round(Math.max(r.right - edge, -r.left, 0));
      hits.push({
        el,
        kind: 'overflow',
        selector: label(el),
        left: Math.round(r.left),
        right: Math.round(r.right),
        overflowPx,
        detail: `spans ${Math.round(r.left)} to ${Math.round(r.right)} (viewport 0..${edge})`,
      });
    }
    return hits.filter((h) => !hits.some((o) => o !== h && h.el.contains(o.el)));
  };

  const clippedOffenders = () => {
    const hits = [];
    for (const el of document.body.querySelectorAll('*')) {
      if (el.ownerSVGElement) continue;
      const cs = getComputedStyle(el);
      if (!hardClip.test(cs.overflowX)) continue;
      const r = el.getBoundingClientRect();
      if (!r.width || !r.height || isVisuallyHidden(el, r, cs)) continue;
      if (isEllipsisTruncated(el, cs)) continue;
      const excess = Math.ceil(el.scrollWidth - el.clientWidth);
      if (excess <= 1) continue;
      // Ignore decorative containers with no visible text/replaced child extending past clip edge
      const clipRight = r.right + 1;
      const clipLeft = r.left - 1;
      let childClips = false;
      for (const ch of el.querySelectorAll('*')) {
        if (ch.ownerSVGElement) continue;
        const cr = ch.getBoundingClientRect();
        if (!cr.width || !cr.height) continue;
        if (cr.right > clipRight || cr.left < clipLeft) {
          childClips = true;
          break;
        }
      }
      const hasDirectText = [...el.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim().length > 0);
      if (!childClips && !hasDirectText) continue;
      hits.push({
        el,
        kind: 'clipped',
        selector: label(el),
        left: Math.round(r.left),
        right: Math.round(r.right),
        overflowPx: excess,
        detail: `scrollWidth ${el.scrollWidth} > clientWidth ${el.clientWidth} (overflow-x: ${cs.overflowX})`,
      });
    }
    // Keep innermost clipped offenders when nested
    return hits.filter((h) => !hits.some((o) => o !== h && h.el.contains(o.el)));
  };

  const styleSelectors = (list, out = []) => {
    for (const rule of list) {
      if (rule.selectorText) out.push(rule.selectorText.replace(/::?[\w-]*(?:\([^)]*\))?(?=,|$)/g, ''));
      if (rule.cssRules) styleSelectors(rule.cssRules, out);
    }
    return out;
  };

  const queryRules = (list, out = []) => {
    for (const rule of list) {
      if (typeof CSSContainerRule !== 'undefined' && rule instanceof CSSContainerRule) out.push(rule);
      else if (rule.cssRules) queryRules(rule.cssRules, out);
    }
    return out;
  };

  const nearestContainer = (el, name, boxes) => {
    for (let p = el.parentElement; p; p = p.parentElement) {
      if (boxes.has(p) && (!name || getComputedStyle(p).containerName.split(' ').includes(name))) return p;
    }
    return null;
  };

  const thresholdsByBox = (boxes) => {
    const marks = new Map();
    const rem = parseFloat(getComputedStyle(document.documentElement).fontSize);
    for (const sheet of document.styleSheets) {
      let rules = [];
      try {
        rules = queryRules(sheet.cssRules);
      } catch {}
      for (const rule of rules) {
        if (!/width|inline-size/.test(rule.containerQuery)) continue;
        for (const selector of styleSelectors(rule.cssRules)) {
          let matched = [];
          try {
            matched = document.querySelectorAll(selector);
          } catch {}
          for (const el of matched) {
            const box = nearestContainer(el, rule.containerName, boxes);
            if (!box) continue;
            const em = parseFloat(getComputedStyle(box).fontSize);
            const unit = { px: 1, em, rem };
            const set = marks.get(box) ?? new Set();
            for (const m of rule.containerQuery.matchAll(/(\d*\.?\d+)(px|rem|em)/g)) set.add(+m[1] * unit[m[2]]);
            marks.set(box, set);
          }
        }
      }
    }
    return marks;
  };

  const inlineSize = (el) => {
    const cs = getComputedStyle(el);
    const sides = ['paddingLeft', 'paddingRight', 'borderLeftWidth', 'borderRightWidth'];
    return el.getBoundingClientRect().width - sides.reduce((sum, s) => sum + parseFloat(cs[s]), 0);
  };

  const measure = (opts = {}) => {
    const checkClipped = opts.checkClipped !== false;
    const width = innerWidth;
    const scroll = Math.max(0, Math.round(document.documentElement.scrollWidth - document.documentElement.clientWidth));
    const overHits = overflowOffenders();
    const clipHits = checkClipped ? clippedOffenders() : [];
    const findings = [...overHits, ...clipHits].map(({ kind, selector, overflowPx, detail }) => ({
      kind,
      width,
      selector,
      overflowPx,
      detail,
    }));
    const failed = scroll > 0 || findings.length > 0;
    const lines = [];
    if (failed) {
      lines.push(`${width}px scrolls ${scroll}px sideways (${findings.length} finding(s))`);
      for (const f of findings.slice(0, 10)) {
        lines.push(`  [${f.kind}] width=${width}px selector=${f.selector} overflow=${f.overflowPx}px (${f.detail})`);
      }
      if (findings.length > 10) lines.push(`  ... ${findings.length - 10} more`);
    }

    const boxes = [...document.body.querySelectorAll('*')].filter((el) => /size/.test(getComputedStyle(el).containerType));
    state.marks ??= thresholdsByBox(new Set(boxes));
    const sizes = boxes.map(inlineSize);
    const crossings = new Set();
    boxes.forEach((el, i) => {
      if (!state.sizes || state.sizes[i] === undefined) return;
      for (const t of state.marks.get(el) ?? []) {
        if (state.sizes[i] < t !== sizes[i] < t) {
          crossings.add(`  [container] ${label(el)} crosses ${Math.round(t)}px between ${state.width} and ${width}`);
        }
      }
    });
    lines.push(...crossings);
    state.width = width;
    state.sizes = sizes;
    return { width, failed, scroll, findings, lines };
  };

  const settle = async () => {
    if (!document.getElementById('viewport-audit-freeze')) {
      const style = document.createElement('style');
      style.id = 'viewport-audit-freeze';
      style.textContent = freeze;
      document.head.append(style);
    }
    document.querySelectorAll('img[loading="lazy"]').forEach((img) => {
      img.loading = 'eager';
    });
    scrollTo(0, document.documentElement.scrollHeight);
    await new Promise((done) => setTimeout(done, 150));
    scrollTo(0, 0);
    await Promise.all([document.fonts.ready, ...[...document.images].map((img) => img.decode().catch(() => {}))]);
  };

  window.__viewportAudit = { measure, settle };
})();
