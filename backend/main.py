
from fastapi import FastAPI, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from backend.database import obter_conexao
from pydantic import BaseModel

import mysql.connector
import os
import bcrypt
import jwt

from datetime import datetime, timedelta, timezone


# =====================================
# CONFIGURAÇÃO DA API
# =====================================

app = FastAPI(
    title="MusicList API",
    description="API do sistema de gerenciamento de playlists musicais",
    version="1.0.0"
)


# =====================================
# CONFIGURAÇÃO JWT
# =====================================

JWT_SECRET = os.getenv("JWT_SECRET")
JWT_ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")
JWT_EXPIRE_MINUTES = int(
    os.getenv("JWT_EXPIRE_MINUTES", "60")
)

security = HTTPBearer()


# =====================================
# MODELOS PYDANTIC
# =====================================

class DadosLogin(BaseModel):
    email: str
    senha: str


class PlaylistCriacao(BaseModel):
    nome: str
    descricao: str = ""
    publica: bool = False


class MusicaPlaylist(BaseModel):
    id_musica: int


class AlbumCriacao(BaseModel):
    titulo: str
    ano_lancamento: int
    id_artista: int | None = None


class MusicaCriacao(BaseModel):
    id_album: int
    id_genero: int
    titulo: str
    duracao: str
    numero_faixa: int


# =====================================
# FUNÇÕES DE AUTENTICAÇÃO
# =====================================

def gerar_token(id_usuario):
    expiracao = datetime.now(timezone.utc) + timedelta(
        minutes=JWT_EXPIRE_MINUTES
    )

    payload = {
        "sub": str(id_usuario),
        "exp": expiracao
    }

    return jwt.encode(
        payload,
        JWT_SECRET,
        algorithm=JWT_ALGORITHM
    )


def obter_usuario_atual(
    credenciais: HTTPAuthorizationCredentials = Depends(security)
):
    conexao = None
    cursor = None

    try:
        token = credenciais.credentials

        payload = jwt.decode(
            token,
            JWT_SECRET,
            algorithms=[JWT_ALGORITHM]
        )

        id_usuario = int(payload["sub"])

        conexao = obter_conexao()
        cursor = conexao.cursor(dictionary=True)

        cursor.execute("""
            SELECT id_usuario, nome, email
            FROM usuario
            WHERE id_usuario = %s
        """, (id_usuario,))

        usuario = cursor.fetchone()

        if not usuario:
            raise HTTPException(
                status_code=401,
                detail="Usuário não encontrado."
            )

        cursor.execute("""
            SELECT p.nome
            FROM usuario_perfil up
            JOIN perfil p
                ON up.id_perfil = p.id_perfil
            WHERE up.id_usuario = %s
        """, (id_usuario,))

        usuario["perfis"] = [
            linha["nome"] for linha in cursor.fetchall()
        ]

        return usuario

    except HTTPException:
        raise

    except (jwt.InvalidTokenError, KeyError, ValueError):
        raise HTTPException(
            status_code=401,
            detail="Token inválido ou expirado."
        )

    finally:
        if cursor:
            cursor.close()

        if conexao and conexao.is_connected():
            conexao.close()


def exigir_perfil(usuario, perfil):
    if perfil not in usuario["perfis"]:
        raise HTTPException(
            status_code=403,
            detail="Você não possui permissão para realizar esta operação."
        )


def obter_artista_usuario(id_usuario):
    conexao = None
    cursor = None

    try:
        conexao = obter_conexao()
        cursor = conexao.cursor(dictionary=True)

        cursor.execute("""
            SELECT id_artista
            FROM usuario_artista
            WHERE id_usuario = %s
        """, (id_usuario,))

        resultado = cursor.fetchone()

        return resultado["id_artista"] if resultado else None

    finally:
        if cursor:
            cursor.close()

        if conexao and conexao.is_connected():
            conexao.close()


# =====================================
# ROTAS INICIAIS
# =====================================

