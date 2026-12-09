import sys
import os
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
BACKEND_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_ROOT / "src"))

from fastapi import FastAPI, HTTPException, APIRouter, Request, Cookie
from fastapi.responses import JSONResponse, HTMLResponse, RedirectResponse, Response
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

from functools import lru_cache
from concurrent.futures import ThreadPoolExecutor
from fastapi.staticfiles import StaticFiles

import threading
import requests
import sqlite3
from typing import List

from database import init_db, get_db, hash_password, verify_password, create_session, get_user_by_session, delete_session

router = APIRouter()

app = FastAPI()
app.include_router(router) 

templates = Jinja2Templates(directory=str(PROJECT_ROOT / "frontend" / "src" / "pages"))

BASE = "https://pokeapi.co/api/v2"
http = requests.Session()
art = lambda i: f"https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/other/official-artwork/{i}.png"

estado = {"pronto": False, "erro": False, "etapa": "Iniciando...", "feito": 0, "total": 0}


class LoginPayload(BaseModel):
    username: str
    password: str


class RegisterPayload(BaseModel):
    username: str
    email: str
    password: str


class PreferencesPayload(BaseModel):
    idioma: str = "pt-BR"
    aparencia: str = "clara"
    notificacoes_ativas: bool = True


class TeamPokemonPayload(BaseModel):
    id: int
    nome: str
    imagem: str = ""
    tipos: list[str] = []


class TeamPayload(BaseModel):
    name: str = "Meu Time"
    game: str = "firered"
    pokemon: list[TeamPokemonPayload] = []


class PasswordPayload(BaseModel):
    senha_atual: str
    nova_senha: str


def validar_game_slug(slug: str):
    try:
        return jogo_ou_404(slug)
    except HTTPException:
        raise HTTPException(404, "Jogo não encontrado")


ROMANO = dict(i=1, ii=2, iii=3, iv=4, v=5, vi=6, vii=7, viii=8, ix=9)
POKEBALL = "https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/items/poke-ball.png"
MASCOTE = {"red":6,"blue":9,"yellow":25,"gold":250,"silver":249,"crystal":245,"ruby":383,"sapphire":382,
    "emerald":384,"firered":6,"leafgreen":3,"diamond":483,"pearl":484,"platinum":487,"heartgold":250,
    "soulsilver":249,"black":644,"white":643,"black-2":646,"white-2":646,"x":716,"y":717,
    "omega-ruby":383,"alpha-sapphire":382,"sun":791,"moon":792,"ultra-sun":800,"ultra-moon":800,
    "sword":888,"shield":889,"brilliant-diamond":483,"shining-pearl":484,"legends-arceus":493,
    "scarlet":1007,"violet":1008}


PRINCIPAIS = {"red","blue","yellow","gold","silver","crystal","ruby","sapphire","emerald","firered","leafgreen",
    "diamond","pearl","platinum","heartgold","soulsilver","black","white","black-2","white-2","x","y",
    "omega-ruby","alpha-sapphire","sun","moon","ultra-sun","ultra-moon","sword","shield",
    "brilliant-diamond","shining-pearl","scarlet","violet"} 


TIPOS_PT = {"normal":"Normal","fire":"Fogo","water":"Água","electric":"Elétrico","grass":"Grama","ice":"Gelo",
            "fighting":"Lutador","poison":"Veneno","ground":"Chão","flying":"Voador","psychic":"Psíquico",
            "bug":"Inseto","rock":"Pedra","ghost":"Fantasma","dragon":"Dragão","dark":"Sombrio","steel":"Aço","fairy":"Fada"}



