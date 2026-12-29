// Lo común a los fotogramas y a la miniatura: el taller, las figuras y sus poses.
// Las caídas son bocetos: el dibujo de cada artesano partido en trozos que giran. Al llegar P-gzxdvm se cambian por el suyo.
const EL = (padre, tag, clase = '', estilo = {}, props = {}) => { const e = document.createElement(tag); e.className = clase; Object.assign(e.style, estilo); Object.assign(e, props); padre.append(e); return e; };

// Medidas sobre el dibujo a 760 de alto. Cada trozo: de quién cuelga, eje de giro y contorno; en el orden en que se pintan.
const FIGURAS = {
  voz: { ancho: 239, partes: {
    piernaI: [null, [70, 560], '10px 540px,110px 540px,96px 640px,96px 716px,150px 730px,150px 760px,30px 760px'],
    piernaD: [null, [140, 560], '92px 540px,190px 540px,180px 640px,205px 726px,150px 728px,98px 712px,92px 640px'],
    cuerpo: [null, [110, 560], '0 0,239px 0,239px 326px,176px 326px,176px 480px,190px 594px,120px 594px,20px 570px,0 540px'],
    farol: ['cuerpo', [212, 326], '176px 322px,239px 322px,239px 495px,176px 495px'] } },
  pintura: { ancho: 305, partes: {
    piernaI: [null, [140, 430], '80px 400px,182px 400px,172px 560px,170px 632px,90px 632px'],
    botaI: ['piernaI', [130, 615], '88px 606px,172px 606px,180px 760px,88px 760px'],
    piernaD: [null, [205, 430], '160px 400px,247px 400px,247px 560px,240px 632px,168px 632px'],
    botaD: ['piernaD', [205, 615], '172px 606px,250px 606px,284px 760px,172px 760px'],
    cuerpo: [null, [170, 430], '0 0,305px 0,305px 385px,250px 392px,240px 450px,180px 447px,0 424px'],
    farol: ['cuerpo', [285, 385], '236px 384px,305px 384px,305px 545px,236px 545px'] } },
  musica: { ancho: 335, partes: {
    piernaI: [null, [125, 540], '80px 520px,182px 520px,178px 700px,214px 735px,214px 760px,100px 760px,92px 620px'],
    piernaD: [null, [215, 540], '176px 520px,270px 520px,250px 640px,292px 735px,184px 735px,180px 640px'],
    cuerpo: [null, [170, 540], '0 0,335px 0,335px 346px,262px 356px,272px 572px,80px 572px,0 440px'],
    farol: ['cuerpo', [307, 348], '263px 344px,335px 344px,335px 508px,263px 508px'] } },
  imagen: { ancho: 430 },
  gvrun: { ancho: 405, boceto: true },
  fragua: { ancho: 321, boceto: true },
};

// x, y: el centro de los pies en el cuadro. giro: el de toda la figura. pose: grados de cada trozo.
function figura(padre, quien, { x, y, alto = 640, giro = 0, pose, espejo = false, sombra = 1, chapa }) {
  const f = FIGURAS[quien], k = alto / 760, src = f.boceto ? `img/${quien}.svg` : `img/artesano-${quien}.webp`;
  if (sombra) EL(padre, 'div', 'sombra', { left: `${x - f.ancho * k * .6 * sombra}px`, top: `${y - 20}px`, width: `${f.ancho * k * 1.2 * sombra}px` });
  const e = EL(padre, 'div', 'figura', { width: `${f.ancho}px`, left: `${x - f.ancho / 2}px`, top: `${y - 760}px`, transform: `rotate(${giro}deg) scale(${espejo ? -k : k},${k})` });
  if (!pose) EL(e, 'img', '', {}, { src, alt: '' });
  else {
    const hechas = {};
    for (const [n, [cuelga, [ex, ey], contorno]] of Object.entries(f.partes)) {
      hechas[n] = EL(cuelga ? hechas[cuelga] : e, 'div', 'parte', { transformOrigin: `${ex}px ${ey}px`, transform: `rotate(${pose[n] ?? 0}deg)` });
      EL(hechas[n], 'img', '', { clipPath: `polygon(${contorno})` }, { src, alt: '' });
    }
  }
  // El monograma real de gvrun, en el pecho; si la figura va en espejo, él no.
  if (quien === 'gvrun') EL(e, 'img', '', { left: '158px', top: '213px', width: '122px', height: '122px', outline: '7px solid #0a141b', transform: espejo ? 'scaleX(-1)' : '' }, { src: 'img/monograma-gvrun.svg', alt: '' });
  if (chapa) EL(padre, 'p', 'chapa', { left: `${chapa[0]}px`, top: `${chapa[1]}px` }, { textContent: 'boceto' });
}
const taller = padre => EL(padre, 'img', 'lleno', {}, { src: 'img/taller.webp', alt: '' });
// Qué es la fragua: el cartel cuelga de la campana y señala el fuego.
const cartel = padre => { EL(padre, 'div', '', { left: '1530px', top: '300px', width: '60px', height: '44px', background: '#ffc65c', clipPath: 'polygon(0 0,100% 0,50% 100%)' }); EL(padre, 'p', 'cartel', { right: '30px', top: '196px' }, { textContent: 'la tarjeta gráfica' }); };
const ficha = (padre, n, x, y) => EL(padre, 'p', 'ficha', { left: `${x - 46}px`, top: `${y}px` }, { textContent: n });
// La marca de que ya ha pasado por la fragua.
const hecho = (padre, x, y) => EL(padre, 'div', '', { left: `${x - 30}px`, top: `${y - 30}px` }, { innerHTML: '<svg width="60" height="60" viewBox="0 0 60 60"><circle cx="30" cy="30" r="27" fill="#1aa6df" stroke="#0d171e" stroke-width="5"/><path d="M17 31L27 41 44 20" fill="none" stroke="#fbfcfd" stroke-width="8"/></svg>' });
// Rayas de golpe alrededor de un punto.
function golpe(padre, x, y, r = 60) {
  const rayas = [-150, -115, -80, -45, -10].map(a => { const c = Math.cos(a * Math.PI / 180), s = Math.sin(a * Math.PI / 180); return `M${x + c * r} ${y + s * r}L${x + c * r * 1.8} ${y + s * r * 1.8}`; }).join('');
  EL(padre, 'div', 'lleno', {}, { innerHTML: `<svg class="lleno" viewBox="0 0 1920 1080"><path d="${rayas}" fill="none" stroke="#ffc65c" stroke-width="12"/></svg>` });
}
