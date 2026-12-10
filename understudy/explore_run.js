// Build-time half of `::: explore`: read [{text}] on stdin, answer [{spec, env, errors, svg, caption}] using the
// reader's own explore.js, so the printed chart and the page's live chart come from the same code.
const path = require('path'), src = path.join(__dirname, '..', 'runtime');
global.UXL = require(path.join(src, 'uxl.js')); global.PLOT = require(path.join(src, 'plot.js'));
const E = require(path.join(src, 'explore.js'));
let input = ''; process.stdin.on('data', d => { input += d; });
process.stdin.on('end', () => {
  const out = JSON.parse(input).map(({ text }) => {
    try {
      const spec = E.parse(text), { env, errors } = E.compute(spec);
      return { spec, env, errors, svg: E.svgFor(spec, env), caption: E.caption(spec, env) };
    } catch (e) { return { fatal: e.message }; }
  });
  process.stdout.write(JSON.stringify(out));
});