# Function to perform a simple request to the PokéAPI
def get_pokemon_info(pokemon_name):
    try:
        # Make a GET request to the PokéAPI
        # response = requests.get(f"https://pokeapi.co/api/v2/pokemon/{pokemon_name}")
        response = requests.get(f"https://pokeapi.co/api/v2/pokemon/94/")
        response.raise_for_status()  # Raise an error for bad responses

        # Parse the JSON response
        pokemon_info = response.json()

        # Return the Pokemon information as JSON
        return JSONResponse(content=pokemon_info)

    except requests.exceptions.HTTPError as http_err:
        return JSONResponse(content={"error": f"HTTP error occurred: {http_err}", "status_code": 400})
    except requests.exceptions.RequestException as err:
        return JSONResponse(content={"error": f"An error occurred: {err}", "status_code": 500})

def get_pokemon_id(pkm_id):
    try:
        response = requests.get(f"https://pokeapi.co/api/v2/pokemon/{pkm_id}/")


        pokemon_info = response.json()
        return JSONResponse(content=pokemon_info)

    except requests.exceptions.HTTPError as http_err:
        return JSONResponse(content={"error": f"HTTP error occurred: {http_err}", "status_code": 400})
    except requests.exceptions.RequestException as err:
        return JSONResponse(content={"error": f"An error occurred: {err}", "status_code": 500})



# Functions to get the pokemon moves
def get_pokemon_locations_moves_info(pokemon_name, game_name):
    try:
        # Make a GET request to the PokéAPI to get the pokemon's locations
        response = requests.get(f'https://pokeapi.co/api/v2/pokemon/{pokemon_name}')
        response.raise_for_status()

        # Parse the JSON response
        pokemon_info_moves = response.json()['moves']

        # Create a list to store the moves
        moves = [
            # 'name': 'name',
            # 'learning_method': 'learning_method',
            # 'learning_level': 'learning_level',
        ]

        for move in pokemon_info_moves:
            for details in move['version_group_details']:
                if game_name in details['version_group']['name']:
                    resp = {
                    'name':move.get('move')['name'],
                    'learning_method':details['move_learn_method']['name'],
                    'learning_level': details['level_learned_at'],
                    'game':details['version_group']['name'],
        }
                    moves.append(resp)
        if len(moves) == 0:
            # If no moves were found, return an empty list
            return 'Not found moves for the given Pokémon and game combination.'
        return JSONResponse(content=moves)


    except requests.exceptions.HTTPError as http_err:
        return JSONResponse(content={'error': f'HTTP error occurred: {http_err}', 'status_code': 400})
    except requests.exceptions.RequestException as err:
        return JSONResponse(content={'error': f'An error occurred: {err}', 'status_code': 500})


# Function to get the sprite of a Pokémon in a specific game
def get_pokemon_sprite_info(pokemon_name):
    try:
        # Make a GET request to the PokéAPI to get the pokemon's locations
        response = requests.get(f'https://pokeapi.co/api/v2/pokemon/{pokemon_name}')
        response.raise_for_status()

        # Parse the JSON response
        pokemon_info_sprite = response.json()['sprites']['front_default']

        return pokemon_info_sprite


    except requests.exceptions.HTTPError as http_err:
        return JSONResponse(content={'error': f'HTTP error occurred: {http_err}', 'status_code': 400})
    except requests.exceptions.RequestException as err:
        return JSONResponse(content={'error': f'An error occurred: {err}', 'status_code': 500})


# Function to get the locations of a Pokémon in a specific game
def get_pokemon_locations_info(pokemon_name, game_name):
    try:
        # Make a GET request to the PokéAPI to get the pokemon's locations
        response = requests.get(f'https://pokeapi.co/api/v2/pokemon/{pokemon_name}')
        response.raise_for_status()

        # Parse the JSON response
        pokemon_info = response.json()

        response = requests.get(pokemon_info['location_area_encounters'])
        response.raise_for_status()

        locations_info = response.json()

        # Filter locations based on the game
        locations = []
        for area in locations_info:
            for detail in area['version_details']:
                if game_name in detail['version']['name']:
                    locations.append(area['location_area']['name'],
                        # 'details': detail
                    )

        if len(locations) == 0:
            # If no moves were found, return an empty list
            return 'Not found moves for the given Pokémon and game combination.'

        # Return the list of locations as JSON
        return JSONResponse(content=locations)

    except requests.exceptions.HTTPError as http_err:
        return JSONResponse(content={'error': f'HTTP error occurred: {http_err}', 'status_code': 400})
    except requests.exceptions.RequestException as err:
        return JSONResponse(content={'error': f'An error occurred: {err}', 'status_code': 500})


