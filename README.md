# Radar de Gastos Fantasmas: back-end

Atividade final de **Engenharia de Software II** (UFPI, Campus Senador Helvídio Nunes de Barros, Picos). Professor: Raí Araújo de Miranda.

## Sobre o projeto

Pequenas despesas diárias (delivery, transporte por aplicativo, assinaturas) acumulam sem que a pessoa perceba, e as faturas trazem nomes confusos de maquininha. Este back-end recebe as transações bancárias, **traduz** a descrição para o nome real do estabelecimento (ex.: `PAG*MCDONALDS` vira "McDonald's"), **categoriza**, soma os "gastos fantasmas" e **avisa** quando uma categoria chega perto do limite ou o ultrapassa. O usuário nunca digita uma despesa: o sistema só lê.

**Gasto fantasma:** despesa de até R$ 50,00.

## Equipe

- Arthur Luis Cipriano Silva Lopes: motor de processamento e back-end
- Andre Luis Freire Batista: integração bancária, segurança e documentação de execução
- Josivan Carvalho Brito: dashboard e alertas

## Tecnologias

- Python 3.10 ou mais novo
- FastAPI (API e documentação automática)
- SQLAlchemy 2 (acesso ao banco)
- PostgreSQL (persistência)
- Pydantic (validação das entradas)
- pytest (testes automatizados)

## Arquitetura

**Monólito modular em camadas**: as rotas só recebem a requisição e devolvem a resposta, os serviços aplicam as regras de negócio e os modelos descrevem as tabelas.

```
rotas (routers)  ->  serviços (services)  ->  modelos / banco (PostgreSQL)
```

O motor de processamento segue o estilo *pipes and filters*: a transação bruta passa por três etapas em sequência (tradução, categorização e geração da despesa limpa).

```
app/
  database.py        conexão com o banco (lê o .env)
  models.py          tabelas: Categoria, RegraTraducao, Transacao, Despesa
  schemas.py         validação de entrada e formato das respostas
  routers/           transacoes, despesas, alertas, categorias, dashboard
  services/          motor (pipeline), transacoes, alertas, dashboard
main.py              inicia a API e registra as rotas
seed.py              cadastra categorias e regras de tradução iniciais
dados_demo.py        cadastra transações de exemplo (opcional)
criar_tabelas.py     cria as tabelas no banco
tests/               testes automatizados
```

## Banco de dados

| Tabela | Conteúdo |
|---|---|
| `categorias` | nome e teto mensal |
| `regras_traducao` | palavra-chave da fatura, nome real do estabelecimento e categoria |
| `transacoes` | dado bruto (descrição original, valor, data) |
| `despesas` | dado limpo: nome traduzido, valor, data e categoria |

Uma categoria tem várias regras e várias despesas. Cada transação gera uma única despesa. Os valores usam `Numeric(12, 2)`, nunca `float`.

## Como executar

Pré-requisitos: Python 3.10+, PostgreSQL instalado e Git.

### 1. Baixar o projeto
```bash
git clone https://github.com/ArthrL/trabalho-es2.git
cd trabalho-es2
```

### 2. Criar o ambiente virtual e instalar as dependências
No Windows:
```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```
No Linux ou Mac:
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 3. Criar o banco de dados
No pgAdmin (clique direito em *Databases*, depois *Create*, depois *Database*) ou pelo SQL:
```sql
CREATE DATABASE gastos_fantasmas;
```

### 4. Configurar o `.env`
Copie o modelo e edite o arquivo novo, trocando `SUA_SENHA` pela senha do seu PostgreSQL:
```bash
copy .env.example .env
```
(no Linux ou Mac, `cp .env.example .env`). O `.env` não vai para o GitHub.

### 5. Criar as tabelas e os dados iniciais
```bash
python criar_tabelas.py
python seed.py
```
Opcional, para ter dados de exemplo no painel:
```bash
python dados_demo.py
```

### 6. Subir a API
```bash
uvicorn main:app --reload
```
Abra http://127.0.0.1:8000/docs para ver a documentação e testar as rotas clicando.

## Rotas e rastreabilidade

| Rota | Funcionalidade | Requisito |
|---|---|---|
| `POST /transacoes` | recebe uma transação bruta (simula a leitura do Open Finance) | RF01 |
| `GET /transacoes` | lista as transações recebidas | RF01 |
| `POST /transacoes/{id}/processar` | traduz o nome, categoriza e gera a despesa limpa | RF02, RF03 |
| `GET /despesas` | histórico de despesas limpas | RF05 |
| `GET /alertas?mes=AAAA-MM` | acúmulo de gastos fantasmas comparado ao teto de cada categoria | RF04 |
| `GET /categorias` | lista as categorias e seus tetos | RF04 |
| `PUT /categorias/{id}/limite` | altera o teto mensal de uma categoria | RF04 |
| `GET /dashboard/resumo?mes=AAAA-MM` | total do mês, peso dos gastos fantasmas, categorias e maiores estabelecimentos | RF05 |

Sem o parâmetro `mes`, as rotas usam o mês atual.

### Regras de negócio
- **Tradução:** procura no banco a palavra-chave que aparece na descrição. Se mais de uma casar, vence a mais específica (`UBER EATS` ganha de `UBER`).
- **Desconhecido:** vai para a categoria neutra **"Outros"**, mantendo a descrição original, para nunca classificar errado.
- **Alerta:** compara a soma dos gastos fantasmas do mês com o teto da categoria. O status é `ok` (menos de 80% do teto), `atencao` (80% ou mais) ou `estourado` (100% ou mais).

### Respostas de erro
| Código | Quando |
|---|---|
| 404 | transação ou categoria não encontrada |
| 409 | transação duplicada (`id_externo` repetido) ou já processada |
| 422 | entrada inválida (valor zero ou negativo, data futura, mês fora do formato) |

## Testes

```bash
pytest -v
```

São 10 testes automatizados (tradução, regra mais específica, categoria neutra, erros 404, 409 e 422, alerta e dashboard). Eles usam um banco temporário em memória, então **não precisam do PostgreSQL** e não alteram os seus dados.

## Limitações atuais

- A integração com o Open Finance é **simulada**: as transações entram pela rota `POST /transacoes`.
- Não há login nem autenticação de usuários.
- O push de notificação não existe: o alerta só é consultado pela API.
- A comunicação é em HTTP local, sem HTTPS.
- Não há tela: o dashboard devolve os dados em JSON para um futuro front-end.

## Funcionalidades futuras

- Integração real com o Open Finance.
- Autenticação, criptografia e anonimização dos dados (RNF01).
- Notificações push.
- Front-end com gráficos.
- Processamento assíncrono com fila.