
import streamlit as st
import requests
import pandas as pd

API_URL = "http://localhost:8000"

st.set_page_config(
    page_title="MusicList",
    page_icon="🎵",
    layout="wide"
)

# Inicializa a sessão
if "token" not in st.session_state:
    st.session_state.token = None

if "usuario" not in st.session_state:
    st.session_state.usuario = None


def obter_headers():
    return {
        "Authorization": f"Bearer {st.session_state.token}"
    }


def mostrar_erro(resposta):
    try:
        st.error(resposta.json().get("detail", "Ocorreu um erro."))
    except ValueError:
        st.error("Não foi possível completar a operação.")


# =====================================
# TELA DE LOGIN
# =====================================

if not st.session_state.token:

    st.title("🎵 MusicList")
    st.subheader("Sistema de Gerenciamento de Playlists Musicais")

    st.divider()

    coluna1, coluna2, coluna3 = st.columns([1, 2, 1])

    with coluna2:
        st.header("Entrar")

        with st.form("form_login"):
            email = st.text_input("E-mail")
            senha = st.text_input(
                "Senha",
                type="password"
            )

            entrar = st.form_submit_button(
                "Entrar",
                use_container_width=True
            )

            if entrar:
                try:
                    resposta = requests.post(
                        f"{API_URL}/login",
                        json={
                            "email": email,
                            "senha": senha
                        },
                        timeout=5
                    )

                    if resposta.ok:
                        dados = resposta.json()

                        st.session_state.token = dados["access_token"]
                        st.session_state.usuario = dados["usuario"]

                        st.rerun()

                    else:
                        mostrar_erro(resposta)

                except requests.RequestException:
                    st.error("Não foi possível conectar à API.")

# =====================================
# APLICAÇÃO AUTENTICADA
# =====================================

else:

    usuario = st.session_state.usuario

    st.title("🎵 MusicList")

    coluna1, coluna2 = st.columns([4, 1])

    with coluna1:
        st.write(
            f"Bem-vindo, **{usuario['nome']}**!"
        )
        st.caption(
            "Perfil: " + ", ".join(usuario["perfis"])
        )

    with coluna2:
        if st.button("Sair", use_container_width=True):
            st.session_state.token = None
            st.session_state.usuario = None
            st.rerun()

    st.divider()

    aba_catalogo, aba_publicas, aba_minhas = st.tabs([
        "🎶 Catálogo",
        "🌎 Playlists públicas",
        "📂 Minhas playlists"
    ])

    headers = obter_headers()

    # =================================
    # CATÁLOGO
    # =================================

    with aba_catalogo:
        st.header("Catálogo musical")

        try:
            resposta = requests.get(
                f"{API_URL}/musicas",
                timeout=5
            )
            resposta.raise_for_status()

            musicas = resposta.json()

            if musicas:
                df = pd.DataFrame(musicas)

                st.dataframe(
                    df,
                    use_container_width=True,
                    hide_index=True
                )

                st.caption(f"Total de músicas: {len(df)}")
            else:
                st.info("Nenhuma música cadastrada.")

        except requests.RequestException:
            st.error("Não foi possível carregar o catálogo.")

    # =================================
    # PLAYLISTS PÚBLICAS
    # =================================

    with aba_publicas:
        st.header("Playlists públicas")

        try:
            resposta = requests.get(
                f"{API_URL}/playlists/publicas",
                timeout=5
            )
            resposta.raise_for_status()

            playlists = resposta.json()

            if playlists:
                df = pd.DataFrame(playlists)

                st.dataframe(
                    df,
                    use_container_width=True,
                    hide_index=True
                )
            else:
                st.info("Nenhuma playlist pública encontrada.")

        except requests.RequestException:
            st.error("Erro ao carregar playlists públicas.")

    # =================================
    # MINHAS PLAYLISTS
    # =================================

    with aba_minhas:
        st.header("Minhas playlists")

        try:
            resposta = requests.get(
                f"{API_URL}/minhas-playlists",
                headers=headers,
                timeout=5
            )
            resposta.raise_for_status()

            playlists = resposta.json()

            # -----------------------------
            # CRIAR PLAYLIST
            # -----------------------------

            with st.expander("Criar nova playlist"):
                with st.form("form_criar_playlist"):
                    nome = st.text_input("Nome")
                    descricao = st.text_area("Descrição")
                    publica = st.checkbox("Playlist pública")

                    criar = st.form_submit_button("Criar playlist")

                    if criar:
                        resposta = requests.post(
                            f"{API_URL}/playlists",
                            headers=headers,
                            json={
                                "nome": nome,
                                "descricao": descricao,
                                "publica": publica
                            },
                            timeout=5
                        )

                        if resposta.ok:
                            st.success("Playlist criada!")
                            st.rerun()
                        else:
                            mostrar_erro(resposta)

            st.divider()

            # -----------------------------
            # LISTAR PLAYLISTS
            # -----------------------------

            if playlists:
                opcoes = {
                    p["id_playlist"]: p["playlist"]
                    for p in playlists
                }

                id_playlist = st.selectbox(
                    "Selecione uma playlist:",
                    list(opcoes.keys()),
                    format_func=lambda x: opcoes[x]
                )

                # Consulta músicas
                resposta = requests.get(
                    f"{API_URL}/playlists/{id_playlist}/musicas",
                    headers=headers,
                    timeout=5
                )
                resposta.raise_for_status()

                musicas_playlist = resposta.json()

                st.subheader("Músicas da playlist")

                if musicas_playlist:
                    st.dataframe(
                        pd.DataFrame(musicas_playlist),
                        use_container_width=True,
                        hide_index=True
                    )
                else:
                    st.info("Playlist vazia.")

                # Busca catálogo para adicionar músicas
                resposta = requests.get(
                    f"{API_URL}/musicas",
                    timeout=5
                )
                resposta.raise_for_status()

                catalogo = resposta.json()

                if catalogo:
                    musicas_disponiveis = {
                        m["id_musica"]: (
                            f'{m["musica"]} - {m["artistas"] or "Desconhecido"}'
                        )
                        for m in catalogo
                    }

                    # Adicionar música
                    st.subheader("Adicionar música")

                    id_adicionar = st.selectbox(
                        "Escolha uma música:",
                        list(musicas_disponiveis.keys()),
                        format_func=lambda x: musicas_disponiveis[x],
                        key="adicionar"
                    )

                    if st.button("Adicionar à playlist"):
                        resposta = requests.post(
                            f"{API_URL}/playlists/{id_playlist}/musicas",
                            headers=headers,
                            json={"id_musica": id_adicionar},
                            timeout=5
                        )

                        if resposta.ok:
                            st.success("Música adicionada!")
                            st.rerun()
                        else:
                            mostrar_erro(resposta)

                # Remover música
                if musicas_playlist:
                    st.subheader("Remover música")

                    musicas_adicionadas = {
                        m["id_musica"]: m["musica"]
                        for m in musicas_playlist
                    }

                    id_remover = st.selectbox(
                        "Escolha uma música:",
                        list(musicas_adicionadas.keys()),
                        format_func=lambda x: musicas_adicionadas[x],
                        key="remover"
                    )

                    if st.button("Remover da playlist"):
                        resposta = requests.delete(
                            f"{API_URL}/playlists/{id_playlist}/musicas/{id_remover}",
                            headers=headers,
                            timeout=5
                        )

                        if resposta.ok:
                            st.success("Música removida!")
                            st.rerun()
                        else:
                            mostrar_erro(resposta)

            else:
                st.info("Você ainda não possui playlists.")

        except requests.RequestException:
            st.error("Não foi possível carregar suas playlists.")