# Route to handle requests for Pokemon information
@app.get("/pokemon/{pokemon_name}")
async def get_pokemon(pokemon_name: str):
    return get_pokemon_info(pokemon_name)

# Route to handle requests for Pokémon locations
@app.get("/pokemon/{pokemon_name}/locations/{game_name}")
async def get_pokemon_locations(pokemon_name: str, game_name: str):
    return get_pokemon_locations_info(pokemon_name, game_name)

# Route to handle request for Pokemon Moves
@app.get("/pokemon/{pokemon_name}/moves/{game_name}")
async def get_pokemon_locations_moves(pokemon_name: str, game_name: str):
    return get_pokemon_locations_moves_info(pokemon_name, game_name)

@app.get("/pokemon/{pokemon_name}/sprite")
async def get_pokemon_sprite(pokemon_name: str):
    return get_pokemon_sprite_info(pokemon_name)

@app.get("/")
async def inicio():
    return RedirectResponse(url="/01-entrar.html")


def usuario_da_sessao(pokecatalog_session: str | None = Cookie(default=None)):
    user = get_user_by_session(pokecatalog_session)
    if not user:
        raise HTTPException(401, "Sessão inválida ou expirada")
    return user


@app.post("/auth/register")
def cadastrar(payload: RegisterPayload, response: Response):
    if len(payload.username.strip()) < 3:
        raise HTTPException(400, "Nome de usuário deve ter pelo menos 3 caracteres")
    if len(payload.password) < 4:
        raise HTTPException(400, "Senha deve ter pelo menos 4 caracteres")
    connection = get_db()
    try:
        try:
            cursor = connection.execute(
                "INSERT INTO usuario (nome_usuario, email, senha_hash) VALUES (?, ?, ?)",
                (payload.username.strip(), payload.email.strip(), hash_password(payload.password)),
            )
            connection.commit()
            user_id = cursor.lastrowid
            if user_id is None:
                raise HTTPException(500, "Não foi possível criar o usuário")
        except sqlite3.IntegrityError:
            raise HTTPException(409, "Usuário ou e-mail já cadastrado")
    finally:
        connection.close()
    token = create_session(user_id)
    response.set_cookie("pokecatalog_session", token, httponly=True, secure=bool(os.getenv("VERCEL")), samesite="lax", max_age=604800)
    return {"ok": True, "usuario": payload.username.strip(), "email": payload.email.strip()}


@app.post("/auth/login")
def login_sqlite(payload: LoginPayload, response: Response):
    connection = get_db()
    try:
        user = connection.execute(
            "SELECT * FROM usuario WHERE nome_usuario = ? COLLATE NOCASE",
            (payload.username.strip(),),
        ).fetchone()
    finally:
        connection.close()
    if not user or not verify_password(payload.password, user["senha_hash"]):
        raise HTTPException(401, "Usuário ou senha inválidos")
    token = create_session(user["id"])
    response.set_cookie("pokecatalog_session", token, httponly=True, secure=bool(os.getenv("VERCEL")), samesite="lax", max_age=604800)
    return {"ok": True, "usuario": user["nome_usuario"], "email": user["email"]}


@app.post("/auth/logout")
def logout_sqlite(response: Response, pokecatalog_session: str | None = Cookie(default=None)):
    delete_session(pokecatalog_session)
    response.delete_cookie("pokecatalog_session")
    return {"ok": True}