@app.get("/")
def inicio():
    return {
        "mensagem": "Bem-vindo à API do MusicList!"
    }


@app.get("/health")
def verificar_status():
    return {
        "status": "ok",
        "mensagem": "API do MusicList está funcionando!"
    }


# =====================================
# LOGIN E DADOS DO USUÁRIO
# =====================================

@app.post("/login")
def login(dados: DadosLogin):
    conexao = None
    cursor = None

    try:
        conexao = obter_conexao()
        cursor = conexao.cursor(dictionary=True)

        cursor.execute("""
            SELECT id_usuario, nome, email, senha
            FROM usuario
            WHERE email = %s
        """, (dados.email,))

        usuario = cursor.fetchone()

        if not usuario:
            raise HTTPException(
                status_code=401,
                detail="E-mail ou senha incorretos."
            )

        senha_valida = bcrypt.checkpw(
            dados.senha.encode("utf-8"),
            usuario["senha"].encode("utf-8")
        )

        if not senha_valida:
            raise HTTPException(
                status_code=401,
                detail="E-mail ou senha incorretos."
            )

        cursor.execute("""
            SELECT p.nome
            FROM usuario_perfil up
            JOIN perfil p
                ON up.id_perfil = p.id_perfil
            WHERE up.id_usuario = %s
        """, (usuario["id_usuario"],))

        perfis = [
            linha["nome"] for linha in cursor.fetchall()
        ]

        token = gerar_token(usuario["id_usuario"])

        return {
            "access_token": token,
            "token_type": "bearer",
            "usuario": {
                "id_usuario": usuario["id_usuario"],
                "nome": usuario["nome"],
                "email": usuario["email"],
                "perfis": perfis
            }
        }

    except HTTPException:
        raise

    except mysql.connector.Error:
        raise HTTPException(
            status_code=500,
            detail="Erro ao realizar login."
        )

    finally:
        if cursor:
            cursor.close()

        if conexao and conexao.is_connected():
            conexao.close()


@app.get("/me")
def meus_dados(
    usuario: dict = Depends(obter_usuario_atual)
):
    return usuario


# =====================================
# CATÁLOGO MUSICAL
# =====================================

@app.get("/musicas")
def listar_musicas():
    conexao = None
    cursor = None

    try:
        conexao = obter_conexao()
        cursor = conexao.cursor(dictionary=True)

        cursor.execute("""
            SELECT *
            FROM vw_catalogo_musical
            ORDER BY musica
        """)

        return cursor.fetchall()

    except mysql.connector.Error:
        raise HTTPException(
            status_code=500,
            detail="Erro ao consultar o catálogo musical."
        )

    finally:
        if cursor:
            cursor.close()

        if conexao and conexao.is_connected():
            conexao.close()


@app.get("/generos")
def listar_generos():
    conexao = None
    cursor = None

    try:
        conexao = obter_conexao()
        cursor = conexao.cursor(dictionary=True)

        cursor.execute("""
            SELECT id_genero, nome
            FROM genero
            ORDER BY nome
        """)

        return cursor.fetchall()

    finally:
        if cursor:
            cursor.close()

        if conexao and conexao.is_connected():
            conexao.close()


@app.get("/artistas")
def listar_artistas():
    conexao = None
    cursor = None

    try:
        conexao = obter_conexao()
        cursor = conexao.cursor(dictionary=True)

        cursor.execute("""
            SELECT id_artista, nome, pais_origem
            FROM artista
            ORDER BY nome
        """)

        return cursor.fetchall()

    finally:
        if cursor:
            cursor.close()

        if conexao and conexao.is_connected():
            conexao.close()


# =====================================
# PLAYLISTS PÚBLICAS E DO USUÁRIO
# =====================================

