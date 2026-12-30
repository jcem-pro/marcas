// Aplica a preferência antes da primeira pintura. O modo automático acompanha o sistema.
(() => {
  const key = 'jcem-marcas-tema';
  const system = matchMedia('(prefers-color-scheme: light)');
  const reduce = matchMedia('(prefers-reduced-motion: reduce)');
  let theme = 'auto';
  try {
    const saved = localStorage.getItem(key);
    if (['light', 'dark'].includes(saved)) theme = saved;
  } catch { /* A navegação privada pode impedir a persistência. */ }
  function apply() {
    document.documentElement.dataset.theme = theme === 'auto' ? (system.matches ? 'light' : 'dark') : theme;
  }
  apply();
  system.addEventListener('change', apply);
  document.addEventListener('DOMContentLoaded', () => {
    const menu = document.querySelector('#tema');
    menu.value = theme;
    menu.addEventListener('change', () => {
      theme = menu.value;
      apply();
      try { localStorage.setItem(key, theme); } catch { /* Preferência somente nesta página. */ }
    });
    for (const player of document.querySelectorAll('.player')) {
      const button = player.querySelector('button');
      const image = player.querySelector('img');
      const source = player.querySelector('source');
      const poster = [source.srcset, image.getAttribute('src')];
      function play(on) {
        source.srcset = on ? source.dataset.play : poster[0];
        image.src = on ? image.dataset.play : poster[1];
        button.setAttribute('aria-pressed', String(on));
        button.textContent = on ? 'Pausar animação' : 'Reproduzir animação';
      }
      button.hidden = false;
      play(!reduce.matches);
      button.addEventListener('click', () => play(button.getAttribute('aria-pressed') !== 'true'));
      reduce.addEventListener('change', () => play(!reduce.matches));
    }
  });
})();