@app.get("/auth/me")
def usuario_atual(pokecatalog_session: str | None = Cookie(default=None)):
    current = get_user_by_session(pokecatalog_session)
    if not current:
        raise HTTPException(401, "Não autenticado")
    return {
        "id": current["id"], "usuario": current["nome_usuario"], "email": current["email"],
        "idioma": current["idioma"], "aparencia": current["aparencia"],
        "notificacoes_ativas": bool(current["notificacoes_ativas"])
    }


@app.put("/auth/preferences")
def salvar_preferencias(payload: PreferencesPayload, pokecatalog_session: str | None = Cookie(default=None)):
    current = get_user_by_session(pokecatalog_session)
    if not current:
        raise HTTPException(401, "Não autenticado")
    if payload.idioma not in ("pt-BR", "en-US", "es-ES"):
        raise HTTPException(400, "Idioma inválido")
    if payload.aparencia not in ("clara", "escura", "sistema"):
        raise HTTPException(400, "Aparência inválida")
    connection = get_db()
    try:
        connection.execute(
            "UPDATE usuario SET idioma=?, aparencia=?, notificacoes_ativas=?, atualizado_em=CURRENT_TIMESTAMP WHERE id=?",
            (payload.idioma, payload.aparencia, int(payload.notificacoes_ativas), current["id"]),
        )
        connection.commit()
    finally:
        connection.close()
    return payload.model_dump()


def serializar_team(row, connection):
    pokemon = []
    for item in connection.execute(
        "SELECT posicao, pokemon_api_id, nome, imagem, tipos FROM equipe_pokemon WHERE equipe_id=? ORDER BY posicao",
        (row["id"],),
    ).fetchall():
        import json
        pokemon.append({
            "id": item["pokemon_api_id"], "nome": item["nome"] or "",
            "imagem": item["imagem"] or "", "tipos": json.loads(item["tipos"] or "[]"),
            "posicao": item["posicao"]
        })
    return {"id": row["id"], "name": row["nome"], "game": row["jogo_slug"], "pokemon": pokemon}


@app.get("/teams")
def listar_times(pokecatalog_session: str | None = Cookie(default=None)):
    current = get_user_by_session(pokecatalog_session)
    if not current:
        raise HTTPException(401, "Não autenticado")
    connection = get_db()
    try:
        rows = connection.execute(
            "SELECT * FROM equipe WHERE usuario_id=? ORDER BY atualizado_em DESC",
            (current["id"],),
        ).fetchall()
        return [serializar_team(row, connection) for row in rows]
    finally:
        connection.close()


@app.post("/teams")
def criar_time(payload: TeamPayload, pokecatalog_session: str | None = Cookie(default=None)):
    current = get_user_by_session(pokecatalog_session)
    if not current:
        raise HTTPException(401, "Não autenticado")
    if len(payload.pokemon) > 6:
        raise HTTPException(400, "Um time pode ter no máximo 6 Pokémon")
    validar_game_slug(payload.game)
    connection = get_db()
    try:
        cursor = connection.execute(
            "INSERT INTO equipe (usuario_id, jogo_slug, nome) VALUES (?, ?, ?)",
            (current["id"], payload.game, payload.name[:60]),
        )
        team_id = cursor.lastrowid
        import json
        for posicao, pokemon in enumerate(payload.pokemon, start=1):
            connection.execute(
                "INSERT INTO equipe_pokemon (equipe_id, posicao, pokemon_api_id, nome, imagem, tipos) VALUES (?, ?, ?, ?, ?, ?)",
                (team_id, posicao, pokemon.id, pokemon.nome, pokemon.imagem, json.dumps(pokemon.tipos, ensure_ascii=False)),
            )
        connection.commit()
        row = connection.execute("SELECT * FROM equipe WHERE id=?", (team_id,)).fetchone()
        return serializar_team(row, connection)
    finally:
        connection.close()