@app.get("/playlists/publicas")
def listar_playlists_publicas():
    conexao = None
    cursor = None

    try:
        conexao = obter_conexao()
        cursor = conexao.cursor(dictionary=True)

        cursor.execute("""
            SELECT *
            FROM vw_playlists_publicas
            ORDER BY playlist
        """)

        return cursor.fetchall()

    except mysql.connector.Error:
        raise HTTPException(
            status_code=500,
            detail="Erro ao consultar playlists públicas."
        )

    finally:
        if cursor:
            cursor.close()

        if conexao and conexao.is_connected():
            conexao.close()


@app.get("/minhas-playlists")
def listar_minhas_playlists(
    usuario: dict = Depends(obter_usuario_atual)
):
    conexao = None
    cursor = None

    try:
        conexao = obter_conexao()
        cursor = conexao.cursor(dictionary=True)

        cursor.execute("""
            SELECT
                p.id_playlist,
                p.nome AS playlist,
                p.descricao,
                p.publica,
                p.data_criacao,
                COUNT(pm.id_musica) AS quantidade_musicas
            FROM playlist p
            LEFT JOIN playlist_musica pm
                ON p.id_playlist = pm.id_playlist
            WHERE p.id_usuario = %s
            GROUP BY
                p.id_playlist,
                p.nome,
                p.descricao,
                p.publica,
                p.data_criacao
            ORDER BY p.data_criacao DESC
        """, (usuario["id_usuario"],))

        return cursor.fetchall()

    finally:
        if cursor:
            cursor.close()

        if conexao and conexao.is_connected():
            conexao.close()


@app.get("/usuarios/{id_usuario}/playlists")
def listar_playlists_usuario(
    id_usuario: int,
    usuario: dict = Depends(obter_usuario_atual)
):
    if (
        usuario["id_usuario"] != id_usuario
        and "administrador" not in usuario["perfis"]
    ):
        raise HTTPException(
            status_code=403,
            detail="Você não tem permissão para consultar estas playlists."
        )

    conexao = None
    cursor = None

    try:
        conexao = obter_conexao()
        cursor = conexao.cursor(dictionary=True)

        cursor.execute("""
            SELECT
                p.id_playlist,
                p.nome AS playlist,
                p.descricao,
                p.publica,
                p.data_criacao,
                COUNT(pm.id_musica) AS quantidade_musicas
            FROM playlist p
            LEFT JOIN playlist_musica pm
                ON p.id_playlist = pm.id_playlist
            WHERE p.id_usuario = %s
            GROUP BY
                p.id_playlist,
                p.nome,
                p.descricao,
                p.publica,
                p.data_criacao
            ORDER BY p.data_criacao DESC
        """, (id_usuario,))

        return cursor.fetchall()

    except mysql.connector.Error:
        raise HTTPException(
            status_code=500,
            detail="Erro ao consultar playlists do usuário."
        )

    finally:
        if cursor:
            cursor.close()

        if conexao and conexao.is_connected():
            conexao.close()


@app.post("/playlists")
def criar_playlist(
    dados: PlaylistCriacao,
    usuario: dict = Depends(obter_usuario_atual)
):
    conexao = None
    cursor = None

    try:
        conexao = obter_conexao()
        cursor = conexao.cursor()

        cursor.callproc(
            "sp_criar_playlist",
            (
                usuario["id_usuario"],
                dados.nome,
                dados.descricao,
                dados.publica
            )
        )

        conexao.commit()

        return {
            "mensagem": "Playlist criada com sucesso!"
        }

    except mysql.connector.Error as erro:
        if conexao:
            conexao.rollback()

        raise HTTPException(
            status_code=400,
            detail=f"Não foi possível criar a playlist: {erro.msg}"
        )

    finally:
        if cursor:
            cursor.close()

        if conexao and conexao.is_connected():
            conexao.close()


