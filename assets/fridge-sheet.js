/* The fridge temperature sheet with the visitor's own fridges on it (fridge-temperature-log.html).
   One layout, two ways to draw it: SVG for the picture on the page and for the PDF pack (_build/build_temperature_pdfs.py
   runs this file in node), and a real PDF made in the browser. Nothing the visitor types leaves the page.
   Fonts and widths: _build/build_fridge_sheet_data.py. */
(function (root) {
  'use strict';
  var D = /* DATA */ {"fonts":{"400":{"asc":1005,"desc":-295,"cap":710,"box":[-200,-220,1031,940],"w":[250,213,346,478,629,802,620,178,274,274,430,558,201,419,201,480,663,384,619,613,615,626,593,524,604,593,297,297,544,540,544,559,906,668,680,703,694,603,590,700,713,270,597,640,580,877,743,739,650,733,672,640,552,689,667,945,606,576,544,347,455,347,426,557,248,551,595,546,595,561,395,594,581,244,260,590,267,877,581,573,595,595,379,520,392,575,536,819,585,537,537,389,264,389,523,0,727,0,201,0,366,571,0,0,362,0,0,331,1088,0,0,0,0,203,203,368,368,312,591,907,403,894,0,331,958,0,0,0,250,213,546,611,624,576,264,549,350,828,401,533,500,0,635,356,404,538,348,332,248,575,596,201,317,242,419,537,732,800,782,559,668,668,668,668,668,669,972,703,603,603,603,603,270,270,270,270,694,743,739,739,739,739,739,502,739,689,689,689,689,576,620,587,551,551,551,551,551,551,919,546,561,561,561,561,244,244,244,244,573,581,573,573,573,573,573,540,573,575,575,575,575,537,595,537]},"600":{"asc":1005,"desc":-295,"cap":710,"box":[-200,-228,1060,952],"w":[236,243,376,552,656,818,677,195,306,306,424,566,225,418,225,508,683,427,642,637,643,656,615,538,644,618,306,306,548,548,548,581,944,709,695,724,708,615,600,726,719,290,617,672,586,902,748,763,664,757,689,668,584,699,709,991,660,613,577,375,485,375,450,560,268,580,621,580,621,591,429,620,601,269,308,628,297,892,601,603,621,621,409,553,427,597,584,839,628,570,567,401,284,401,523,0,752,0,225,0,423,654,0,0,394,0,0,364,1109,0,0,0,0,232,232,431,431,345,594,910,412,904,0,364,984,0,0,0,236,243,580,635,630,613,284,587,404,824,422,607,508,0,644,367,420,546,364,357,268,597,640,225,325,268,437,616,770,830,827,581,709,709,709,709,709,713,1019,724,615,615,615,615,290,290,290,290,708,748,763,763,763,763,763,528,763,699,699,699,699,613,634,633,580,580,580,580,580,580,945,580,591,591,591,591,269,269,269,269,603,601,603,603,603,603,603,556,603,597,597,597,597,570,614,570]},"700":{"asc":1005,"desc":-295,"cap":710,"box":[-200,-232,1074,958],"w":[228,257,390,589,670,825,706,203,323,323,422,570,236,417,236,522,693,449,653,650,656,671,627,544,664,631,311,311,550,552,550,591,962,730,703,734,716,622,604,738,721,300,627,689,589,915,750,776,672,769,697,681,599,703,730,1015,688,631,594,390,501,390,461,561,278,594,634,598,634,605,447,634,611,281,331,647,313,900,611,618,634,634,425,570,445,607,609,849,650,586,583,408,294,408,523,0,765,0,236,0,452,695,0,0,410,0,0,381,1120,0,0,0,0,247,247,462,462,362,595,911,416,910,0,381,998,0,0,0,228,257,598,647,633,631,294,606,432,822,432,645,512,0,649,373,428,550,372,369,278,607,661,236,328,282,446,655,790,846,849,591,730,730,730,730,730,736,1042,734,622,622,622,622,300,300,300,300,716,750,776,776,776,776,776,540,776,703,703,703,703,631,642,656,594,594,594,594,594,594,959,598,605,605,605,605,281,281,281,281,618,611,618,618,618,618,618,564,618,607,607,607,607,586,624,586]}},"mark":[["M",188.0,0.0],["L",188.0,174.1],["C",303.8,133.2,432.8,171.9,506.9,269.8],["C",581.0,367.8,583.2,502.5,512.3,602.8],["C",441.3,703.1,313.7,745.9,196.6,708.7],["C",79.5,671.5,0.0,562.8,-0.0,440.0],["L",0.0,0.0],["L",188.0,0.0],["Z"],["M",376.0,440.0],["C",376.0,388.1,333.9,346.0,282.0,346.0],["C",230.1,346.0,188.0,388.1,188.0,440.0],["C",188.0,491.9,230.1,534.0,282.0,534.0],["C",333.9,534.0,376.0,491.9,376.0,440.0],["Z"],["M",750.7,710.0],["C",699.5,710.0,659.8,697.2,631.5,671.6],["C",603.2,646.0,589.1,604.3,589.1,546.6],["L",589.1,0.0],["L",778.7,0.0],["L",778.7,525.2],["C",778.7,543.6,783.0,556.6,791.5,564.1],["C",800.0,571.7,812.2,575.5,828.0,575.5],["L",857.7,575.5],["L",857.7,710.0],["L",750.7,710.0],["Z"],["M",1070.9,722.0],["C",1014.4,722.0,970.6,704.2,939.6,668.5],["C",908.6,632.8,893.1,582.7,893.1,518.1],["L",893.1,170.4],["L",1082.7,170.4],["L",1082.7,475.0],["C",1082.7,510.3,1087.5,536.0,1097.2,552.0],["C",1106.9,568.0,1122.1,576.0,1142.8,576.0],["C",1166.9,576.0,1185.2,567.3,1197.7,549.9],["C",1210.2,532.5,1216.4,504.3,1216.4,465.3],["L",1216.4,170.4],["L",1406.0,170.4],["L",1406.0,710.0],["L",1235.7,710.0],["L",1229.0,541.6],["L",1250.7,543.8],["C",1245.1,603.7,1227.3,648.4,1197.3,677.9],["C",1167.3,707.3,1125.2,722.0,1070.9,722.0],["Z"],["M",1746.7,722.0],["C",1689.0,722.0,1638.7,710.3,1595.6,687.0],["C",1552.6,663.7,1519.2,630.9,1495.3,588.6],["C",1471.5,546.3,1459.6,496.9,1459.6,440.2],["C",1459.6,383.5,1471.5,334.2,1495.3,292.3],["C",1519.2,250.3,1552.6,217.5,1595.6,193.9],["C",1638.6,170.2,1688.9,158.4,1746.6,158.4],["C",1804.1,158.4,1853.9,170.5,1895.9,194.7],["C",1938.0,219.0,1970.3,253.4,1992.8,297.9],["C",2015.4,342.4,2026.7,395.0,2026.7,455.6],["L",2026.7,489.2],["L",1655.1,489.2],["C",1656.5,522.9,1665.9,547.8,1683.3,564.0],["C",1700.7,580.1,1723.1,588.2,1750.6,588.2],["C",1770.5,588.2,1787.5,584.4,1801.5,576.7],["C",1815.5,569.0,1825.6,555.7,1831.7,536.7],["L",2019.6,546.6],["C",2005.0,604.1,1973.2,647.8,1924.3,677.5],["C",1875.4,707.2,1816.2,722.0,1746.7,722.0],["Z"],["M",1655.1,386.4],["L",1836.7,386.4],["C",1835.9,354.3,1827.3,329.9,1811.0,313.3],["C",1794.6,296.6,1773.1,288.3,1746.6,288.3],["C",1721.3,288.3,1700.2,297.1,1683.5,314.8],["C",1666.8,332.4,1657.3,356.3,1655.1,386.4],["Z"],["M",2080.1,710.0],["L",2080.1,170.4],["L",2263.5,170.4],["L",2269.4,339.0],["L",2255.7,336.9],["C",2265.6,277.5,2281.5,234.9,2303.5,209.1],["C",2325.5,183.3,2356.4,170.4,2396.3,170.4],["L",2442.6,170.4],["L",2442.6,321.4],["L",2394.5,321.4],["C",2365.9,321.4,2342.4,324.3,2324.1,330.2],["C",2305.8,336.0,2292.2,346.0,2283.2,360.2],["C",2274.2,374.4,2269.7,394.3,2269.7,419.8],["L",2269.7,710.0],["L",2080.1,710.0],["Z"],["M",2752.6,722.0],["C",2694.3,722.0,2643.5,710.3,2600.1,687.0],["C",2556.8,663.7,2523.0,630.9,2498.8,588.6],["C",2474.7,546.3,2462.6,496.9,2462.6,440.2],["C",2462.6,383.5,2474.7,334.2,2498.8,292.2],["C",2523.0,250.3,2556.8,217.5,2600.1,193.8],["C",2643.5,170.2,2694.3,158.4,2752.6,158.4],["C",2810.9,158.4,2861.7,170.2,2905.1,193.8],["C",2948.4,217.5,2982.2,250.3,3006.4,292.2],["C",3030.5,334.2,3042.6,383.5,3042.6,440.2],["C",3042.6,496.9,3030.5,546.3,3006.4,588.6],["C",2982.2,630.9,2948.4,663.7,2905.1,687.0],["C",2861.7,710.3,2810.9,722.0,2752.6,722.0],["Z"],["M",2752.6,585.4],["C",2783.3,585.4,2806.9,572.8,2823.4,547.7],["C",2839.9,522.6,2848.1,486.8,2848.1,440.2],["C",2848.1,394.2,2839.9,358.5,2823.4,333.1],["C",2806.9,307.7,2783.3,295.0,2752.6,295.0],["C",2721.9,295.0,2698.3,307.7,2681.8,333.1],["C",2665.3,358.5,2657.1,394.2,2657.1,440.2],["C",2657.1,486.8,2665.3,522.6,2681.8,547.7],["C",2698.3,572.8,2721.9,585.4,2752.6,585.4],["Z"],["M",3248.7,710.0],["C",3197.5,710.0,3157.8,697.2,3129.5,671.6],["C",3101.2,646.0,3087.1,604.3,3087.1,546.6],["L",3087.1,0.0],["L",3276.7,0.0],["L",3276.7,525.2],["C",3276.7,543.6,3281.0,556.6,3289.5,564.1],["C",3298.0,571.7,3310.2,575.5,3326.0,575.5],["L",3355.7,575.5],["L",3355.7,710.0],["L",3248.7,710.0],["Z"],["M",3552.7,710.0],["C",3501.5,710.0,3461.8,697.2,3433.5,671.6],["C",3405.2,646.0,3391.1,604.3,3391.1,546.6],["L",3391.1,0.0],["L",3580.7,0.0],["L",3580.7,525.2],["C",3580.7,543.6,3585.0,556.6,3593.5,564.1],["C",3602.0,571.7,3614.2,575.5,3630.0,575.5],["L",3659.7,575.5],["L",3659.7,710.0],["L",3552.7,710.0],["Z"]]} /* /DATA */;
  var W = 595.28, H = 841.89, MM = 72 / 25.4, X = 13 * MM, R = W - X, TOP = 120;
  var DEEP = '#11523a', TINT = '#d9e9e0', HEAD = '#0a3d2c', INK = '#16181d', SOFT = '#454b53', QUIET = '#8a9099', GRID = '#a9b9b0', RULE = '#5d6a64';
  var MAX = 10, DAYS = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'], DEG = '°C', NDASH = '–';
  var CP = '€\u0000‚ƒ„…†‡ˆ‰Š‹Œ\u0000Ž\u0000\u0000‘’“”•–—˜™š›œ\u0000žŸ';
  var LETTERS = { 'ł': 'l', 'Ł': 'L', 'ı': 'i', 'đ': 'd', 'Đ': 'D', '−': NDASH };

  function code(ch) {
    var c = ch.charCodeAt(0);
    if (c >= 32 && c < 127 || c >= 160 && c < 256) return c;
    var i = c ? CP.indexOf(ch) : -1;
    return i < 0 ? 0 : 128 + i;
  }
  function has(ch) { var c = code(ch); return c > 0 && D.fonts[400].w[c - 32] > 0; }
  /* Only the letters the sheet's font has: others lose their accent or are left out, the same on screen and in the PDF. */
  function clean(s, max) {
    var out = '';
    String(s || '').split('').forEach(function (ch) {
      ch = LETTERS[ch] || ch;
      if (!has(ch) && ch.normalize) ch = ch.normalize('NFD').charAt(0);
      if (has(ch)) out += ch;
    });
    return out.replace(/\s+/g, ' ').trim().slice(0, max || 60);
  }
  function width(s, size, weight, track) {
    var w = D.fonts[weight].w, n = 0;
    for (var i = 0; i < s.length; i++) n += w[code(s.charAt(i)) - 32] || 0;
    return n * size / 1000 + (track || 0) * size * s.length;
  }
  function fit(s, size, weight, max) {
    var z = size;
    while (z > size * 0.74 && width(s, z, weight) > max) z -= 0.25;
    if (width(s, z, weight) > max) {
      while (s.length > 1 && width(s + '…', z, weight) > max) s = s.slice(0, -1);
      s = s.trim() + '…';
    }
    return { s: s, size: z };
  }

  /* One line if it fits, else two, broken at the space nearest the middle. */
  function wrap(s, size, weight, max) {
    if (width(s, size, weight) <= max || s.indexOf(' ') < 0) return [s];
    var best = -1;
    for (var i = 0; i < s.length; i++) if (s.charAt(i) === ' ' && (best < 0 || Math.abs(i - s.length / 2) < Math.abs(best - s.length / 2))) best = i;
    return [s.slice(0, best), s.slice(best + 1)];
  }

  function Page() { this.ops = []; }
  Page.prototype.rect = function (x, y, w, h, color) { this.ops.push(['r', x, y, w, h, color]); };
  Page.prototype.line = function (x1, y1, x2, y2, color, w) { this.ops.push(['l', x1, y1, x2, y2, color, w || 0.75]); };
  /* al: 'l' left, 'c' centre, 'r' right of x */
  Page.prototype.text = function (x, y, s, size, weight, color, al, track) {
    if (!s) return;
    if (al && al !== 'l') x -= width(s, size, weight, track) / (al === 'c' ? 2 : 1);
    this.ops.push(['t', x, y, s, size, weight, color, track || 0]);
  };
  Page.prototype.fitted = function (x, y, s, size, weight, color, al, max) {
    var f = fit(s, size, weight, max);
    this.text(x, y, f.s, f.size, weight, color, al);
  };

  function head(p, lead) {
    p.rect(0, 0, W, TOP, DEEP);
    p.ops.push(['m', X, 8 * MM, 4 * MM]);
    p.text(X, 76.5, 'Fridge temperature log', 35, 700, '#ffffff', 'l', -0.035);
    p.text(X, 98.6, lead, 9.5, 400, '#d3e5db');
  }
  function field(p, x1, x2, y, label, value) {
    p.text(x1, y - 4.6, label, 9, 600, INK);
    var a = x1 + width(label, 9, 600) + 2.2 * MM;
    p.line(a, y, x2, y, RULE);
    if (value) p.fitted(a + 4, y - 4.6, value, 10.5, 600, INK, 'l', x2 - a - 6);
  }
  function two(p, y, a, av, b, bv) {
    var mid = X + (R - X - 9 * MM) / 2;
    field(p, X, mid, y, a, av);
    field(p, mid + 9 * MM, R, y, b, bv);
  }
  /* Runs of [text, weight] on one line */
  function runs(p, x, y, list, size) {
    list.forEach(function (r) { p.text(x, y, r[0], size, r[1], r[1] > 400 ? INK : SOFT); x += width(r[0] + ' ', size, r[1]); });
  }
  function rule(p, y) {
    runs(p, X, y, [['Fridges:', 600], ['5' + DEG + ' or below is the target, 8' + DEG + ' is the legal limit in England, Wales and Northern Ireland.', 400],
                   ['Freezers:', 600], [NDASH + '18' + DEG + ' or below.', 400]], 8.5);
    runs(p, X, y + 11.5, [['Circle any reading out of range, write down what you did, and recheck.', 400]], 8.5);
  }
  function foot(p, i, n) {
    p.text(X, H - 8 * MM - 2.5, 'blueroll.app · Free fridge temperature log', 8, 400, QUIET);
    if (n > 1) p.text(R, H - 8 * MM - 2.5, 'Page ' + (i + 1) + ' of ' + n, 8, 400, QUIET, 'r');
  }
  var LEAD = 'Read at opening and before close, from the display or a clean probe between packs. Write the number, not a tick.';
  var LEAD1 = 'Read at opening, from the display or a clean probe between packs. Write the number, not a tick.';
  function target(u) { return u.freezer ? NDASH + '18' + DEG : '5' + DEG; }
  function named(units) {
    var n = { f: 0, z: 0 };
    return units.map(function (u) { var k = u.freezer ? 'z' : 'f'; n[k]++; return u.name || (u.freezer ? 'Freezer ' : 'Fridge ') + n[k]; });
  }

  function week(c) {
    var p = new Page(), y = TOP + 11.2 * MM, names = named(c.units), rows = [], half = c.twice ? [' · AM', ' · PM'] : [''];
    head(p, c.twice ? LEAD : LEAD1);
    two(p, y, 'Week starting', '', 'Business', c.business);
    c.units.forEach(function (u, i) { half.forEach(function (h) { rows.push([names[i], h, target(u) + ' or below']); }); });
    rows.push(['Probe check (ice water)', '', '0' + DEG + ', ' + NDASH + '1 to +1']);
    half.forEach(function (h) { rows.push(['Initials', h, '']); });
    y += 4.2 * MM;
    var hh = 23, left = H - y - hh - 177.5, rh = Math.min(left / rows.length, 35), more = Math.floor((left - rh * rows.length) / 24.4);
    var a = (R - X) * 0.3, b = (R - X) * 0.14, d = (R - X - a - b) / 7, end = y + hh + rh * rows.length, i;
    p.rect(X, y, R - X, hh, TINT);
    p.text(X + 5.7, y + 14.7, 'Unit', 9, 700, HEAD);
    p.text(X + a + 5.7, y + 14.7, 'Target', 9, 700, HEAD);
    rows.forEach(function (r, k) {
      var ry = y + hh + rh * k, base = ry + rh / 2 + 3.2, tail = width(r[1], 9, 600), f = fit(r[0], 9, 600, a - 9 - tail);
      if (k) p.line(X, ry, R, ry, GRID);
      p.text(X + 5.7, base, f.s, f.size, 600, INK);
      p.text(X + 5.7 + width(f.s, f.size, 600), base, r[1], 9, 600, INK);
      p.text(X + a + 5.7, base, r[2], 8.5, 400, SOFT);
    });
    for (i = 0; i < 7; i++) {
      p.line(X + a + b + d * i, y, X + a + b + d * i, end, GRID);
      p.text(X + a + b + d * (i + 0.5), y + 14.7, DAYS[i], 8.5, 700, HEAD, 'c');
    }
    p.line(X, y + hh, R, y + hh, DEEP, 1);
    box(p, X, y, R, end);
    rule(p, end + 14);
    y = end + 48;
    p.text(X, y, 'Out-of-range readings and what you did', 9, 600, INK);
    for (i = 1; i <= 2 + more; i++) p.line(X, y + 3 + 24.4 * i, R, y + 3 + 24.4 * i, '#8e9c95');
    two(p, H - 8 * MM - 24, 'Checked by (manager)', '', 'Date', '');
    foot(p, 0, 1);
    return [p];
  }
  function box(p, x1, y1, x2, y2) {
    p.line(x1, y1, x2, y1, DEEP, 1); p.line(x1, y2, x2, y2, DEEP, 1); p.line(x1, y1, x1, y2, DEEP, 1); p.line(x2, y1, x2, y2, DEEP, 1);
  }

  function month(c) {
    var all = c.units.length, n = Math.ceil(all / (c.twice ? 6 : 8)), per = Math.ceil(all / n), out = [];
    for (var i = 0; i < n; i++) out.push(monthPage(c, c.units.slice(i * per, i * per + per), i, n));
    return out;
  }
  function monthPage(c, units, index, count) {
    var p = new Page(), y = TOP + 11.2 * MM, k = c.twice ? 2 : 1, day = 25, ini = c.twice ? 25 : 37, i;
    head(p, c.twice ? LEAD : LEAD1);
    two(p, y, 'Month', '', 'Business', c.business);
    y += 4.2 * MM;
    var cell = Math.min((R - X - day - ini * k - 92) / (units.length * k), c.twice ? 46 : 62), x = X + day, uw = cell * k;
    /* Narrow columns: names go on two lines, and AM and PM move down with the header. */
    var names = units.map(function (u) { return u.name && uw < 75 ? wrap(u.name, 8.5, 700, uw - 6) : [u.name]; });
    var low = !c.twice || names.some(function (n) { return n.length > 1; }) ? 10.5 : 0, hh = c.twice ? 46 + low : 46;
    var rh = (H - y - hh - 106) / 31, end = y + hh + rh * 31;
    p.rect(X, y, R - X, hh, TINT);
    for (i = 1; i <= 31; i++) {
      var ry = y + hh + rh * (i - 1);
      if (i > 1) p.line(X, ry, R, ry, '#b5c3bb', 0.6);
      p.text(X + day / 2, ry + rh / 2 + 3, String(i), 8.5, 600, INK, 'c');
    }
    units.forEach(function (u, n) {
      if (u.name) names[n].forEach(function (t, k) { p.fitted(x + uw / 2, y + 12.5 + 10.5 * k, t, uw < 75 ? 8.5 : 9, 700, HEAD, 'c', uw - 5); });
      else p.line(x + 6, y + 15, x + uw - 6, y + 15, RULE, 0.6);
      p.text(x + uw / 2, y + (c.twice ? 24.5 + low : 39), target(u) + (uw > 70 ? ' or below' : ''), 7.5, 400, SOFT, 'c');
      if (c.twice) {
        p.text(x + cell / 2, y + 39 + low, 'AM', 7.5, 700, HEAD, 'c');
        p.text(x + cell * 1.5, y + 39 + low, 'PM', 7.5, 700, HEAD, 'c');
        p.line(x + cell, y + 30 + low, x + cell, end, '#c9d5ce', 0.6);
      }
      p.line(x, y, x, end, '#6f8f80', 0.9);
      x += uw;
    });
    p.line(x, y, x, end, '#6f8f80', 0.9);
    p.text(x + ini * k / 2, y + 12.5, 'Initials', 8.5, 700, HEAD, 'c');
    if (c.twice) {
      p.text(x + ini / 2, y + 39 + low, 'AM', 7.5, 700, HEAD, 'c');
      p.text(x + ini * 1.5, y + 39 + low, 'PM', 7.5, 700, HEAD, 'c');
      p.line(x + ini, y + 30 + low, x + ini, end, '#c9d5ce', 0.6);
    }
    x += ini * k;
    p.line(x, y, x, end, GRID);
    p.text(x + 5, y + 12.5, 'Out of range:', 8.5, 700, HEAD);
    p.text(x + 5, y + 23.5, 'what you did', 8.5, 700, HEAD);
    p.text(X + day / 2, y + 12.5, 'Day', 8.5, 700, HEAD, 'c');
    p.line(X, y + hh, R, y + hh, DEEP, 1);
    box(p, X, y, R, end);
    rule(p, end + 13.5);
    two(p, H - 8 * MM - 22, 'Checked by (manager)', '', 'Date', '');
    foot(p, index, count);
    return p;
  }

  function pages(c) {
    var units = (c.units || []).slice(0, MAX).map(function (u) { return { name: clean(u.name, 40), freezer: !!u.freezer }; });
    if (!units.length) units = [{ name: '', freezer: false }];
    var k = { units: units, twice: c.twice !== false, business: clean(c.business, 60) };
    return c.period === 'week' ? week(k) : month(k);
  }

  function n2(v) { return String(Math.round(v * 100) / 100); }
  function esc(s) { return s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function svg(p, label) {
    var out = p.ops.map(function (o) {
      if (o[0] === 'r') return '<rect x="' + n2(o[1]) + '" y="' + n2(o[2]) + '" width="' + n2(o[3]) + '" height="' + n2(o[4]) + '" fill="' + o[5] + '"/>';
      if (o[0] === 'l') return '<path d="M' + n2(o[1]) + ' ' + n2(o[2]) + 'L' + n2(o[3]) + ' ' + n2(o[4]) + '" stroke="' + o[5] + '" stroke-width="' + o[6] + '"/>';
      if (o[0] === 'm') {
        var z = o[3] / 722;
        return '<path fill="#fff" transform="translate(' + n2(o[1]) + ' ' + n2(o[2]) + ') scale(' + z.toFixed(6) + ')" d="' + D.mark.map(function (m) { return m[0] + m.slice(1).join(' '); }).join('') + '"/>';
      }
      return '<text x="' + n2(o[1]) + '" y="' + n2(o[2]) + '" font-size="' + n2(o[4]) + '" font-weight="' + o[5] + '" fill="' + o[6] + '"' + (o[7] ? ' letter-spacing="' + n2(o[7] * o[4]) + '"' : '') + '>' + esc(o[3]) + '</text>';
    }).join('');
    return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ' + W + ' ' + H + '" font-family="Geist, Arial, sans-serif" role="img" aria-label="' + esc(label || 'Fridge temperature log') + '"><rect width="' + W + '" height="' + H + '" fill="#fff"/>' + out + '</svg>';
  }

  function rgb(c) { return [1, 3, 5].map(function (i) { return (parseInt(c.substr(i, 2), 16) / 255).toFixed(3); }).join(' '); }
  function str(s) {
    var out = '';
    for (var i = 0; i < s.length; i++) { var c = code(s.charAt(i)); out += (c === 40 || c === 41 || c === 92 ? '\\' : '') + String.fromCharCode(c); }
    return '(' + out + ')';
  }
  /* fonts: {400: Uint8Array, ...}; a font that did not load falls back to Helvetica */
  function pdf(list, fonts) {
    var parts = [], len = 0, at = [], weights = [400, 600, 700], objs = 3 + weights.length * 3 + list.length * 2;
    function put(x) {
      var b = x;
      if (typeof x === 'string') { b = new Uint8Array(x.length); for (var i = 0; i < x.length; i++) b[i] = x.charCodeAt(i) & 255; }
      parts.push(b); len += b.length;
    }
    function obj(n, body) { at[n] = len; put(n + ' 0 obj\n' + body + '\nendobj\n'); }
    function stream(n, dict, data) { at[n] = len; put(n + ' 0 obj\n<<' + dict + '/Length ' + data.length + '>>\nstream\n'); put(data); put('\nendstream\nendobj\n'); }
    put('%PDF-1.4\n%âãÏÓ\n');
    var first = 4 + weights.length * 3;
    obj(1, '<</Type/Catalog/Pages 2 0 R/Lang(en-GB)/ViewerPreferences<</DisplayDocTitle true>>>>');
    obj(2, '<</Type/Pages/Count ' + list.length + '/Kids[' + list.map(function (_, i) { return first + i * 2 + ' 0 R'; }).join(' ') + ']>>');
    obj(3, '<</Title(Fridge temperature log)/Creator(blueroll.app)>>');
    weights.forEach(function (w, i) {
      var n = 4 + i * 3, f = D.fonts[w], data = fonts && fonts[w];
      if (!data) {
        obj(n, '<</Type/Font/Subtype/Type1/BaseFont/Helvetica' + (w > 400 ? '-Bold' : '') + '/Encoding/WinAnsiEncoding>>');
        obj(n + 1, 'null'); obj(n + 2, 'null');
        return;
      }
      obj(n, '<</Type/Font/Subtype/TrueType/BaseFont/GEIST' + 'A' + '+Geist-' + w + '/Encoding/WinAnsiEncoding/FirstChar 32/LastChar 255/Widths[' + f.w.join(' ') + ']/FontDescriptor ' + (n + 1) + ' 0 R>>');
      obj(n + 1, '<</Type/FontDescriptor/FontName/GEISTA+Geist-' + w + '/Flags 32/FontBBox[' + f.box.join(' ') + ']/ItalicAngle 0/Ascent ' + f.asc + '/Descent ' + f.desc + '/CapHeight ' + f.cap + '/StemV ' + (w > 400 ? 120 : 80) + '/FontFile2 ' + (n + 2) + ' 0 R>>');
      stream(n + 2, '/Length1 ' + data.length, data);
    });
    list.forEach(function (p, i) {
      var n = first + i * 2, s = p.ops.map(function (o) {
        if (o[0] === 'r') return rgb(o[5]) + ' rg ' + n2(o[1]) + ' ' + n2(H - o[2] - o[4]) + ' ' + n2(o[3]) + ' ' + n2(o[4]) + ' re f';
        if (o[0] === 'l') return rgb(o[5]) + ' RG ' + o[6] + ' w ' + n2(o[1]) + ' ' + n2(H - o[2]) + ' m ' + n2(o[3]) + ' ' + n2(H - o[4]) + ' l S';
        if (o[0] === 'm') {
          var z = o[3] / 722;
          return 'q 1 1 1 rg ' + z.toFixed(6) + ' 0 0 ' + (-z).toFixed(6) + ' ' + n2(o[1]) + ' ' + n2(H - o[2]) + ' cm ' + D.mark.map(function (m) { return m.slice(1).join(' ') + ' ' + { M: 'm', L: 'l', C: 'c', Z: 'h' }[m[0]]; }).join(' ') + ' f Q';
        }
        return 'BT /F' + o[5] + ' ' + n2(o[4]) + ' Tf ' + rgb(o[6]) + ' rg ' + n2(o[7] * o[4]) + ' Tc ' + n2(o[1]) + ' ' + n2(H - o[2]) + ' Td ' + str(o[3]) + ' Tj ET';
      }).join('\n');
      var bytes = new Uint8Array(s.length);
      for (var j = 0; j < s.length; j++) bytes[j] = s.charCodeAt(j) & 255;
      obj(n, '<</Type/Page/Parent 2 0 R/MediaBox[0 0 ' + W + ' ' + H + ']/Resources<</Font<<' + weights.map(function (w, k) { return '/F' + w + ' ' + (4 + k * 3) + ' 0 R'; }).join('') + '>>>>/Contents ' + (n + 1) + ' 0 R>>');
      stream(n + 1, '', bytes);
    });
    var start = len, x = 'xref\n0 ' + (objs + 1) + '\n0000000000 65535 f \n';
    for (var k = 1; k <= objs; k++) x += ('0000000000' + at[k]).slice(-10) + ' 00000 n \n';
    put(x + 'trailer\n<</Size ' + (objs + 1) + '/Root 1 0 R/Info 3 0 R>>\nstartxref\n' + start + '\n%%EOF\n');
    var all = new Uint8Array(len), o = 0;
    parts.forEach(function (b) { all.set(b, o); o += b.length; });
    return all;
  }

  var api = { pages: pages, svg: svg, pdf: pdf, max: MAX };
  if (typeof module !== 'undefined' && module.exports) { module.exports = api; return; }

  /* ---------------------------------------------------------------- the page */
  var box0 = document.getElementById('fs');
  if (!box0) return;
  var list = box0.querySelector('.fs-list'), add = box0.querySelector('.fs-add'), view = box0.querySelector('.fs-view'), said = box0.querySelector('.fs-pages');
  var row0 = list.querySelector('.fs-row').cloneNode(true), fonts = null;

  function state() {
    return {
      period: box0.querySelector('input[name="fs-period"]:checked').value,
      twice: box0.querySelector('input[name="fs-checks"]:checked').value === '2',
      business: box0.querySelector('#fs-business').value,
      units: [].map.call(list.querySelectorAll('.fs-row'), function (r) { return { name: r.querySelector('input').value, freezer: r.querySelector('select').value === 'freezer' }; })
    };
  }
  function label() {
    var rows = list.querySelectorAll('.fs-row');
    [].forEach.call(rows, function (r, i) {
      r.querySelector('input').setAttribute('aria-label', 'Name of unit ' + (i + 1));
      r.querySelector('select').setAttribute('aria-label', 'Fridge or freezer, unit ' + (i + 1));
      r.querySelector('button').setAttribute('aria-label', 'Remove unit ' + (i + 1));
      r.querySelector('button').style.visibility = rows.length > 1 ? '' : 'hidden';
    });
    add.hidden = rows.length >= MAX;
  }
  function draw() {
    var c = state(), p = pages(c);
    view.innerHTML = svg(p[0], (c.period === 'week' ? 'Weekly' : 'Monthly') + ' fridge temperature sheet with your fridges');
    said.textContent = p.length > 1 ? 'This makes ' + p.length + ' pages. The first one is shown.' : '';
  }
  function load() {
    if (!fonts) fonts = Promise.all([400, 600, 700].map(function (w) {
      return fetch('/assets/fonts/geist-' + w + '.ttf').then(function (r) { if (!r.ok) throw r.status; return r.arrayBuffer(); })
        .then(function (b) { return new Uint8Array(b); }).catch(function () { return null; });
    })).then(function (f) { return { 400: f[0], 600: f[1], 700: f[2] }; });
    return fonts;
  }
  function changed() { load(); draw(); }
  list.addEventListener('input', changed);
  list.addEventListener('change', changed);
  list.addEventListener('click', function (e) {
    var b = e.target.closest('button');
    if (!b) return;
    var r = b.closest('.fs-row'), near = r.nextElementSibling || r.previousElementSibling;
    if (!near) return;
    r.remove(); label(); changed(); near.querySelector('input').focus();
  });
  add.addEventListener('click', function () {
    if (list.querySelectorAll('.fs-row').length >= MAX) return;
    var r = row0.cloneNode(true);
    r.querySelector('input').value = '';
    r.querySelector('input').placeholder = 'Name';
    r.querySelector('select').value = 'fridge';
    list.appendChild(r); label(); changed(); r.querySelector('input').focus();
  });
  box0.addEventListener('change', function (e) { if (e.target.type === 'radio') changed(); });
  box0.querySelector('#fs-business').addEventListener('input', changed);
  label();

  root.brFridgeSheet = {
    download: function () {
      var c = state(), p = pages(c);
      if (typeof gtag === 'function') gtag('event', 'fridge_sheet_make', { period: c.period, checks: c.twice ? 2 : 1, units: c.units.length });
      return load().then(function (f) {
        var url = URL.createObjectURL(new Blob([pdf(p, f)], { type: 'application/pdf' })), a = document.createElement('a');
        a.href = url; a.download = 'fridge-temperature-log-' + c.period + '.pdf';
        document.body.appendChild(a); a.click(); a.remove();
        setTimeout(function () { URL.revokeObjectURL(url); }, 60000);
      });
    }
  };
  /* The "PDF" button next to Excel and Word gives the visitor's own sheet here, also after more changes. */
  var gate = box0.querySelector('[data-gate]');
  gate.addEventListener('click', function (e) {
    var a = e.target.closest('.g-file');
    if (a && /\.pdf$/.test(a.getAttribute('href'))) { e.preventDefault(); root.brFridgeSheet.download(); }
  });
})(typeof window !== 'undefined' ? window : this);
