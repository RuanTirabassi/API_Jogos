# API de Jogos

Trabalho final de Programação para Internet: uma API feita com Django para cadastrar
os jogos que eu jogo, e uma página que consome essa API com `fetch`.

Cada jogo tem nome, plataforma, ano de lançamento, nota (de 0 a 10) e se já foi zerado.
Na página é possível listar, cadastrar, marcar como zerado (botão **Zerei** /
**Não zerei**) e excluir jogos, sem recarregar a página.

## Como rodar
Precisa do **Python 3.12 ou mais novo** (o Django 6.1 exige). Confira com `python --version`.

Primeiro clone o repositório e entre na pasta dele (a pasta onde está o `manage.py`,
**não** a pasta `jogos`):

```
git clone https://github.com/RuanTirabassi/API_Jogos.git
cd API_Jogos
```

Depois, dentro da pasta `API_Jogos`:

1. python -m venv venv

2. venv\Scripts\activate
3. pip install -r requirements.txt
4. python manage.py migrate
5. python manage.py runserver

Depois acesse http://127.0.0.1:8000/ (página) ou http://127.0.0.1:8000/api/jogos/ (API).

O passo 1 não mostra nenhuma mensagem quando dá certo. Depois do passo 2 aparece
`(venv)` no começo da linha do terminal.

No Linux ou macOS, troque o passo 2 por `source venv/bin/activate`.

Se o PowerShell recusar o passo 2 dizendo que a execução de scripts está desabilitada,
rode uma vez `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` e tente de novo
(ou use o Prompt de Comando, o `cmd`).

## Admin
Endereço: http://127.0.0.1:8000/admin/

Usuário: admin

Senha: admin123

## Dados de teste
O banco `db.sqlite3` foi enviado junto no repositório, já com o usuário admin e
3 jogos cadastrados (The Legend of Zelda: Breath of the Wild, Minecraft e God of War).

## Rotas da API
| Método | URL              | Descrição          | Respostas     |
|--------|------------------|--------------------|---------------|
| GET    | /api/jogos/      | Lista os jogos     | 200           |
| POST   | /api/jogos/      | Cadastra um jogo   | 201, 400      |
| GET    | /api/jogos/<id>/ | Busca um jogo      | 200, 404      |
| PUT    | /api/jogos/<id>/ | Altera um jogo     | 200, 400, 404 |
| DELETE | /api/jogos/<id>/ | Exclui um jogo     | 204, 404      |

Campos obrigatórios no POST: `nome`, `plataforma` e `ano`. A `nota` é opcional
(padrão 0) e `zerado` começa como `false`. No PUT basta enviar só o que vai mudar,
por exemplo `{"zerado": true}`.

### Mensagens de erro (status 400)
| Situação | Mensagem |
|----------|----------|
| Corpo que não é JSON | JSON inválido. |
| JSON que não é objeto (ex.: `[]`) | Envie os dados do jogo em um objeto JSON. |
| Campo obrigatório faltando, vazio ou só com espaços | O campo nome é obrigatório. |
| nome/plataforma que não é texto | O campo nome deve ser um texto. |
| nome com mais de 200 ou plataforma com mais de 100 caracteres | O nome pode ter no máximo 200 caracteres. |
| ano que não é número inteiro | O campo ano deve ser um número inteiro. |
| ano fora de 1950 a 2100 | O ano deve estar entre 1950 e 2100. |
| nota que não é inteiro de 0 a 10 | A nota deve ser um número inteiro de 0 a 10. |
| zerado diferente de true/false | O campo zerado deve ser true ou false. |

Id inexistente devolve 404 com `{"erro": "Jogo não encontrado."}` e um método não
aceito na URL devolve 405 com `{"erro": "Método não permitido."}`.

Exemplo de JSON de um jogo:

```json
{
    "id": 1,
    "nome": "The Legend of Zelda: Breath of the Wild",
    "plataforma": "Nintendo Switch",
    "ano": 2017,
    "nota": 10,
    "zerado": true
}
```

## Testando pelo console do navegador
Abra http://127.0.0.1:8000/api/jogos/, aperte F12, vá na aba Console e cole:

```js
const resposta = await fetch("/api/jogos/", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ nome: "Hollow Knight", plataforma: "PC", ano: 2017, nota: 10 })
});
console.log(resposta.status, await resposta.json());
```

Para alterar e excluir (troque o 4 pelo id que apareceu):

```js
await fetch("/api/jogos/4/", {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ zerado: true })
});

await fetch("/api/jogos/4/", { method: "DELETE" });
```

## Organização do código
- `config/`: configurações do projeto (`settings.py` e `urls.py`).
- `jogos/models.py`: model `Jogo`.
- `jogos/admin.py`: registro do model no admin.
- `jogos/views.py`: as views da API (`jogos` e `jogo_detalhe`) e a view da página.
- `jogos/urls.py`: rotas `/`, `/api/jogos/` e `/api/jogos/<id>/`.
- `jogos/templates/jogos/index.html`: página que consome a API com `fetch`.