@app.get("/playlists/{id_playlist}/musicas")
def listar_musicas_playlist(
    id_playlist: int,
    usuario: dict = Depends(obter_usuario_atual)
):
    conexao = None
    cursor = None

    try:
        conexao = obter_conexao()
        cursor = conexao.cursor(dictionary=True)

        cursor.execute("""
            SELECT id_usuario, publica
            FROM playlist
            WHERE id_playlist = %s
        """, (id_playlist,))

        playlist = cursor.fetchone()

        if not playlist:
            raise HTTPException(
                status_code=404,
                detail="Playlist não encontrada."
            )

        eh_proprietario = (
            playlist["id_usuario"] == usuario["id_usuario"]
        )

        eh_admin = "administrador" in usuario["perfis"]

        if (
            not playlist["publica"]
            and not eh_proprietario
            and not eh_admin
        ):
            raise HTTPException(
                status_code=403,
                detail="Você não tem permissão para acessar esta playlist."
            )

        cursor.execute("""
            SELECT
                pm.id_musica,
                vc.musica,
                vc.artistas,
                vc.album,
                vc.genero,
                vc.duracao,
                pm.ordem
            FROM playlist_musica pm
            JOIN vw_catalogo_musical vc
                ON pm.id_musica = vc.id_musica
            WHERE pm.id_playlist = %s
            ORDER BY pm.ordem
        """, (id_playlist,))

        return cursor.fetchall()

    finally:
        if cursor:
            cursor.close()

        if conexao and conexao.is_connected():
            conexao.close()


@app.post("/playlists/{id_playlist}/musicas")
def adicionar_musica(
    id_playlist: int,
    dados: MusicaPlaylist,
    usuario: dict = Depends(obter_usuario_atual)
):
    conexao = None
    cursor = None

    try:
        conexao = obter_conexao()
        cursor = conexao.cursor()

        cursor.callproc(
            "sp_adicionar_musica_playlist",
            (
                usuario["id_usuario"],
                id_playlist,
                dados.id_musica
            )
        )

        conexao.commit()

        return {
            "mensagem": "Música adicionada à playlist!"
        }

    except mysql.connector.Error as erro:
        if conexao:
            conexao.rollback()

        raise HTTPException(
            status_code=400,
            detail=f"Não foi possível adicionar a música: {erro.msg}"
        )

    finally:
        if cursor:
            cursor.close()

        if conexao and conexao.is_connected():
            conexao.close()


@app.delete("/playlists/{id_playlist}/musicas/{id_musica}")
def remover_musica(
    id_playlist: int,
    id_musica: int,
    usuario: dict = Depends(obter_usuario_atual)
):
    conexao = None
    cursor = None

    try:
        conexao = obter_conexao()
        cursor = conexao.cursor()

        cursor.callproc(
            "sp_remover_musica_playlist",
            (
                usuario["id_usuario"],
                id_playlist,
                id_musica
            )
        )

        conexao.commit()

        return {
            "mensagem": "Música removida da playlist!"
        }

    except mysql.connector.Error as erro:
        if conexao:
            conexao.rollback()

        raise HTTPException(
            status_code=400,
            detail=f"Não foi possível remover a música: {erro.msg}"
        )

    finally:
        if cursor:
            cursor.close()

        if conexao and conexao.is_connected():
            conexao.close()


# =====================================
# ADMINISTRAÇÃO
# =====================================

@app.get("/admin/usuarios")
def listar_usuarios(
    usuario: dict = Depends(obter_usuario_atual)
):
    exigir_perfil(usuario, "administrador")

    conexao = None
    cursor = None

    try:
        conexao = obter_conexao()
        cursor = conexao.cursor(dictionary=True)

        cursor.execute("""
            SELECT *
            FROM vw_usuarios_perfis
            ORDER BY nome
        """)

        return cursor.fetchall()

    finally:
        if cursor:
            cursor.close()

        if conexao and conexao.is_connected():
            conexao.close()


# =====================================
# GERENCIAMENTO DE ÁLBUNS
# =====================================

