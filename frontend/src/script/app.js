const API = '';
const PARAM = k => new URLSearchParams(location.search).get(k);
const get = (obj, path) => path.split('.').reduce((value, key) => value?.[key], obj);

const slug = value => String(value)
  .normalize('NFD')
  .replace(/[\u0300-\u036f]/g, '')
  .toLowerCase()
  .replace(/[^a-z0-9]+/g, '-');

const fmt = {
  num: value => String(value).padStart(3, '0'),
  nivel: value => `Nível ${value}`,
  nvcurto: value => `Nv. ${value}`,
};

async function api(path, options = {}) {
  const response = await fetch(API + path, {
    method: options.method || 'GET',
    headers: { 'Content-Type': 'application/json', ...(options.headers || {}) },
    body: options.body != null ? JSON.stringify(options.body) : undefined,
  });
  const data = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(data.detail || data.error || `${response.status} ${path}`);
  return data;
}

const SESSION_KEY = 'pokecatalog.session';
const TEAM_KEY = 'pokecatalog.team';

function isLoggedIn() {
  return sessionStorage.getItem(SESSION_KEY) === 'active';
}

function login(username, password) {
  sessionStorage.setItem(SESSION_KEY, 'active');
  sessionStorage.setItem('pokecatalog.username', username);
  return true;
}

async function logout() {
  await api('/auth/logout', { method: 'POST' }).catch(() => {});
  sessionStorage.removeItem(SESSION_KEY);
  sessionStorage.removeItem('pokecatalog.username');
  localStorage.removeItem('pokecatalog.team');
}

function currentTeam() {
  try {
    return JSON.parse(localStorage.getItem(TEAM_KEY)) || { name: 'Meu Time', game: localStorage.jogo || 'firered', pokemon: [] };
  } catch (_) {
    return { name: 'Meu Time', game: localStorage.jogo || 'firered', pokemon: [] };
  }
}

async function saveTeam(team) {
  localStorage.setItem(TEAM_KEY, JSON.stringify(team));
  const path = team.id ? `/teams/${team.id}` : '/teams';
  const saved = await api(path, { method: team.id ? 'PUT' : 'POST', body: team });
  localStorage.setItem(TEAM_KEY, JSON.stringify(saved));
  return saved;
}

async function loadTeams() {
  try {
    return await api('/teams');
  } catch (_) {
    return [];
  }
}

async function addPokemonToTeam(pokemon) {
  const team = currentTeam();
  if (team.pokemon.length >= 6) return false;
  if (team.pokemon.some(item => item.id === pokemon.id)) return false;
  team.pokemon.push(pokemon);
  await saveTeam(team);
  return true;
}

async function removePokemonFromTeam(id) {
  const team = currentTeam();
  team.pokemon = team.pokemon.filter(item => item.id !== Number(id));
  await saveTeam(team);
}

function protegerPagina() {
  const arquivo = location.pathname.split('/').pop();
  if (['01-entrar.html', '02-criar-conta.html'].includes(arquivo)) return;
  fetch('/auth/me')
    .then(response => {
      if (!response.ok) location.replace('/01-entrar.html');
    })
    .catch(() => location.replace('/01-entrar.html'));
}

// só os elementos do próprio nível (ignora os que já estão dentro de listas renderizadas)
const own = (root, selector) => [...root.querySelectorAll(selector)].filter(element => {
  const list = element.parentElement?.closest('[data-list]');
  return !list || !root.contains(list);
});

function render(root, data) {
  own(root, '[data-bind]').forEach(element => {
    let value = get(data, element.dataset.bind);
    const formatter = fmt[element.dataset.fmt];
    if (formatter && value != null) value = formatter(value, data);
    element.textContent = value ?? '';
    if (element.dataset.slugClass && value) element.classList.add(element.dataset.slugClass + slug(value));
  });

  own(root, '[data-attr]').forEach(element => {
    element.dataset.attr.split(';').forEach(part => {
      const [attribute, path] = part.split(':');
      element.setAttribute(attribute, get(data, path) ?? '');
    });
  });

  own(root, '[data-href]').forEach(element => {
    element.href = element.dataset.href.replace(/\{([\w.]+)\}/g, (_, path) => get(data, path) ?? '');
  });

  own(root, '[data-list]').forEach(element => {
    const template = element.querySelector(':scope > template');
    if (!template) return;
    [...element.children].forEach(child => child !== template && child.remove());
    (get(data, element.dataset.list) || []).forEach(item => {
      const fragment = template.content.cloneNode(true);
      render(fragment, typeof item === 'object' ? { ...data, ...item } : { ...data, _: item });
      element.appendChild(fragment);
    });
  });
}

async function pronto() {
  const status = () => fetch('/status').then(response => response.json());
  if ((await status()).pronto) return;

  const overlay = document.createElement('div');
  overlay.style.cssText = 'position:fixed;inset:0;z-index:9999;background:#0d1430;color:#fff;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:14px;font-family:Lato,sans-serif';
  overlay.innerHTML = '<h2>Poke<span style="color:#e5334a">Catalog</span></h2><p id="etapa"></p><progress id="prog" style="width:240px"></progress>';
  document.body.appendChild(overlay);

  for (;;) {
    const state = await status();
    overlay.querySelector('#etapa').textContent = state.etapa;
    if (state.total) {
      const progress = overlay.querySelector('#prog');
      progress.max = state.total;
      progress.value = state.feito;
    }
    if (state.erro) throw new Error(state.etapa);
    if (state.pronto) break;
    await new Promise(resolve => setTimeout(resolve, 1000));
  }
  overlay.remove();
}

async function load(path, root = document.body) {
  document.getElementById('erro')?.remove();
  try {
    await pronto();
    const data = await api(path);
    render(root, Array.isArray(data) ? { itens: data } : data);
    return data;
  } catch (error) {
    console.error(error);
    document.body.insertAdjacentHTML('afterbegin', `<p id="erro" style="color:#d9172f;padding:12px">Erro: ${error.message}</p>`);
  }
}

protegerPagina();