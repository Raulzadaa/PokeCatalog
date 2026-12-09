const API = 'http://localhost:8000'; // um só lugar pra mudar
const PARAM = k => new URLSearchParams(location.search).get(k);

alert("app pronto")

const get = (o, p) => p.split('.').reduce((a, k) => a?.[k], o);
const slug = s => String(s).normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();

// formatadores reutilizáveis: data-fmt="num"
const fmt = {
  num: v => String(v).padStart(3, '0'),
  nivel: v => `Nível ${v}`,
};

async function pronto() {
  const st = () => fetch('/status').then(r => r.json());
  if ((await st()).pronto) return;                      // já aquecido: nem mostra a tela

  const o = document.createElement('div');
  o.style.cssText = 'position:fixed;inset:0;z-index:9999;background:#0d1526;color:#fff;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:14px;font-family:sans-serif';
  o.innerHTML = '<h2>Poke<span style="color:#e11d48">Catalog</span></h2><p id="etapa"></p><progress id="prog" style="width:240px"></progress>';
  document.body.appendChild(o);

  for (;;) {
    const s = await st();
    o.querySelector('#etapa').textContent = s.etapa;
    if (s.total) { const p = o.querySelector('#prog'); p.max = s.total; p.value = s.feito; }
    if (s.erro) throw new Error(s.etapa);               // mantém a tela com a mensagem de erro
    if (s.pronto) break;
    await new Promise(r => setTimeout(r, 1000));
  }
  o.remove();
}

async function load(path, root = document.body) {
  try {
    await pronto();                                     // novo
    const d = await api(path);
    render(root, Array.isArray(d) ? { itens: d } : d);
  } catch (e) { console.error(e); /* mensagem de erro como antes */ }
}

async function api(path, opts = {}) {
  const r = await fetch(API + path, {
    headers: { 'Content-Type': 'application/json' }, // + Authorization se precisar
    ...opts,
    body: opts.body && JSON.stringify(opts.body),
  });
  if (!r.ok) throw new Error(`${r.status} ${path}`);
  return r.json();
}

function render(root, data) {
  // texto: data-bind="campo.aninhado" (use "_" para item primitivo de lista)
  root.querySelectorAll('[data-bind]').forEach(el => {
    let v = get(data, el.dataset.bind);
    if (el.dataset.fmt) v = fmt[el.dataset.fmt](v, data);
    el.textContent = v ?? '';
    // cor do tipo: data-slug-class="t-" → adiciona t-grama
    if (el.dataset.slugClass && v) el.classList.add(el.dataset.slugClass + slug(v));
  });

  // atributos: data-attr="src:imagem;alt:nome;href:link"
  root.querySelectorAll('[data-attr]').forEach(el =>
    el.dataset.attr.split(';').forEach(par => {
      const [attr, path] = par.split(':');
      el.setAttribute(attr, get(data, path) ?? '');
    }));

  // listas: data-list="campo" + <template> com o modelo do item
  root.querySelectorAll('[data-list]').forEach(el => {
    const tpl = el.querySelector(':scope > template');
    el.querySelectorAll(':scope > :not(template)').forEach(n => n.remove());
    (get(data, el.dataset.list) || []).forEach(item => {
      const frag = tpl.content.cloneNode(true);
      render(frag, typeof item === 'object' ? { ...data, ...item } : { ...data, _: item });
      el.appendChild(frag);
    });
  });

  root.querySelectorAll('[data-href]').forEach(el =>
    el.href = el.dataset.href.replace(/\{([\w.]+)\}/g, (_, p) => get(data, p) ?? ''));


}

async function load(path, root = document.body) {
  try {
    const d = await api(path);
    render(root, Array.isArray(d) ? { itens: d } : d);
  } catch (e) {
    console.error(e);
    root.insertAdjacentHTML('afterbegin', '<p style="color:#e11d48">Erro ao carregar dados.</p>');
  }
}