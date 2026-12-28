// PNG a 336 px (tamaño de móvil) y a tamaño completo de cada miniatura.
const { chromium } = require(require.resolve('playwright', { paths: [process.env.GW_PLAYWRIGHT_DIR || process.cwd() + '/../galivelop'] }));
(async () => {
  const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
  const small = await b.newPage({ viewport: { width: 336, height: 189 } });
  for (const k of 'abc') {
    await p.goto(`file://${__dirname}/${k}.html`);
    const png = await p.screenshot({ path: `${__dirname}/${k}.png` });
    await small.setContent(`<body style="margin:0"><img width="336" src="data:image/png;base64,${png.toString('base64')}">`);
    await small.screenshot({ path: `${process.argv[2]}/${k}1.png` });
  }
  await b.close();
})();
