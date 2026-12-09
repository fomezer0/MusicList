# MusicList 🎵

Sistema web de gerenciamento de playlists musicais, desenvolvido como projeto acadêmico da disciplina de Banco de Dados II.

## Sobre o projeto

O MusicList permite o gerenciamento de usuários, artistas, álbuns, músicas e playlists, contando com diferentes níveis de acesso conforme o perfil do usuário.

## Tecnologias utilizadas

- **Python** – Linguagem principal.
- **Streamlit** – Interface web.
- **FastAPI** – Desenvolvimento da API REST.
- **MySQL** – Banco de dados relacional.
- **JWT e Bcrypt** – Autenticação e segurança.

## Funcionalidades

- Cadastro e autenticação de usuários.
- Gerenciamento de playlists.
- Consulta de músicas, artistas e álbuns.
- Controle de acesso por perfil (administrador, artista e usuário comum).
- Procedures e Views para operações e consultas no banco de dados.

## Estrutura

O projeto utiliza uma arquitetura dividida em três partes principais:

- **Frontend:** interface desenvolvida com Streamlit.
- **Backend:** API desenvolvida com FastAPI.
- **Banco de dados:** MySQL, responsável pelo armazenamento e gerenciamento das informações.

## Execução

É necessário ter Python e MySQL instalados.

1. Clone o repositório.
2. Instale as dependências com `pip install -r requirements.txt`.
3. Configure as credenciais de acesso ao MySQL e as variáveis de ambiente.
4. Inicie a API com `uvicorn backend.main:app --reload`.
5. Em outro terminal, execute `streamlit run app.py`.

A documentação interativa da API pode ser acessada em `http://localhost:8000/docs`.

## Observações

O projeto ainda está em desenvolvimento. Algumas partes da interface e funcionalidades de autorização e controle de acesso ainda precisam ser implementadas ou aprimoradas.
