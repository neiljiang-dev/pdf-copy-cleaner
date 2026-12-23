// Run from the project folder:  osascript -l JavaScript test/check.js
ObjC.import('Foundation');
function run() {
  var s = $.NSString.stringWithContentsOfFileEncodingError('ios/src/rules.js', 4, null);
  (0, eval)(ObjC.unwrap(s));
  var cases = [
    ['Our town library opens at nine every Saturday. You\ncan borrow up to six books, read the morning\npapers by the window, or ask our staff for infor-\nmation about evening classes.',
     'Our town library opens at nine every Saturday. You can borrow up to six books, read the morning papers by the window, or ask our staff for information about evening classes.'],
    ['• Bring a light jacket, because the hall stays cool\neven in the middle of July.\n• Phones may stay on, but please switch them to\nsilent before the talk begins.',
     '• Bring a light jacket, because the hall stays cool even in the middle of July.\n• Phones may stay on, but please switch them to silent before the talk begins.'],
    ['1. 先把米淘洗两遍，加水没过米一个指节，再静静\n泡上二十分钟。\n2. 开中火煮到冒泡，然后转成小火慢慢焖，中间不\n要掀开锅盖。',
     '1. 先把米淘洗两遍，加水没过米一个指节，再静静泡上二十分钟。\n2. 开中火煮到冒泡，然后转成小火慢慢焖，中间不要掀开锅盖。']
  ];
  var bad = cases.filter(function (c) { return clean(c[0]) !== c[1]; });
  // Automatic runs first ask looksWrapped(): PDF text yes, a shopping list no.
  cases.forEach(function (c) { if (!looksWrapped(c[0])) bad.push(['not recognised as PDF text', c[0]]); });
  if (looksWrapped('milk\neggs\nbread')) bad.push(['a list was taken for PDF text']);
  return bad.length ? 'FAILED: ' + JSON.stringify(bad) : 'All ' + (2 * cases.length + 1) + ' checks passed';
}
