#!/bin/bash
# Preview copy cleaner v2: joins wrapped lines in text copied from Preview,
# but keeps bullets, numbered lists and deliberate line breaks.
#   Install / update:   bash install_preview_unwrap.sh
#   Remove / turn off:  bash install_preview_unwrap.sh off
set -e
LABEL="local.preview-unwrap"
DIR="$HOME/Library/Application Support/PreviewUnwrap"
PLIST="$HOME/Library/LaunchAgents/$LABEL.plist"
DOMAIN="gui/$(id -u)"

launchctl bootout "$DOMAIN/$LABEL" 2>/dev/null || true
if [ "$1" = "off" ]; then
  rm -f "$PLIST" "$DIR/unwrap.js"
  rmdir "$DIR" 2>/dev/null || true
  echo "Removed."
  exit 0
fi

mkdir -p "$DIR" "$HOME/Library/LaunchAgents"
cat > "$DIR/unwrap.js" <<'JS'
// ---- Text rules -------------------------------------------------------
// Bullets that are never ordinary prose (includes Word/Symbol-font glyphs).
var BULLET = /^([ \t]*)([\u2022\u2023\u2043\u2219\u25A0\u25A1\u25AA\u25AB\u25B6\u25B8\u25BA\u25C6\u25C7\u25CB\u25CF\u25E6\u2713\u2714\u27A2\u27A4\uF000-\uF0FF])[ \t]*(.*)$/u;
// Markers that could also just be a wrapped line starting with a dash.
var DASH = /^([ \t]*)([-*\u00B7\u2013\u2014]|o)(?:[ \t]+(.*))?$/u;
// 1.  1)  (1)  [1]  1.2  a)  (a)  iv.  and Chinese numbering.
var NUMBER = /^[ \t]*(?:\d{1,3}[.)](?=\s|$|\p{Script=Han})|\d{1,3}[\u3001\uFF0E\uFF09]|[(\uFF08\[](?:\d{1,3}|[a-z]|[ivx]{1,5}|[\u4E00\u4E8C\u4E09\u56DB\u4E94\u516D\u4E03\u516B\u4E5D\u5341]{1,3})[)\uFF09\]]|\d{1,2}(?:\.\d{1,2})+\.?(?=\s)|(?:[A-Za-z]|[ivx]{1,5})[.)](?=\s|$)|[\u4E00\u4E8C\u4E09\u56DB\u4E94\u516D\u4E03\u516B\u4E5D\u5341]{1,3}\u3001|\u7B2C[\u4E00\u4E8C\u4E09\u56DB\u4E94\u516D\u4E03\u516B\u4E5D\u5341\d]{1,3}[\u7AE0\u8282\u6761]|[\u2460-\u2473])/u;
var ENDS = /[.!?:;\u2026\u3002\uFF01\uFF1F\uFF1A\uFF1B]["'\u2019\u201D)\]\uFF09\u300D\u300B]*$/u;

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
  return /^\p{Script=Han}/u.test(s) ? s[0] : s.split(/\s/)[0];
}

function join(lines) {
  return lines.join("\n")
    .replace(/(\p{L})-[ \t]*\n[ \t]*(?=\p{Ll})/gu, "$1")
    .replace(/([\p{L}\p{N}])-[ \t]*\n[ \t]*(?=[\p{L}\p{N}])/gu, "$1-")
    .replace(/([\p{Script=Han}\u3001\u3002\u300B\u300D\u2019\u201D\uFF01\uFF09\uFF0C\uFF1A\uFF1B\uFF1F])[ \t]*\n[ \t]*(?=[\p{Script=Han}\u2018\u201C\u300A\u300C\uFF08])/gu, "$1")
    .replace(/[ \t]*\n[ \t]*/g, " ")
    .trimEnd();
}

// Did the author end this line on purpose? A wrapped line is nearly full:
// the next word would not have fitted. If it would have, the break is real.
function deliberate(line, next, max, isFirst) {
  if (/[\p{L}\p{N}]-$/u.test(line) && /^[\p{L}\p{N}]/u.test(next)) return false;
  var ends = ENDS.test(line);
  var lower = /^\p{Ll}/u.test(next);
  var fill = (width(line) + 0.6 + width(firstWord(next))) / max;
  if (isFirst && !ends) {
    // The selection may simply have started in the middle of a line.
    if (lower || /^\p{Ll}/u.test(line)) return false;
    if (/^\p{Script=Han}/u.test(line)) return fill < 0.5;
  }
  if (lower) return fill < 0.5;
  return fill < (ends ? 0.96 : 0.85);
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
  var max = Math.max.apply(null, lines.map(function (l) { return width(l.trim()); }));
  var hasBullet = lines.some(function (l) { return BULLET.test(l); });
  var count = {};
  lines.forEach(function (l) {
    var d = l.match(DASH);
    if (d) count[d[2]] = (count[d[2]] || 0) + 1;
  });
  // Several very short lines (address, verse, menu): no column is this narrow.
  var allShort = lines.length > 2 && max < 28 &&
    !lines.slice(1).some(function (l) { return /^\s*\p{Ll}/u.test(l); });

  var out = [], cur = [], inNumbers = false;
  lines.forEach(function (line, i) {
    var prev = i ? lines[i - 1].trim() : "";
    var t = line.trim();
    var brk = !i || allShort || deliberate(prev, t, max, i === 1);
    var evidence = brk || ENDS.test(prev);
    var b = line.match(BULLET), d = line.match(DASH), item = false;
    if (b) {
      item = true;
      line = b[1] + (/[\uF000-\uF0FF]/.test(b[2]) ? "\u2022" : b[2]) + " " + b[3];
    } else if (d) {
      item = d[2] === "o" ? hasBullet || count.o > 1 : evidence || count[d[2]] > 1;
    } else if (NUMBER.test(line)) {
      item = evidence || inNumbers;
      if (item) inNumbers = true;
    }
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
    .split(/\n[ \t]*\n\s*/)               // blank line = real paragraph break
    .map(cleanBlock)
    .filter(Boolean)
    .join("\n\n");
}
// -----------------------------------------------------------------------

function run() {
  ObjC.import("AppKit");
  var pb = $.NSPasteboard.generalPasteboard;
  var type = "public.utf8-plain-text";
  var last = Number(pb.changeCount);
  while (true) {
    $.NSRunLoop.currentRunLoop.runUntilDate($.NSDate.dateWithTimeIntervalSinceNow(0.2));
    try {
      var now = Number(pb.changeCount);
      if (now === last) continue;
      last = now;
      // Clipboard contents are only read when Preview is the front app.
      var app = $.NSWorkspace.sharedWorkspace.frontmostApplication;
      if (ObjC.unwrap(app.bundleIdentifier) !== "com.apple.Preview") continue;
      var text = ObjC.unwrap(pb.stringForType(type));
      if (typeof text !== "string" || !/[\r\n\u2028\u2029]/.test(text)) continue;
      var out = clean(text);
      if (!out || out === text) continue;
      pb.clearContents;
      pb.setStringForType($(out), type);
      last = Number(pb.changeCount);
    } catch (e) {}
  }
}
JS

cat > "$PLIST" <<XML
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key><string>$LABEL</string>
  <key>ProgramArguments</key>
  <array>
    <string>/usr/bin/osascript</string>
    <string>-l</string>
    <string>JavaScript</string>
    <string>$DIR/unwrap.js</string>
  </array>
  <key>RunAtLoad</key><true/>
  <key>KeepAlive</key><true/>
</dict>
</plist>
XML

sleep 1
launchctl bootstrap "$DOMAIN" "$PLIST"
echo "Installed. Copy from Preview as usual."
