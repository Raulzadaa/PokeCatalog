const API = '';   // mesma origem do FastAPI
const PARAM = k => new URLSearchParams(location.search).get(k);
const get  = (o, p) => p.split('.').reduce((a, k) => a?.[k], o);
const slug = s => String(s).normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();

const fmt = {
  num:     v => String(v).padStart(3, '0'),
  nivel:   v => `Nível ${v}`,
  nvcurto: v => `Nv. ${v}`,
};

async function api(path, opts = {}) {
  const r = await fetch(API + path, {
    headers: { 'Content-Type': 'application/json' }, ...opts,
    body: opts.body && JSON.stringify(opts.body),
  });
  if (!r.ok) throw new Error(`${r.status} ${path}`);
  return r.json();
}

// só os elementos do próprio nível (ignora os que já estão dentro de listas renderizadas)
const own = (root, sel) => [...root.querySelectorAll(sel)].filter(el => {
  const l = el.parentElement?.closest('[data-list]');
  return !l || !root.contains(l);
});

function render(root, data) {
  own(root, '[data-bind]').forEach(el => {
    let v = get(data, el.dataset.bind);
    const f = fmt[el.dataset.fmt];
    if (f && v != null) v = f(v, data);
    el.textContent = v ?? '';
    if (el.dataset.slugClass && v) el.classList.add(el.dataset.slugClass + slug(v));
  });

  own(root, '[data-attr]').forEach(el =>
    el.dataset.attr.split(';').forEach(par => {
      const [attr, path] = par.split(':');
      el.setAttribute(attr, get(data, path) ?? '');
    }));

  own(root, '[data-href]').forEach(el =>
    el.href = el.dataset.href.replace(/\{([\w.]+)\}/g, (_, p) => get(data, p) ?? ''));

  own(root, '[data-list]').forEach(el => {
    const tpl = el.querySelector(':scope > template');
    [...el.children].forEach(n => n !== tpl && n.remove());
    (get(data, el.dataset.list) || []).forEach(item => {
      const frag = tpl.content.cloneNode(true);
      render(frag, typeof item === 'object' ? { ...data, ...item } : { ...data, _: item });
      el.appendChild(frag);
    });
  });
}

async function pronto() {
  const st = () => fetch('/status').then(r => r.json());
  if ((await st()).pronto) return;
  const o = document.createElement('div');
  o.style.cssText = 'position:fixed;inset:0;z-index:9999;background:#0d1526;color:#fff;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:14px;font-family:sans-serif';
  o.innerHTML = '<h2>Poke<span style="color:#e11d48">Catalog</span></h2><p id="etapa"></p><progress id="prog" style="width:240px"></progress>';
  document.body.appendChild(o);
  for (;;) {
    const s = await st();
    o.querySelector('#etapa').textContent = s.etapa;
    if (s.total) { const p = o.querySelector('#prog'); p.max = s.total; p.value = s.feito; }
    if (s.erro) throw new Error(s.etapa);
    if (s.pronto) break;
    await new Promise(r => setTimeout(r, 1000));
  }
  o.remove();
}

async function load(path, root = document.body) {
  document.getElementById('erro')?.remove();
  try {
    await pronto();
    const d = await api(path);
    render(root, Array.isArray(d) ? { itens: d } : d);
  } catch (e) {
    console.error(e);
    document.body.insertAdjacentHTML('afterbegin',
      `<p id="erro" style="color:#e11d48;padding:12px">Erro: ${e.message}</p>`);
  }
}