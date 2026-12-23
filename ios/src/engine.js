// Runs inside the blank page that the shortcut opens. The rules above come unchanged from the Mac script.
// MODE: auto = started by leaving a PDF app, tap = started by hand, share = text sent from the share sheet,
//       test = built-in self test.
// Result shown on the page:  <text, percent-encoded>%END  = new text,   %SAME = nothing to do.
(function (mode, b64) {
  var bytes = Uint8Array.from(atob(b64), function (c) { return c.charCodeAt(0); });
  var raw = new TextDecoder().decode(bytes);
  function flat(t) {            // the text without spacing differences
    return t.split(/\r\n?|[\n\u2028\u2029]/).map(function (l) { return l.trim().replace(/[ \t]+/g, " "); })
      .filter(Boolean).join("\n");
  }
  var out = clean(raw), same = !out || out === raw;
  // Started automatically, the clipboard may hold something that never came from a PDF.
  // Leave it exactly as it is if only spaces would change, or if it does not look like PDF lines.
  if (mode === "auto" && !same) same = flat(out) === flat(raw) || !looksWrapped(raw);
  // A Mac has its own cleaner, so an automatic run on a Mac leaves the clipboard alone.
  if (mode === "auto" && /*MAC*/ /Mac/.test(navigator.platform) && !navigator.maxTouchPoints) same = true;
  document.body.textContent = same ? "%SAME" : encodeURIComponent(out) + "%END";
})("@@MODE@@", "@@TEXT@@");
