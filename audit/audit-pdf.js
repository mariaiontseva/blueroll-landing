/* Blueroll self-audit PDF: a small, dependency-free PDF writer for the results and action plan.
   A4 pages, the standard Helvetica fonts (no embedding) with WinAnsi encoding, text wrapped by real glyph widths.
   build(model) takes audit.js reportModel() output and returns a Uint8Array. */
(function (root) {
  'use strict';

  /* Helvetica and Helvetica-Bold advance widths (1/1000 em) for ASCII 32 to 126, from the standard AFM files. */
  var W = {
    regular: [278, 278, 355, 556, 556, 889, 667, 191, 333, 333, 389, 584, 278, 333, 278, 278, 556, 556, 556, 556, 556, 556, 556, 556, 556, 556, 278, 278, 584, 584, 584, 556, 1015, 667, 667, 722, 722, 667, 611, 778, 722, 278, 500, 667, 556, 833, 722, 778, 667, 778, 722, 667, 611, 722, 667, 944, 667, 667, 611, 278, 278, 278, 469, 556, 333, 556, 556, 500, 556, 556, 278, 556, 556, 222, 222, 500, 222, 833, 556, 556, 556, 556, 333, 500, 278, 556, 500, 722, 500, 500, 500, 334, 260, 334, 584],
    bold: [278, 333, 474, 556, 556, 889, 722, 238, 333, 333, 389, 584, 278, 333, 278, 278, 556, 556, 556, 556, 556, 556, 556, 556, 556, 556, 333, 333, 584, 584, 584, 611, 975, 722, 722, 722, 722, 667, 611, 778, 722, 278, 556, 722, 611, 833, 722, 778, 667, 778, 722, 667, 611, 722, 667, 944, 667, 667, 611, 333, 278, 333, 584, 556, 333, 556, 611, 556, 611, 556, 333, 611, 611, 278, 278, 556, 278, 889, 611, 611, 611, 611, 389, 556, 333, 611, 556, 778, 556, 556, 500, 389, 280, 389, 584]
  };
  /* Characters outside ASCII that we use, mapped to WinAnsi bytes with their widths [regular, bold]. */
  var EXTRA = {
    '\u2018': [0x91, 222, 278], '\u2019': [0x92, 222, 278], '\u201C': [0x93, 333, 500], '\u201D': [0x94, 333, 500],
    '\u2022': [0x95, 350, 350], '\u00B0': [0xB0, 400, 400], '\u00A3': [0xA3, 556, 556], '\u00B7': [0xB7, 278, 278], '\u00E2': [0xE2, 556, 556], '\u00E9': [0xE9, 556, 556]
  };

  function glyph(ch) {
    var c = ch.charCodeAt(0);
    if (c >= 32 && c <= 126) return { b: c, r: W.regular[c - 32], d: W.bold[c - 32] };
    var e = EXTRA[ch];
    if (e) return { b: e[0], r: e[1], d: e[2] };
    if (ch === '\u2013' || ch === '\u2014') return { b: 45, r: 333, d: 333 };
    return { b: 63, r: 556, d: 611 };
  }

  function width(text, bold, size) {
    var w = 0;
    for (var i = 0; i < text.length; i++) { var g = glyph(text[i]); w += bold ? g.d : g.r; }
    return w * size / 1000;
  }

  function encode(text) {
    var out = '';
    for (var i = 0; i < text.length; i++) {
      var b = glyph(text[i]).b;
      if (b === 40 || b === 41 || b === 92) out += '\\' + String.fromCharCode(b);
      else if (b < 128) out += String.fromCharCode(b);
      else out += '\\' + ('00' + b.toString(8)).slice(-3);
    }
    return out;
  }

  function wrap(text, bold, size, max) {
    var lines = [];
    String(text).split('\n').forEach(function (para) {
      var words = para.split(/\s+/).filter(Boolean), line = '';
      words.forEach(function (w) {
        var next = line ? line + ' ' + w : w;
        if (width(next, bold, size) <= max) { line = next; return; }
        if (line) lines.push(line);
        while (width(w, bold, size) > max) {
          var cut = w.length;
          while (cut > 1 && width(w.slice(0, cut), bold, size) > max) cut--;
          lines.push(w.slice(0, cut)); w = w.slice(cut);
        }
        line = w;
      });
      lines.push(line);
    });
    return lines;
  }

  var PAGE_W = 595.28, PAGE_H = 841.89, M = 50, TOP = PAGE_H - 56, BOTTOM = 64;
  var GREEN = '0.122 0.478 0.322', GREY = '0.36 0.38 0.42', INK = '0.086 0.094 0.114';

  function Doc() { this.pages = []; this.newPage(); }
  Doc.prototype.newPage = function () { this.ops = []; this.pages.push(this.ops); this.y = TOP; };
  Doc.prototype.ensure = function (h) { if (this.y - h < BOTTOM) this.newPage(); };
  Doc.prototype.text = function (str, opt) {
    opt = opt || {};
    var size = opt.size || 10, bold = !!opt.bold, lead = opt.lead || size * 1.38, x = M + (opt.indent || 0);
    var lines = wrap(str, bold, size, PAGE_W - M - x);
    for (var i = 0; i < lines.length; i++) {
      this.ensure(lead);
      this.y -= lead;
      this.ops.push('BT /' + (bold ? 'F2' : 'F1') + ' ' + size + ' Tf ' + (opt.color || INK) + ' rg ' + x.toFixed(2) + ' ' + this.y.toFixed(2) + ' Td (' + encode(lines[i]) + ') Tj ET');
    }
  };
  Doc.prototype.gap = function (h) { this.y -= h; };
  Doc.prototype.rule = function () { this.ensure(10); this.y -= 6; this.ops.push('0.9 0.91 0.93 RG 0.8 w ' + M + ' ' + this.y.toFixed(2) + ' m ' + (PAGE_W - M).toFixed(2) + ' ' + this.y.toFixed(2) + ' l S'); this.y -= 4; };
  Doc.prototype.box = function (lines, opt) {
    var size = 9.5, lead = 13, pad = 9, inner = PAGE_W - 2 * M - 2 * pad, all = [];
    lines.forEach(function (l) { all = all.concat(wrap(l, false, size, inner)); });
    var h = all.length * lead + pad * 2 - 3;
    this.ensure(h + 6);
    var top = this.y - 4;
    this.ops.push((opt && opt.fill || '0.957 0.973 0.961') + ' rg ' + M + ' ' + (top - h).toFixed(2) + ' ' + (PAGE_W - 2 * M).toFixed(2) + ' ' + h.toFixed(2) + ' re f');
    var y = top - pad;
    for (var i = 0; i < all.length; i++) {
      y -= i ? lead : 9.5;
      this.ops.push('BT /F1 ' + size + ' Tf ' + INK + ' rg ' + (M + pad).toFixed(2) + ' ' + y.toFixed(2) + ' Td (' + encode(all[i]) + ') Tj ET');
    }
    this.y = top - h - 6;
  };

  function build(m) {
    var d = new Doc();
    d.text('Blueroll self-audit', { size: 10, bold: true, color: GREEN });
    d.text(m.title + (m.id === 'mock' ? '' : ' audit'), { size: 20, bold: true, lead: 26 });
    d.text('Based on ' + m.system + '. Nation: ' + m.nationLabel + '. Date: ' + m.date + '.', { size: 9.5, color: GREY });
    d.gap(8);
    d.box([m.note, m.displayNote]);
    d.gap(4);
    d.text('Score: ' + m.score.pct + '% (' + m.score.points + ' of ' + m.score.max + ' points). ' + m.band.label + '.', { size: 13, bold: true, lead: 18 });
    d.text(m.band.summary, { size: 10 });
    d.text(m.score.counts.yes + ' Yes, ' + m.score.counts.partly + ' Partly, ' + m.score.counts.no + ' No. Yes scores 2, Partly 1, No 0.', { size: 9, color: GREY });
    if (m.impact) d.text('Area of the inspection this affects most: ' + m.impact.label + ' (' + m.impact.detail + ').', { size: 10 });
    if (m.breakdown) {
      d.gap(6);
      d.text('Score by section', { size: 12, bold: true, lead: 18 });
      m.breakdown.forEach(function (b) { d.text(b.title + ': ' + b.score.pct + '% (' + b.score.points + ' of ' + b.score.max + ')', { size: 10 }); });
    }
    d.gap(6); d.rule();
    d.text('Action plan', { size: 14, bold: true, lead: 20 });
    if (!m.fixes.length) d.text('You answered Yes to every question. Keep your checks and records going and run the audit again after any change to your menu, team or premises.');
    else d.text('In priority order: direct food safety risks first, then answers of No before Partly.', { size: 9, color: GREY });
    m.fixes.forEach(function (f, i) {
      d.ensure(60);
      d.gap(6);
      d.text((i + 1) + '. ' + f.topic + (f.sectionTitle && m.id === 'mock' ? ' (' + f.sectionTitle + ')' : ''), { size: 11, bold: true, lead: 15 });
      d.text(f.severityLabel + '. You answered: ' + f.answerLabel + '. ' + f.basisLabel + '.', { size: 8.5, color: GREEN, indent: 12 });
      d.text('What to do: ' + f.fix, { size: 9.5, indent: 12 });
      d.text('Why the inspector cares: ' + f.why, { size: 9.5, indent: 12 });
      d.text('Source: ' + f.sources.map(function (s) { return s.label + (s.ref ? ', ' + s.ref : ''); }).join('; '), { size: 8, color: GREY, indent: 12 });
    });
    d.gap(6); d.rule();
    d.text('Your answers', { size: 14, bold: true, lead: 20 });
    m.answers.forEach(function (a, i) {
      d.text((i + 1) + '. ' + a.q, { size: 9 });
      d.text('Answer: ' + a.answerLabel, { size: 9, bold: true, indent: 12 });
    });
    d.gap(6); d.rule();
    d.text('Sources', { size: 14, bold: true, lead: 20 });
    m.sources.forEach(function (s) { d.text(s.label + ': ' + s.url, { size: 8.5 }); });
    d.gap(8);
    d.text('Made with the free self-audit at blueroll.app/audit. Blueroll puts your daily checks, temperature logs, cleaning schedule and allergen matrix on your team\'s phones.', { size: 8.5, color: GREY });
    return assemble(d.pages, m);
  }

  function assemble(pages, m) {
    var objs = [], n = pages.length;
    var add = function (s) { objs.push(s); return objs.length; };
    add('<< /Type /Catalog /Pages 2 0 R >>');
    add(null); // pages, filled below
    var f1 = add('<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>');
    var f2 = add('<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold /Encoding /WinAnsiEncoding >>');
    var kids = [];
    pages.forEach(function (ops, i) {
      var foot = 'BT /F1 8 Tf ' + GREY + ' rg ' + M + ' 34 Td (' + encode('Estimate from your own answers, not an official inspection. ' + m.title + ', ' + m.date + '.') + ') Tj ET ' +
        'BT /F1 8 Tf ' + GREY + ' rg ' + (PAGE_W - M - 50).toFixed(2) + ' 34 Td (' + encode('Page ' + (i + 1) + ' of ' + n) + ') Tj ET';
      var content = ops.join('\n') + '\n' + foot;
      var c = add('<< /Length ' + content.length + ' >>\nstream\n' + content + '\nendstream');
      kids.push(add('<< /Type /Page /Parent 2 0 R /MediaBox [0 0 ' + PAGE_W + ' ' + PAGE_H + '] /Resources << /Font << /F1 ' + f1 + ' 0 R /F2 ' + f2 + ' 0 R >> >> /Contents ' + c + ' 0 R >>'));
    });
    objs[1] = '<< /Type /Pages /Kids [' + kids.map(function (k) { return k + ' 0 R'; }).join(' ') + '] /Count ' + n + ' >>';
    var info = add('<< /Title (' + encode('Blueroll self-audit: ' + m.title) + ') /Producer (Blueroll) /Creator (blueroll.app/audit) >>');
    var out = '%PDF-1.4\n%\u00E2\u00E3\u00CF\u00D3\n', offsets = [];
    objs.forEach(function (o, i) { offsets.push(out.length); out += (i + 1) + ' 0 obj\n' + o + '\nendobj\n'; });
    var xref = out.length;
    out += 'xref\n0 ' + (objs.length + 1) + '\n0000000000 65535 f \n';
    offsets.forEach(function (o) { out += ('0000000000' + o).slice(-10) + ' 00000 n \n'; });
    out += 'trailer\n<< /Size ' + (objs.length + 1) + ' /Root 1 0 R /Info ' + info + ' 0 R >>\nstartxref\n' + xref + '\n%%EOF\n';
    var bytes = new Uint8Array(out.length);
    for (var i = 0; i < out.length; i++) bytes[i] = out.charCodeAt(i) & 0xff;
    return bytes;
  }

  var API = { build: build, wrap: wrap, width: width, encode: encode };
  if (typeof module === 'object' && module.exports) module.exports = API;
  else root.BRAuditPDF = API;
})(typeof self !== 'undefined' ? self : this);