@app.post("/albuns")
def criar_album(
    dados: AlbumCriacao,
    usuario: dict = Depends(obter_usuario_atual)
):
    eh_admin = "administrador" in usuario["perfis"]
    eh_artista = "artista" in usuario["perfis"]

    if not eh_admin and not eh_artista:
        raise HTTPException(
            status_code=403,
            detail="Apenas administradores e artistas podem cadastrar álbuns."
        )

    if eh_artista and not eh_admin:
        id_artista = obter_artista_usuario(
            usuario["id_usuario"]
        )

        if not id_artista:
            raise HTTPException(
                status_code=403,
                detail="Sua conta não possui um artista associado."
            )

    else:
        id_artista = dados.id_artista

        if not id_artista:
            raise HTTPException(
                status_code=400,
                detail="Informe o artista responsável pelo álbum."
            )

    conexao = None
    cursor = None

    try:
        conexao = obter_conexao()
        cursor = conexao.cursor()

        cursor.execute("""
            INSERT INTO album (
                id_artista,
                titulo,
                ano_lancamento
            )
            VALUES (%s, %s, %s)
        """, (
            id_artista,
            dados.titulo,
            dados.ano_lancamento
        ))

        id_album = cursor.lastrowid

        conexao.commit()

        return {
            "mensagem": "Álbum cadastrado com sucesso!",
            "id_album": id_album
        }

    except mysql.connector.Error:
        if conexao:
            conexao.rollback()

        raise HTTPException(
            status_code=400,
            detail="Não foi possível cadastrar o álbum. Verifique os dados informados."
        )

    finally:
        if cursor:
            cursor.close()

        if conexao and conexao.is_connected():
            conexao.close()


# =====================================
# GERENCIAMENTO DE MÚSICAS
# =====================================

@app.post("/musicas")
def criar_musica(
    dados: MusicaCriacao,
    usuario: dict = Depends(obter_usuario_atual)
):
    eh_admin = "administrador" in usuario["perfis"]
    eh_artista = "artista" in usuario["perfis"]

    if not eh_admin and not eh_artista:
        raise HTTPException(
            status_code=403,
            detail="Você não possui permissão para cadastrar músicas."
        )

    conexao = None
    cursor = None

    try:
        conexao = obter_conexao()
        cursor = conexao.cursor(dictionary=True)

        cursor.execute("""
            SELECT id_artista
            FROM album
            WHERE id_album = %s
        """, (dados.id_album,))

        album = cursor.fetchone()

        if not album:
            raise HTTPException(
                status_code=404,
                detail="Álbum não encontrado."
            )

        id_artista_album = album["id_artista"]

        if eh_artista and not eh_admin:
            id_artista_usuario = obter_artista_usuario(
                usuario["id_usuario"]
            )

            if id_artista_usuario != id_artista_album:
                raise HTTPException(
                    status_code=403,
                    detail="Você só pode cadastrar músicas nos seus próprios álbuns."
                )

        cursor.execute("""
            INSERT INTO musica (
                id_album,
                id_genero,
                titulo,
                duracao,
                numero_faixa
            )
            VALUES (%s, %s, %s, %s, %s)
        """, (
            dados.id_album,
            dados.id_genero,
            dados.titulo,
            dados.duracao,
            dados.numero_faixa
        ))

        id_musica = cursor.lastrowid

        cursor.execute("""
            INSERT INTO artista_musica (
                id_artista,
                id_musica
            )
            VALUES (%s, %s)
        """, (id_artista_album, id_musica))

        conexao.commit()

        return {
            "mensagem": "Música cadastrada com sucesso!",
            "id_musica": id_musica
        }

    except HTTPException:
        raise

    except mysql.connector.Error:
        if conexao:
            conexao.rollback()

        raise HTTPException(
            status_code=400,
            detail="Não foi possível cadastrar a música. Verifique os dados e a faixa do álbum."
        )

    finally:
        if cursor:
            cursor.close()

        if conexao and conexao.is_connected():
            conexao.close()