@app.put("/teams/{team_id}")
def atualizar_time(team_id: int, payload: TeamPayload, pokecatalog_session: str | None = Cookie(default=None)):
    current = get_user_by_session(pokecatalog_session)
    if not current:
        raise HTTPException(401, "Não autenticado")
    if len(payload.pokemon) > 6:
        raise HTTPException(400, "Um time pode ter no máximo 6 Pokémon")
    validar_game_slug(payload.game)
    connection = get_db()
    try:
        owned = connection.execute("SELECT id FROM equipe WHERE id=? AND usuario_id=?", (team_id, current["id"])).fetchone()
        if not owned:
            raise HTTPException(404, "Time não encontrado")
        connection.execute(
            "UPDATE equipe SET jogo_slug=?, nome=?, atualizado_em=CURRENT_TIMESTAMP WHERE id=?",
            (payload.game, payload.name[:60], team_id),
        )
        connection.execute("DELETE FROM equipe_pokemon WHERE equipe_id=?", (team_id,))
        import json
        for posicao, pokemon in enumerate(payload.pokemon, start=1):
            connection.execute(
                "INSERT INTO equipe_pokemon (equipe_id, posicao, pokemon_api_id, nome, imagem, tipos) VALUES (?, ?, ?, ?, ?, ?)",
                (team_id, posicao, pokemon.id, pokemon.nome, pokemon.imagem, json.dumps(pokemon.tipos, ensure_ascii=False)),
            )
        connection.commit()
        row = connection.execute("SELECT * FROM equipe WHERE id=?", (team_id,)).fetchone()
        return serializar_team(row, connection)
    finally:
        connection.close()


@app.delete("/teams/{team_id}")
def excluir_time(team_id: int, pokecatalog_session: str | None = Cookie(default=None)):
    current = get_user_by_session(pokecatalog_session)
    if not current:
        raise HTTPException(401, "Não autenticado")
    connection = get_db()
    try:
        cursor = connection.execute("DELETE FROM equipe WHERE id=? AND usuario_id=?", (team_id, current["id"]))
        connection.commit()
        if cursor.rowcount == 0:
            raise HTTPException(404, "Time não encontrado")
        return {"ok": True}
    finally:
        connection.close()


@app.get("/", response_class=HTMLResponse)
async def get_pokemon_page(request: Request):
    return RedirectResponse(url="/01-entrar.html")

@lru_cache(maxsize=None)          # cache: cada URL só é pedida uma vez
def get(url):
    r = http.get(url, timeout=15)
    r.raise_for_status()
    return r.json()

pid  = lambda url: int(url.rstrip("/").split("/")[-1])
nome = lambda s: s.replace("-", " ").title()
public = lambda j: {k: j[k] for k in ("id", "nome", "regiao", "geracao", "imagem")}


@lru_cache(maxsize=None)
def tipos_por_pokemon():
    """{id: ["Grama","Veneno"]} com só 18 requests (/type) em vez de 1 por Pokémon."""
    with ThreadPoolExecutor(9) as ex:
        res = list(ex.map(lambda t: (t, get(f"{BASE}/type/{t}")["pokemon"]), TIPOS_PT))
    tmp = {}
    for t, lista in res:
        for e in lista:
            tmp.setdefault(pid(e["pokemon"]["url"]), []).append((e["slot"], TIPOS_PT[t]))
    return {i: [n for _, n in sorted(v)] for i, v in tmp.items()}

