# MusicList — Roteiro de demonstração

## 1. Iniciar o projeto

Abra o terminal na pasta raiz do projeto e ative o ambiente virtual:

**Windows:**
```bash
.venv\Scripts\activate
```

Inicie o backend:

```bash
uvicorn backend.main:app --reload
```

Em outro terminal, também na pasta raiz, ative o ambiente virtual e inicie o frontend:

```bash
.venv\Scripts\activate
streamlit run frontend/app.py
```

A aplicação estará disponível em:

- **Streamlit:** http://localhost:8501
- **FastAPI (Swagger):** http://localhost:8000/docs

## 2. Tipos de usuário e demonstrações

### 2.1 Administrador

**Exemplo de usuário:** Administrador do Sistema  
**E-mail:** admin@musiclist.com

O administrador possui permissões mais amplas no sistema.

**Pelo Streamlit:**
- Realizar login.
- Mostrar o catálogo musical.
- Consultar playlists públicas.
- Mostrar as próprias playlists.

**Pelo Swagger (FastAPI):**
- Realizar login pela rota `POST /login`, caso ainda não tenha um token.
- Autorizar o token utilizando o botão `Authorize`.
- Abrir a rota `POST /albuns`.
- Criar um álbum informando seu título, ano e artista.

Exemplo de requisição:

```json
{
  "titulo": "Album de Teste",
  "ano_lancamento": 2026,
  "id_artista": 3
}
```

O administrador pode criar álbuns vinculados a qualquer artista.

### 2.2 Artista

**Exemplo de usuário:** Ana Silva  
**E-mail:** ana@musiclist.com

O artista possui permissões relacionadas ao gerenciamento de seus próprios álbuns e músicas.

**Pelo Streamlit:**
- Realizar login.
- Consultar o catálogo musical.
- Mostrar suas playlists.

**Pelo Swagger (FastAPI):**
- Realizar login pela rota `POST /login`.
- Autorizar o token do artista.
- Abrir a rota `POST /albuns`.
- Criar um álbum próprio, sem precisar informar o ID do artista.

Exemplo de requisição:

```json
{
  "titulo": "Minhas Novas Composições",
  "ano_lancamento": 2026
}
```

Depois, utilizar a rota `POST /musicas` para cadastrar uma música no álbum criado.

Exemplo:

```json
{
  "id_album": 6,
  "id_genero": 4,
  "titulo": "Nova Canção",
  "duracao": "00:03:30",
  "numero_faixa": 1
}
```

**Restrição importante:** o artista só pode cadastrar músicas em álbuns vinculados ao seu próprio perfil. Para demonstrar isso, pode-se tentar cadastrar uma música em um álbum de outro artista, verificando o retorno `403 Forbidden`.

### 2.3 Usuário comum

**Exemplo de usuário:** Carlos Souza  
**E-mail:** carlos@musiclist.com

O usuário comum possui acesso às funcionalidades de consulta e gerenciamento de playlists pessoais.

**Pelo Streamlit:**
- Realizar login.
- Consultar o catálogo musical.
- Visualizar playlists públicas.
- Consultar suas próprias playlists.
- Criar uma playlist.
- Adicionar uma música à playlist.
- Remover uma música da playlist.

## 3. Demonstração da API — FastAPI

Acessar:

http://localhost:8000/docs

Mostrar algumas rotas disponíveis:

- `POST /login`
- `GET /musicas`
- `GET /playlists/publicas`
- `POST /playlists`
- `POST /playlists/{id_playlist}/musicas`
- `POST /albuns`
- `POST /musicas`

Explicar brevemente que o FastAPI recebe as requisições do Streamlit, verifica as permissões necessárias, realiza as operações no MySQL e retorna os resultados.

## Observações

- Verificar se o MySQL está iniciado antes da apresentação.
- Conferir se o arquivo `.env` está configurado.
- Deixar as senhas dos usuários de teste disponíveis.
- Testar previamente as rotas de criação de álbuns e músicas.
- Conferir os IDs reais dos artistas, gêneros e álbuns antes de utilizar os exemplos.
- Lembrar que cada usuário precisa utilizar seu próprio token no Swagger.