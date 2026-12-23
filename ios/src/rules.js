// ---- Text rules -------------------------------------------------------
// Bullets that are never ordinary prose (includes Word/Symbol-font glyphs).
var BULLET = /^([ \t]*)([\u2022\u2023\u2043\u2219\u25A0\u25A1\u25AA\u25AB\u25B6\u25B8\u25BA\u25C6\u25C7\u25CB\u25CF\u25E6\u2713\u2714\u27A2\u27A4\uF000-\uF0FF])[ \t]*(.*)$/u;
// Markers that could also just be a wrapped line starting with a dash.
var DASH = /^([ \t]*)([-*\u00B7\u2013\u2014]|o)(?:[ \t]+(.*))?$/u;
// 1.  1)  (1)  [1]  1.2  a)  (a)  iv.  and Chinese numbering.
var NUMBER = /^[ \t]*(?:\d{1,3}[.)](?=\s|$|\p{Script=Han})|\d{1,3}[\u3001\uFF0E\uFF09]|[(\uFF08\[](?:\d{1,3}|[a-z]|[ivx]{1,5}|[\u4E00\u4E8C\u4E09\u56DB\u4E94\u516D\u4E03\u516B\u4E5D\u5341]{1,3})[)\uFF09\]]|\d{1,2}(?:\.\d{1,2})+\.?(?=\s)|(?:[A-Za-z]|[ivx]{1,5})[.)](?=\s|$)|[\u4E00\u4E8C\u4E09\u56DB\u4E94\u516D\u4E03\u516B\u4E5D\u5341]{1,3}\u3001|\u7B2C[\u4E00\u4E8C\u4E09\u56DB\u4E94\u516D\u4E03\u516B\u4E5D\u5341\d]{1,3}[\u7AE0\u8282\u6761]|[\u2460-\u2473])/u;
var ENDS = /[.!?:;\u2026\u3002\uFF01\uFF1F\uFF1A\uFF1B]["'\u2019\u201D)\]\uFF09\u300D\u300B]*$/u;

// "et al." or an initial ("A.") at the end of a line does not end a sentence.
function ends(s) {
  return ENDS.test(s) && !/(?:^|[\s.(])(?:\p{Lu}|al|vs|cf|e\.g|i\.e|Figs?|Eqs?|Nos?|pp?|[Vv]ol|Dr|Prof|Mrs?|Ms)\.$/u.test(s);
}

// Two or more numbers at the end of the line: a table row.
var ROW = /(?:\s[-+(\u2212]?\d[\d.,]*[^\s\d.,]{0,3}){2,}$/u;

// Some PDFs hand over dictionary "radicals" that look exactly like ordinary characters (U+2F00 for
// U+4E00, U+2ED3 for U+957F), or ligatures (U+FB03 for ffi). They look right, but searching fails.
var RADICAL = {
  "\u2E8E":"\u5140", "\u2E9F":"\u6BCD", "\u2EA0":"\u6C11", "\u2EA9":"\u738B", "\u2EB4":"\u7F51",
  "\u2EC1":"\u864E", "\u2EC4":"\u897F", "\u2EC5":"\u89C1", "\u2EC6":"\u89D2", "\u2EC9":"\u8D1D",
  "\u2ECB":"\u8F66", "\u2ED1":"\u9577", "\u2ED3":"\u957F", "\u2ED4":"\u95E8", "\u2ED8":"\u9752",
  "\u2ED9":"\u97E6", "\u2EDA":"\u9875", "\u2EDB":"\u98CE", "\u2EDC":"\u98DE", "\u2EDD":"\u98DF",
  "\u2EE2":"\u9A6C", "\u2EE3":"\u9AA8", "\u2EE4":"\u9B3C", "\u2EE5":"\u9C7C", "\u2EE6":"\u9E1F",
  "\u2EE7":"\u5364", "\u2EE8":"\u9EA6", "\u2EE9":"\u9EC4", "\u2EEA":"\u9EFE", "\u2EEB":"\u6589",
  "\u2EEC":"\u9F50", "\u2EED":"\u6B6F", "\u2EEE":"\u9F7F", "\u2EEF":"\u7ADC", "\u2EF0":"\u9F99",
  "\u2EF1":"\u9F9C", "\u2EF2":"\u4E80", "\u2EF3":"\u9F9F"
};
function plain(c) { return RADICAL[c] || c.normalize("NFKC"); }

// Approximate printed width of a string (1 = an average Latin letter).
function width(s) {
  var w = 0;
  for (var c of s) {
    if (/[\p{Script=Han}\u3000-\u303F\uFF00-\uFF60]/u.test(c)) w += 2;
    else if (/[ ijl.,;:'|!()\[\]ftrI]/.test(c)) w += 0.6;
    else if (/[mwMW]/.test(c)) w += 1.55;
    else if (/[A-Z]/.test(c)) w += 1.3;
    else w += 1;
  }
  return w;
}

function firstWord(s) {
  s = s.trim();
  return /^\p{Script=Han}/u.test(s) ? s[0] : s.split(/\s|(?=\p{Script=Han})/u)[0];
}

function join(lines) {
  return lines.join("\n")
    // A web address split over two lines.
    .replace(/((?:https?:\/\/|www\.)\S*[\/.\-_?&=%]|\S@)\n(?=\S*[\/.\-_?&=%]\w|\d)/g, "$1")
    .replace(/(-(?:of|the|to|in|on|by|and|or|up|at|a|for)[-\u2010])\n(?=\p{L})/gu, "$1")
    .replace(/(\p{L})[-\u2010\u00AD][ \t]*\n[ \t]*(?=\p{Ll})/gu, "$1")
    .replace(/([\p{L}\p{N}][-\u2010\u2013\u2014])[ \t]*\n[ \t]*(?=[\p{L}\p{N}])/gu, "$1")
    .replace(/([\p{Script=Han}\u2019\u201D\u2014\u2026])[ \t]*\n[ \t]*(?=[\p{Script=Han}\u2018\u201C\u2014\u2026])/gu, "$1")
    .replace(/([\u3001-\u3011\uFF01-\uFF1F])[ \t]*\n[ \t]*|[ \t]*\n[ \t]*(?=[\u3001-\u3011\uFF01-\uFF1F])/g, "$1")
    .replace(/[ \t]*\n[ \t]*/g, " ")
    .trimEnd();
}

// Chinese has no capital letters to show that a selection began in mid-sentence. These signs do: a
// sentence that ends inside the first line, a first line that opens with punctuation, a next line
// that cannot open a paragraph, or a line break inside a word.
function continues(line, next) {
  if (/[\u3002\uFF1B\uFF01\uFF1F]|^[\uFF0C\u3001\uFF1A\u201D\uFF09\u300B]/.test(line)) return true;
  if (/^[\u7684\u4E86\u7740\u8FC7\u4EEC\u5417\u5462\u5427\u5730\u5F97\uFF0C\u3002\u3001\uFF1B\uFF1A\uFF01\uFF1F\u201D\uFF09\u300B]/.test(next)) return true;
  var a = line.slice(-8), at = a.length, b = a + next.slice(0, 8);
  if (typeof Intl === "undefined" || !Intl.Segmenter) return false;
  for (var s of new Intl.Segmenter("zh", { granularity: "word" }).segment(b)) if (s.index === at) return false;
  return true;
}

// Did the author end this line on purpose? A wrapped line is nearly full:
// the next word would not have fitted. If it would have, the break is real.
function deliberate(line, next, max, isFirst) {
  if (/[\p{L}\p{N}][-\u2010\u00AD\u2013\u2014]$/u.test(line) && /^[\p{L}\p{N}]/u.test(next)) return false;
  var ended = ends(line);
  // No printed line is this wide: the paragraph has been joined before.
  if (width(line) > 160) return true;
  if (ROW.test(line) && ROW.test(next)) return true;
  var lower = /^\p{Ll}/u.test(next);
  var fill = (width(line) + 0.6 + width(firstWord(next))) / max;
  if (isFirst && !ended) {
    // The selection may simply have started in the middle of a line.
    if (lower || /^\p{Ll}/u.test(line)) return false;
    // Otherwise it may be a heading. A comma makes that less likely, so ask for a shorter line then.
    if (/\p{Script=Han}/u.test(line)) return !continues(line, next) && fill < (/\uFF0C/.test(line) ? 0.5 : 0.85);
  }
  if (lower) return fill < 0.5;
  return fill < (ended ? 0.96 : 0.85);
}

// Markers of one list look alike: "(2)" and "(10)", "b." and "c.", "\u4E8C\u3001" and "\u4E09\u3001".
function kind(m) {
  return m.trim().replace(/\d+/g, "1").replace(/[a-z]+/, "a").replace(/[A-Z]/, "A")
    .replace(/[\u2460-\u2473]/, "\u2460").replace(/[\u4E00-\u9FA5]+/, "\u4E00");
}

function cleanBlock(block) {
  var raw = block.split("\n").map(function (l) { return l.trimEnd(); }).filter(Boolean);
  var lines = [];
  // A bullet or number alone on a line belongs to the text after it.
  for (var i = 0; i < raw.length; i++) {
    var b = raw[i].match(BULLET), alone = (b && !b[3]) ||
      /^\s*(?:[-*\u2013\u00B7]|\(?\d{1,2}[.)])$/.test(raw[i]);
    if (alone && i + 1 < raw.length && !BULLET.test(raw[i + 1])) {
      lines.push(raw[i] + " " + raw[i + 1].trim());
      i++;
    } else lines.push(raw[i]);
  }
  if (!lines.length) return "";
  var w = lines.map(function (l) { return width(l.trim()); });
  var max = w.reduce(function (a, b) { return Math.max(a, b); }, 0);
  // Footnotes in small type or a title across both columns are wider than the text.
  // Then the column is as wide as most of the lines that clearly run on.
  var full = w.filter(function (x, i) {
    return /^\s*\p{Ll}/u.test(lines[i + 1] || "") ||
      /[\u3002\uFF01\uFF1F\uFF1B]/.test(lines[i]) && /[\p{Script=Han}\uFF0C\u3001]$/u.test(lines[i]);
  }).sort(function (a, b) { return b - a; });
  var col = full.find(function (x, i) { return full[i + Math.floor(full.length * 0.4)] > 0.9 * x; }) || max;
  if (full.length < 5 || col < 28 || col > 0.9 * max) col = max;
  var hasBullet = lines.some(function (l) { return BULLET.test(l); });
  var count = {};
  lines.forEach(function (l) {
    var d = l.match(DASH);
    if (d) count[d[2]] = (count[d[2]] || 0) + 1;
  });
  // Lines that were never wrapped: very short ones (address, verse, menu: no column is this
  // narrow), four and more that neither go on in lower case nor end a sentence (table, form),
  // or lines that all end a sentence (text that is already clean).
  var rest = lines.slice(1), allShort = lines.length > 2 &&
    !rest.some(function (l) { return /^\s*\p{Ll}/u.test(l); }) &&
    (max < 28 || lines.every(ends) || lines.length > 3 && (/\p{Ll}/u.test(block) || !/\p{Lu}/u.test(block)) &&
      !rest.some(function (l) { return /^\s*\p{Script=Han}/u.test(l) || BULLET.test(l) || DASH.test(l) || NUMBER.test(l); }) &&
      !lines.slice(0, -1).some(function (l) { return /[.\u3002]$/.test(l); }));

  var out = [], cur = [], seen = {};
  lines.forEach(function (line, i) {
    var prev = i ? lines[i - 1].trim() : "";
    var t = line.trim();
    var brk = !i || allShort || deliberate(prev, t, Math.max(col, w[i - 2] || 0, w[i - 1], w[i]), i === 1);
    var evidence = brk || ends(prev);
    var b = line.match(BULLET), d = line.match(DASH), n = line.match(NUMBER), item = false;
    if (b) {
      item = true;
      line = b[1] + (/[\uF000-\uF0FF]/.test(b[2]) ? "\u2022" : b[2]) + " " + b[3];
    } else if (d) {
      item = d[2] === "o" ? hasBullet || count.o > 1 : evidence || seen.any && count[d[2]] > 1;
    } else if (n) {
      // "K. Tanaka", "2.9 points" or "[12]" can also start a wrapped line. Without evidence
      // the marker must look like the others in this list, or open a list inside it.
      item = evidence || seen[kind(n[0])] || seen.any && /^\W*[1ai\u4E00\u2460]\W*$/.test(n[0]);
      if (item) seen[kind(n[0])] = true;
    }
    if (item) seen.any = true;
    else if (brk) seen = {};
    if (item || brk) {
      if (cur.length) out.push(join(cur));
      cur = [item ? line : t];
    } else cur.push(t);
  });
  out.push(join(cur));
  return out.join("\n");
}

function clean(t) {
  return t
    .replace(/\r\n?|[\u2028\u2029]/g, "\n")
    .replace(/[\u2E80-\u2FD5\uFB00-\uFB06]/g, plain)
    .split(/\n[ \t]*\n\s*/)               // blank line = real paragraph break
    .map(cleanBlock)
    .filter(Boolean)
    .join("\n\n");
}
// Does this look like text with a line break at every printed line (copied from a PDF)?
// Load after rules.patched.js: it uses width() and ends() from there.
function looksWrapped(t) {
  t = t.replace(/\r\n?|[\u2028\u2029]/g, "\n").trim();
  // Apple's PDF reader never returns blank lines, tabs, indents, double or non-breaking spaces.
  if (/\n[ \t]*\n|\t|\u00A0|\n[ \u3000]| {2}/.test(t)) return false;
  var lines = t.split("\n").map(function (l) { return l.trim(); });
  if (lines.length < 2) return false;
  var w = lines.map(width), max = w.reduce(function (a, b) { return Math.max(a, b); }, 0);
  if (max > 160 || max < 20) return false;
  // One break must show that a sentence runs on over it.
  return lines.some(function (l, i) {
    var next = lines[i + 1];
    if (!next) return false;
    if (/\p{L}[-\u2010\u00AD]$/u.test(l) && /^\p{Ll}/u.test(next)) return true;
    if (ends(l) || i && w[i] < 0.7 * max) return false;
    return /\s/.test(l) && /^\p{Ll}/u.test(next) && !/[{}<>=\\]/.test(l + next) ||
      /\s(?:the|an?|of|in|on|at|to|for|and|or|by|with|from|that|as|is|are|was|were|be|has|have|not|their|its|which)$/.test(l) ||
      /[\p{Script=Han}\uFF0C\u3001]$/u.test(l) && /^[\p{Script=Han}\d\u201C\u300A]/u.test(next) && w[i] > 28;
  });
}