@lru_cache(maxsize=None)
def JOGOS():
    vs = list(ThreadPoolExecutor(8).map(get, [v["url"] for v in get(f"{BASE}/version?limit=100")["results"]
        if v["name"] in PRINCIPAIS]))
    urls = {v["version_group"]["url"] for v in vs}
    gs = {g["name"]: g for g in ThreadPoolExecutor(8).map(get, urls)}
    jogos = {}
    for v in sorted(vs, key=lambda v: v["id"]):
        g = gs[v["version_group"]["name"]]
        en = next((n["name"] for n in v["names"] if n["language"]["name"] == "en"), v["name"])
        jogos[v["id"]] = dict(
            id=v["id"], nome=f"Pokémon {en}",
            regiao=nome(g["regions"][0]["name"]) if g["regions"] else "—",
            geracao=ROMANO[g["generation"]["name"].split("-")[1]],
            imagem=art(MASCOTE[v["name"]]) if v["name"] in MASCOTE else POKEBALL,
            version=v["name"], group=g["name"],
            pokedexes=[d["name"] for d in g["pokedexes"]],
            generation_url=g["generation"]["url"])

    for j in jogos.values():   # antes do return: versões irmãs (X↔Y, Red↔Blue...)
        j["irmaos"] = [o["version"] for o in jogos.values() if o["group"] == j["group"] and o is not j]

    return jogos

@lru_cache(maxsize=None)
def familias():
    """{species_id: frozenset(ids da linha evolutiva)} (~540 requests, uma vez só)"""
    urls = [c["url"] for c in get(f"{BASE}/evolution-chain?limit=1000")["results"]]
    def ids(n, acc):
        acc.add(pid(n["species"]["url"]))
        for f in n["evolves_to"]: ids(f, acc)
        return acc
    with ThreadPoolExecutor(16) as ex:
        fam = [frozenset(ids(c["chain"], set())) for c in ex.map(get, urls)]
    return {i: f for f in fam for i in f}

def versoes_com_encontro(i):
    return {d["version"]["name"] for a in get(f"{BASE}/pokemon/{i}/encounters") for d in a["version_details"]}

EXCLUSIVOS = {}   # manual p/ gen 8+ (sem dados na API), ex.: {"sword": {id1, id2}, "shield": {...}}

@lru_cache(maxsize=None)
def disponiveis(jogo_id):
    j = JOGOS()[jogo_id]
    base = [i for i, _, _ in especies(j)]
    with ThreadPoolExecutor(16) as ex:
        enc = dict(zip(base, ex.map(versoes_com_encontro, base)))
    grupo, fam = {j["version"], *j["irmaos"]}, familias()
    por_familia = {}
    for i, vs in enc.items():
        por_familia.setdefault(fam.get(i, frozenset({i})), set()).update(vs & grupo)
    ok = set()
    for f, vs in por_familia.items():
        if not vs or j["version"] in vs:      # sem dados → mantém; com dados → só se aparece nesta versão
            ok |= f
    return ok - EXCLUSIVOS.get(j["version"], set())

public = lambda j: {k: j[k] for k in ("id", "nome", "regiao", "geracao", "imagem", "version")}

def jogo_ou_404(ref):                      # aceita "firered" ou "1"
    for j in JOGOS().values():
        if j["version"] == str(ref) or str(j["id"]) == str(ref): return j
    raise HTTPException(404, "Jogo não encontrado")

def especies(j):
    """[(id, nome, nº na pokédex)] juntando todas as pokédex do jogo (ex.: Paldea + Kitakami)."""
    vistos, out = set(), []
    for d in j["pokedexes"]:
        for e in get(f"{BASE}/pokedex/{d}")["pokemon_entries"]:
            i = pid(e["pokemon_species"]["url"])
            if i not in vistos:
                vistos.add(i); out.append((i, e["pokemon_species"]["name"], e["entry_number"]))
    if not out:  # Colosseum/XD não têm pokédex: usa a geração
        for s in sorted(get(j["generation_url"])["pokemon_species"], key=lambda s: pid(s["url"])):
            i = pid(s["url"]); out.append((i, s["name"], i))
    return out

@app.exception_handler(requests.HTTPError)
def erro_pokeapi(request, exc):
    return JSONResponse({"error": str(exc)}, status_code=502)


@app.get("/jogos")
def jogos(regiao: str = ""):
    return [
        public(j)
        for j in JOGOS().values()
        if not regiao or j["regiao"].lower() == regiao.lower()
    ]


