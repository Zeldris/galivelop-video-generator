// Lo que comparten el vídeo (montaje.js) y la miniatura (miniatura.html) sobre las dos grabaciones.
const PPS = 560; // px por segundo de grabación en el vídeo
// El segundo de cada palabra, leído en el espectrograma (unos ±0,1 s). La última es la que enseña la miniatura.
const DICE = {
  antes: [['Funciona', .12], ['en', .66], ['Linux', .76], ['y', 1.14], ['no', 1.28], ['necesita', 1.45], ['conexió—', 1.90]],
  ahora: [['Funciona', .13], ['en', .62], ['Linux', .72], ['y', 1.07], ['no', 1.20], ['necesita', 1.36], ['conexión.', 1.82]],
};
