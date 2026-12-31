// Aplica as preferências antes da primeira pintura, inclusive em páginas restauradas.
(() => {
  const themeKey = 'jcem-marcas-tema';
  const checkerKey = 'jcem-marcas-quadriculado';
  const root = document.documentElement;
  const system = matchMedia('(prefers-color-scheme: light)');
  const reduce = matchMedia('(prefers-reduced-motion: reduce)');
  let theme = 'auto';
  let checked = false;
  let themeButton, checker, background;

  function apply() {
    const dark = theme === 'auto' ? !system.matches : theme === 'dark';
    root.dataset.theme = dark ? 'dark' : 'light';
    root.toggleAttribute('data-checker', checked);
    if (themeButton) {
      themeButton.setAttribute('aria-checked', String(dark));
      themeButton.title = dark ? 'Usar tema claro' : 'Usar tema escuro';
    }
    if (checker) checker.setAttribute('aria-checked', String(checked));
    if (background) background.disabled = checked;
  }
  function restore() {
    try {
      const saved = localStorage.getItem(themeKey);
      theme = ['light','dark'].includes(saved) ? saved : 'auto';
      checked = localStorage.getItem(checkerKey) === 'true';
    } catch { /* Sem acesso ao armazenamento, mantém as opções da página. */ }
    apply();
  }
  function save(key, value) {
    apply();
    try { localStorage.setItem(key, value); } catch { /* Uso local nesta página. */ }
  }
  restore();
  system.addEventListener('change', apply);
  window.addEventListener('storage', event => {
    if ([themeKey, checkerKey, null].includes(event.key)) restore();
  });
  window.addEventListener('pageshow', event => {
    if (event.persisted) restore();
  });
  document.addEventListener('DOMContentLoaded', () => {
    background = document.querySelector('#fundo');
    checker = document.querySelector('#quadriculado');
    themeButton = document.querySelector('#tema');
    apply();
    checker.hidden = themeButton.hidden = false;
    checker.addEventListener('click', () => {
      checked = !checked;
      save(checkerKey, String(checked));
    });
    themeButton.addEventListener('click', () => {
      theme = root.dataset.theme === 'dark' ? 'light' : 'dark';
      save(themeKey, theme);
    });
    if (background) {
      background.parentElement.hidden = false;
      background.addEventListener('change', () => {
        document.documentElement.dataset.preview = background.value;
      });
    }
    const status = document.querySelector('#copy-status');
    if (status) {
      // A página em latest usa o canonical da edição resolvida no build.
      const fixed = new URL(document.querySelector('link[rel=canonical]').href);
      const version = fixed.pathname.split('/').slice(-2)[0];
      const latest = new URL('../latest/', fixed);
      let hide;
      for (const row of document.querySelectorAll('.file')) {
        const file = row.querySelector('a').getAttribute('href');
        for (const [label, base] of [[version, fixed], ['latest', latest]]) {
          const button = document.createElement('button');
          const url = new URL(file, base).href;
          button.type = 'button';
          button.className = 'copy';
          button.textContent = label;
          button.title = 'Copiar ' + url;
          button.setAttribute('aria-label', 'Copiar URL ' + label + ' de ' + file);
          button.addEventListener('click', async () => {
            clearTimeout(hide);
            try {
              await navigator.clipboard.writeText(url);
              status.textContent = 'URL copiada · ' + label;
              hide = setTimeout(() => { status.textContent = ''; }, 2500);
            } catch {
              // Permite a seleção manual em navegadores sem a API ou sem permissão.
              window.prompt('Copie a URL ' + label, url);
            }
          });
          row.append(button);
        }
      }
    }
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