@app.get("/jogos/{jogo}/pokemons")
def catalogo(jogo: str, busca: str = "", tipo: str = ""):
    j = jogo_ou_404(jogo)
    tp, ok = tipos_por_pokemon(), disponiveis(j["id"])
    lista = [{"id": i, "nome": nome(n), "imagem": art(i), "nivel": num, "tipos": tp.get(i, [])}
             for i, n, num in especies(j) if i in ok]
    tipos = sorted({t for p in lista for t in p["tipos"]})
    if busca: lista = [p for p in lista if busca.lower() in p["nome"].lower()]
    if tipo and tipo != "Todos": lista = [p for p in lista if tipo in p["tipos"]]
    return {"jogo": public(j), "total": len(lista), "tipos": tipos, "pokemons": lista}


@app.get("/pokemons/{pokemon_id}")
def detalhe(pokemon_id: int, jogo: str = "firered"):
    j = jogo_ou_404(jogo)
    if pokemon_id not in disponiveis(j["id"]): raise HTTPException(404, "Pokémon não disponível neste jogo")
    p = get(f"{BASE}/pokemon/{pokemon_id}")             # request base, reaproveitada abaixo

    locais = []
    for area in get(p["location_area_encounters"]):
        for d in area["version_details"]:
            if d["version"]["name"] == j["version"]:
                metodo = d["encounter_details"][0]["method"]["name"] if d["encounter_details"] else ""
                locais.append(f'{nome(area["location_area"]["name"])} · {nome(metodo)}'.strip(" ·"))

    ataques = sorted(
        ({"nivel": d["level_learned_at"], "nome": nome(m["move"]["name"])}
         for m in p["moves"] for d in m["version_group_details"]
         if d["version_group"]["name"] == j["group"] and d["move_learn_method"]["name"] == "level-up"),
        key=lambda a: a["nivel"])

    return {"id": p["id"], "nome": nome(p["name"]), "imagem": art(p["id"]), "nivel": p["id"],
            "regiao": j["regiao"],
            "tipos": [TIPOS_PT[t["type"]["name"]] for t in sorted(p["types"], key=lambda t: t["slot"])],
            "locais": locais, "ataques": ataques}

app.mount("/script", StaticFiles(directory=str(PROJECT_ROOT / "frontend" / "src" / "script")), name="script")

def aquecer():
    try:
        estado["etapa"] = "Carregando jogos..."
        jogos = JOGOS()
        estado["total"] = len(jogos)
        estado["etapa"] = "Carregando tipos..."
        tipos_por_pokemon()
        estado["etapa"] = "Carregando evoluções..."
        familias()
        for i, j in jogos.items():
            estado["etapa"] = f'Carregando {j["nome"]}...'
            disponiveis(i)
            estado["feito"] += 1
        estado["pronto"] = True
    except Exception as e:
        estado.update(erro=True, etapa=f"Erro: {e}")

@app.on_event("startup")
def startup():
    try:
        init_db()
    except Exception as e:
        estado.update(erro=True, etapa=f"Erro ao inicializar banco: {e}")
        return
    if os.getenv("VERCEL"):
        estado.update(pronto=True, erro=False, etapa="Pronto")
        return
    threading.Thread(target=aquecer, daemon=True).start()

@app.get("/status")
def status():
    return estado

PAGINAS_PUBLICADAS = {
    "01-entrar.html", "02-criar-conta.html", "03-escolha-seu-jogo.html",
    "04-catalogo.html", "06-detalhe-pokemon.html", "07-meus-times.html",
    "08-meu-time-vazio.html", "12-meu-time-preenchido.html",
    "13-configuracoes.html", "14-modal-alterar-senha.html",
    "15-sair-da-conta.html"
}

@app.get("/{template}", response_class=HTMLResponse)
async def get_pokemon_pages(request: Request, template):
    if template not in PAGINAS_PUBLICADAS:
        raise HTTPException(404, "Página não encontrada")
    return templates.TemplateResponse(request=request, name=template)

# Run the FastAPI application
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
