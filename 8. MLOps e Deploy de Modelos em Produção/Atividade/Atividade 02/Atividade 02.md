# Atividade 02 — MLOps e Deploy de Modelos em Produção

**Aluno:** Deivison Shindi Takatu  
**Projeto prático:** API de previsão de demanda de bicicletas — previsão em lote  
**Repositório da atividade:** https://github.com/deivisontakatu/pos-inteligencia-artificial/tree/main/8.%20MLOps%20e%20Deploy%20de%20Modelos%20em%20Produ%C3%A7%C3%A3o/Atividade/Atividade%2002  
**Repositório de implementação:** https://github.com/deivisontakatu/aula-mlops  
**Diretório de referência:** `aula02/`

---

## 1. Objetivo da atividade

O objetivo foi evoluir a API desenvolvida nas etapas anteriores do projeto de MLOps, adicionando uma funcionalidade de **previsão em lote (batch prediction)**.

Na primeira versão, a API disponibilizava o endpoint `POST /predict`, que recebia os atributos de uma hora e retornava uma previsão de demanda de bicicletas. Para planejar a redistribuição das bicicletas com antecedência, a equipe de operações precisa consultar as previsões de várias horas de uma só vez.

A solução implementada adiciona o endpoint:

```http
POST /predict/batch
```

Com ele, o consumidor envia uma lista de registros horários e recebe, em uma única resposta:

- A previsão de aluguéis para cada hora enviada.
- O total de aluguéis previsto para todo o lote.
- A versão do modelo utilizada pela API.

Além da implementação do endpoint, a atividade contempla validação dos dados recebidos, testes automatizados e publicação da alteração por meio do pipeline de CI/CD, que constrói e disponibiliza uma nova imagem Docker no GitHub Container Registry (GHCR).

## 2. Contexto e arquitetura da solução

A atividade parte da API criada anteriormente, que já possuía os endpoints `/health` e `/predict`, os schemas de entrada e saída, o carregamento do modelo e a estrutura de testes.

A nova funcionalidade reutiliza os componentes existentes, evitando duplicar a lógica de preparação dos dados e inferência.

### 2.1. Fluxo da requisição

O processamento do lote segue esta sequência:

1. O consumidor envia uma requisição HTTP para `POST /predict/batch`, contendo uma lista de registros horários.
2. A API valida a estrutura do lote e os atributos de cada hora.
3. Os registros são convertidos em um DataFrame do Pandas.
4. Os dados são convertidos para o tipo numérico esperado pelo modelo.
5. O modelo carregado na aplicação realiza a previsão para todas as observações.
6. Os resultados são arredondados para números inteiros e previsões negativas são limitadas a zero.
7. A API calcula a soma das previsões e retorna os resultados acompanhados da versão do modelo.

### 2.2. Visão geral

```mermaid
flowchart TD
    A[Cliente / Sistema de operações] -->|POST /predict/batch| B[API FastAPI]
    B --> C[Validação do schema Lote]
    C --> D[Conversão para DataFrame]
    D --> E[Modelo de Machine Learning]
    E --> F[Tratamento das previsões]
    F --> G[Cálculo do total]
    G --> H[Resposta PrevisaoLote]
```

A implementação permite que o planejamento diário seja realizado com uma única chamada à API, em vez de realizar 24 requisições individuais para consultar as 24 horas de um dia.

## 3. Estrutura do projeto e arquivos utilizados

A implementação foi desenvolvida tomando como referência o material de aula e o desafio 02 do repositório `aula-mlops`.

| Arquivo/diretório | Finalidade |
|---|---|
| `api/main.py` | Aplicação FastAPI, schemas e endpoints da API |
| `api/trecho_main.py` | Trecho de referência com os schemas e o endpoint de previsão em lote |
| `tests/test_api.py` | Testes da API original e cliente de teste com modelo falso |
| `tests/test_batch.py` | Testes automatizados do endpoint `/predict/batch` |
| `desafio02/dia.json` | Dados de entrada com as 24 horas de 15/08/2012 |
| `desafio02/RELATORIO.md` | Estrutura do relatório com evidências da publicação e da execução |
| `Dockerfile` | Definição da imagem da aplicação |
| `.github/workflows/` | Configuração do pipeline de integração e publicação |

O arquivo `api/trecho_main.py`, presente no material de referência, reúne o código que deve ser incorporado ao arquivo principal da API. Ele contém as classes `Lote` e `PrevisaoLote`, além da implementação do endpoint.

O arquivo de testes de referência também foi utilizado como base para a criação dos testes na pasta `tests/`.

### 3.1. Materiais de referência

- [Material da aula 02 — aula-mlops](https://github.com/deivisontakatu/aula-mlops/tree/main/aula02)
- [Desafio 02 — aula-mlops](https://github.com/deivisontakatu/aula-mlops/tree/main/desafio02)
- [Atividade 02 — Pós-graduação em Inteligência Artificial](https://github.com/deivisontakatu/pos-inteligencia-artificial/tree/main/8.%20MLOps%20e%20Deploy%20de%20Modelos%20em%20Produ%C3%A7%C3%A3o/Atividade/Atividade%2002)

---

## 4. Implementação do endpoint de previsão em lote

### 4.1. Schema Lote

Foi criado o schema `Lote`, responsável por receber a lista de horas que serão utilizadas na previsão.

```python
class Lote(BaseModel):
    horas: list[Hora] = Field(
        ...,
        min_length=1,
        max_length=168,
        description="de 1 a 168 horas (uma semana)",
    )
```

O atributo `horas` é uma lista de objetos do tipo `Hora`, reaproveitando a estrutura e as regras de validação já utilizadas pelo endpoint de previsão individual.

Foram estabelecidos os seguintes limites:

| Regra | Validação |
|---|---|
| Quantidade mínima | 1 registro |
| Quantidade máxima | 168 registros |
| Lista vazia | Rejeitada |
| Quantidade superior a uma semana | Rejeitada |
| Estrutura de cada registro | Validada pelo schema `Hora` |

O limite de 168 registros corresponde a sete dias de 24 horas. Essa restrição evita o recebimento de lotes vazios ou excessivamente grandes.

### 4.2. Schema PrevisaoLote

Para padronizar a resposta do endpoint, foi criada a classe `PrevisaoLote`.

```python
class PrevisaoLote(BaseModel):
    cnt: list[int] = Field(
        description="aluguéis previstos, na ordem das horas enviadas"
    )
    total: int = Field(description="soma das previsões")
    model_version: str = Field(
        description="versão do modelo que respondeu"
    )
```

A resposta apresenta três informações:

| Campo | Tipo | Descrição |
|---|---|---|
| `cnt` | Lista de inteiros | Previsão individual para cada hora enviada |
| `total` | Inteiro | Soma de todas as previsões |
| `model_version` | Texto | Versão do modelo utilizado na inferência |

A lista `cnt` mantém a mesma ordem dos registros recebidos. Assim, o consumidor consegue relacionar cada previsão à respectiva hora enviada.

### 4.3. Implementação do endpoint

O endpoint foi definido utilizando o método HTTP POST e o caminho `/predict/batch`.

```python
@app.post("/predict/batch")
def predict_batch(lote: Lote) -> PrevisaoLote:
    X = pd.DataFrame(
        [hora.model_dump() for hora in lote.horas]
    ).astype("float64")

    cnt = [
        max(0, round(float(valor)))
        for valor in estado["modelo"].predict(X)
    ]

    return PrevisaoLote(
        cnt=cnt,
        total=sum(cnt),
        model_version=estado["versao"]
    )
```

O processamento pode ser dividido em quatro etapas:

**1. Preparação dos dados**

Os objetos recebidos são convertidos em dicionários por meio de `model_dump()`. Em seguida, a lista é transformada em um DataFrame do Pandas.

**2. Conversão numérica**

O método `astype("float64")` garante que as colunas utilizadas na inferência estejam no formato numérico esperado pelo modelo.

**3. Inferência e tratamento**

O método `predict()` recebe o DataFrame completo. Cada previsão é convertida para número real, arredondada para inteiro e limitada a zero como valor mínimo:

```python
max(0, round(float(valor)))
```

Esse tratamento evita o retorno de quantidades negativas de aluguéis.

**4. Consolidação da resposta**

O total é calculado pela função `sum(cnt)`. A versão do modelo é obtida do estado da aplicação, garantindo que a resposta informe qual versão realizou a inferência.

### 4.4. Documentação automática

Como a API utiliza FastAPI e schemas Pydantic, os novos modelos e o endpoint são disponibilizados na documentação OpenAPI.

A documentação pode ser consultada pelo navegador em:

```text
http://localhost:8000/docs
```

Na interface, o endpoint `POST /predict/batch` deve aparecer com os schemas `Lote` e `PrevisaoLote`, permitindo visualizar os campos de entrada e saída e executar requisições de teste.

---

## 5. Testes automatizados

A implementação foi acompanhada de três testes específicos para verificar o funcionamento do endpoint e o comportamento das validações.

O arquivo de referência `aula02/tests/test_batch.py` foi adaptado para a pasta `tests/` do projeto.

### 5.1. Reutilização do cliente de testes

Os testes importam o cliente definido em `test_api.py`:

```python
from test_api import client
```

Esse cliente utiliza um modelo falso, que retorna o valor `123,4` para qualquer hora. Dessa forma, os testes verificam o comportamento da API sem depender do treinamento ou carregamento de um modelo real.

### 5.2. Teste do lote de um dia completo

O primeiro teste envia o conteúdo do arquivo `dia.json`, que contém 24 registros, representando as horas de um dia completo.

```python
def test_batch_dia_inteiro(client):
    r = client.post("/predict/batch", json=DIA)

    assert r.status_code == 200

    corpo = r.json()
    assert len(corpo["cnt"]) == 24
    assert corpo["total"] == sum(corpo["cnt"])
```

São verificadas três condições:

- A requisição deve retornar HTTP 200.
- A resposta deve conter exatamente 24 previsões.
- O campo `total` deve corresponder à soma dos valores da lista `cnt`.

Como o modelo falso retorna 123,4 para cada registro, após o arredondamento a previsão esperada por hora é 123. Para as 24 horas, o total esperado nesse teste é 2.952.

Esse valor é uma referência do teste automatizado com modelo falso, e não deve ser confundido com a previsão produzida pelo modelo real na imagem publicada.

### 5.3. Teste de lote vazio

O segundo teste verifica se a API rejeita uma requisição sem registros:

```python
def test_batch_vazio(client):
    r = client.post("/predict/batch", json={"horas": []})

    assert r.status_code == 422
```

A resposta HTTP 422 indica que a estrutura recebida não atende às regras de validação definidas no schema `Lote`.

### 5.4. Teste de hora inválida

O terceiro teste verifica a validação dos atributos de cada hora. Nesse cenário, um dos registros contém `hr = 25`, valor inválido para a representação de uma hora do dia.

```python
def test_batch_hora_invalida(client):
    horas = [
        *DIA["horas"][:3],
        {**DIA["horas"][3], "hr": 25}
    ]

    r = client.post("/predict/batch", json={"horas": horas})

    assert r.status_code == 422
```

O teste confirma que a validação existente no schema `Hora` continua sendo aplicada também quando os dados são enviados em lote. Portanto, não basta que a estrutura geral do lote esteja correta: cada registro também precisa atender às regras individuais.

### 5.5. Execução da suíte de testes

A suíte deve ser executada com:

```bash
pytest -q
```

De acordo com a especificação da atividade, a execução deve contemplar oito testes: cinco testes da API original e três novos testes do endpoint em lote.

| Grupo | Quantidade | Cenários |
|---|---:|---|
| Testes da API original | 5 | Comportamentos já implementados |
| Testes do endpoint em lote | 3 | Lote completo, lote vazio e hora inválida |
| **Total esperado** | **8** | **Suíte completa** |

A validação da entrega deve considerar o resultado efetivamente apresentado pelo comando `pytest -q`.

---

## 6. Dados utilizados na previsão

Para demonstrar o funcionamento do endpoint, foi disponibilizado o arquivo:

```text
desafio02/dia.json
```

O arquivo contém uma propriedade `horas`, que armazena os 24 registros horários de 15/08/2012.

Cada registro apresenta os atributos utilizados pelo modelo de previsão de demanda de bicicletas, incluindo:

| Atributo | Descrição |
|---|---|
| `season` | Estação do ano |
| `yr` | Indicador do ano |
| `mnth` | Mês |
| `hr` | Hora do dia |
| `holiday` | Indicador de feriado |
| `weekday` | Dia da semana |
| `workingday` | Indicador de dia útil |
| `weathersit` | Condição climática |
| `temp` | Temperatura normalizada |
| `atemp` | Sensação térmica normalizada |
| `hum` | Umidade normalizada |
| `windspeed` | Velocidade do vento normalizada |

A utilização de um dia completo permite validar um cenário de uso realista: o planejamento de demanda para as 24 horas seguintes.

### 6.1. Exemplo de estrutura do arquivo

```json
{
  "horas": [
    {
      "season": 3,
      "yr": 1,
      "mnth": 8,
      "hr": 0,
      "holiday": 0,
      "weekday": 3,
      "workingday": 1,
      "weathersit": 1,
      "temp": 0.7,
      "atemp": 0.6515,
      "hum": 0.61,
      "windspeed": 0.194
    }
  ]
}
```

O arquivo completo contém os 24 registros e pode ser utilizado diretamente na chamada HTTP, sem a necessidade de construir manualmente o JSON.

---

## 7. Integração contínua e entrega contínua (CI/CD)

Um dos objetivos centrais da atividade é garantir que a alteração desenvolvida não fique restrita ao ambiente local. A nova funcionalidade deve ser testada e incorporada à imagem da aplicação por meio do pipeline já configurado no projeto.

### 7.1. Integração ao código principal

A implementação deve ser incorporada à branch `main`, considerando que as etapas anteriores já foram integradas.

Antes de iniciar:

```bash
git switch main
git pull
```

Os arquivos de referência da atividade devem estar disponíveis na raiz do repositório, com o código do endpoint incorporado a `api/main.py` e os testes adicionados à pasta `tests/`.

### 7.2. Versionamento das alterações

Depois de implementar o endpoint e os testes, as alterações são adicionadas e enviadas ao GitHub:

```bash
git add api tests desafio02
git commit -m "Desafio 2: endpoint /predict/batch"
git push
```

O envio do commit para a branch monitorada aciona o pipeline de automação.

### 7.3. Execução do pipeline

O pipeline possui dois jobs principais:

| Job | Responsabilidade |
|---|---|
| `testes` | Executar a suíte automatizada e verificar a integridade da API |
| `imagem` | Construir e publicar a imagem Docker da aplicação |

O fluxo esperado é:

```mermaid
flowchart TD
    A[Commit enviado ao GitHub] --> B[GitHub Actions]
    B --> C[Job: testes]
    C -->|Sucesso| D[Job: imagem]
    C -->|Falha| E[Interrompe publicação]
    D --> F[Build da imagem Docker]
    F --> G[Publicação no GHCR]
    G --> H[Imagem atualizada disponível]
```

A publicação depende do sucesso das verificações anteriores. Dessa maneira, a imagem distribuída contém a alteração validada pelo pipeline.

### 7.4. Acompanhar a execução

A execução pode ser acompanhada na aba **Actions** do repositório:

[GitHub Actions — aula-mlops](https://github.com/deivisontakatu/aula-mlops/actions)

Para considerar a execução válida, os dois jobs devem apresentar status de sucesso:

- `testes`: concluído com sucesso.
- `imagem`: concluído com sucesso.

O endereço da execução específica do commit deve ser guardado como evidência da entrega.

---

## 8. Publicação da imagem Docker no GitHub Container Registry

Após a execução do pipeline, a imagem Docker é publicada automaticamente no GitHub Container Registry (GHCR).

O padrão de identificação da imagem é:

```text
ghcr.io/USUARIO/REPOSITORIO:TAG
```

Para o projeto de referência, o padrão é:

```text
ghcr.io/deivisontakatu/aula-mlops:TAG
```

A tag correspondente ao commit permite identificar exatamente qual versão do código foi utilizada na construção da imagem.

### 8.1. Consultar a imagem publicada

As imagens podem ser consultadas pela área **Packages** do GitHub:

[Packages — aula-mlops](https://github.com/deivisontakatu/aula-mlops/pkgs/container/aula-mlops)

O registro da imagem permite distribuir e executar a API sem realizar manualmente um novo processo de build no ambiente de implantação.

### 8.2. Diferença entre execução local e imagem publicada

É importante distinguir duas validações:

- **Execução local:** verifica o comportamento do código presente no ambiente de desenvolvimento.
- **Execução da imagem publicada:** verifica se o pipeline incorporou a implementação e se a imagem distribuída realmente disponibiliza o endpoint.

A atividade exige a segunda verificação. Portanto, testar apenas a aplicação local não é suficiente para demonstrar a conclusão do processo de entrega.

---

## 9. Execução da imagem publicada e teste do endpoint

Depois que a imagem estiver disponível no GHCR, o próximo passo é executá-la em um contêiner Docker e realizar a chamada ao endpoint.

### 9.1. Preparar a imagem

No terminal do Codespace ou em outro ambiente que possua Docker instalado e acesso ao GHCR, definir o nome da imagem:

```bash
IMAGE=ghcr.io/$(echo "$GITHUB_REPOSITORY" | tr "A-Z" "a-z")
```

Remover um contêiner anterior, caso exista:

```bash
docker rm -f bike-api
```

Baixar a versão mais recente publicada:

```bash
docker pull "$IMAGE:latest"
```

### 9.2. Executar o contêiner

Iniciar a API utilizando a configuração de ambiente:

```bash
docker run -d \
  --name bike-api \
  -p 8000:8000 \
  --env-file .env \
  "$IMAGE:latest"
```

Aguardar a inicialização:

```bash
sleep 15
```

Consultar o estado do contêiner:

```bash
docker ps
docker logs bike-api
```

A API deve estar disponível localmente pela porta 8000.

### 9.3. Enviar o arquivo de dados

Com o contêiner em execução, realizar a chamada:

```bash
curl -s -X POST localhost:8000/predict/batch \
  -H "Content-Type: application/json" \
  -d @desafio02/dia.json
```

A requisição envia as 24 horas do arquivo `dia.json` ao endpoint. A resposta deve conter os campos `cnt`, `total` e `model_version`.

### 9.4. Formato esperado da resposta

A estrutura da resposta deve seguir este formato:

```json
{
  "cnt": [
    100,
    120,
    130
  ],
  "total": 350,
  "model_version": "versao-do-modelo"
}
```

**Atenção:** os valores acima são meramente ilustrativos. A lista real deve conter 24 previsões, e o total deve ser a soma desses valores. A versão retornada deve corresponder ao modelo efetivamente carregado pela API.

A resposta produzida pelo contêiner deve ser armazenada como evidência da execução da funcionalidade na imagem publicada.

---

## 10. Análise dos resultados

A execução da atividade deve permitir responder a três questões principais:

1. A API consegue processar várias horas em uma única requisição?
2. As validações impedem o processamento de lotes ou registros inválidos?
3. A alteração foi incorporada à imagem Docker por meio do pipeline automatizado?

### 10.1. Comportamento funcional

O endpoint em lote consolida várias inferências em uma única chamada. O retorno individual de cada hora é preservado, e o campo `total` oferece uma visão agregada da demanda prevista.

Esse comportamento é útil para sistemas operacionais que precisam planejar a redistribuição de bicicletas antes do início do período de operação.

### 10.2. Confiabilidade da entrada

As validações do Pydantic e do FastAPI garantem que o lote esteja dentro dos limites definidos e que cada hora respeite as regras do schema original.

Os testes verificam tanto um cenário válido de utilização quanto dois cenários inválidos. Essa abordagem reduz a possibilidade de que entradas incorretas cheguem à etapa de inferência.

### 10.3. Reprodutibilidade e entrega

A publicação pelo GitHub Actions integra os testes e a construção da imagem em um fluxo automatizado. A imagem publicada pode ser identificada por sua tag de commit, facilitando a rastreabilidade entre o código e o artefato distribuído.

A execução do contêiner publicado encerra o ciclo de validação, pois comprova que o endpoint está disponível no artefato produzido pelo pipeline.

---

## 11. Evidências da execução

As informações abaixo devem ser mantidas com base nas evidências da execução realizada no GitHub. Os dados de referência disponíveis confirmam uma execução bem-sucedida do pipeline no repositório de implementação, mas o relatório da atividade consultada ainda não continha a resposta do endpoint nem os resultados agregados do dia.

### 11.1. Pipeline

[Execução de referência no GitHub Actions](https://github.com/deivisontakatu/aula-mlops/actions/runs/47453742684)

| Job | Resultado | Duração |
|---|---|---:|
| `testes` | Sucesso | 1 min 8 s |
| `imagem` | Sucesso | 1 min 57 s |

Essa execução de referência demonstra o pipeline concluído com sucesso. Para a comprovação da entrega atual, deve-se utilizar a execução correspondente ao commit que contém o endpoint em lote.

### 11.2. Imagem publicada

A execução de referência registrou a seguinte imagem:

```text
ghcr.io/deivisontakatu/aula-mlops:fd6ab60
```

A tag `fd6ab60` identifica o commit de referência usado na publicação. Caso outro commit tenha sido utilizado na execução final, deve-se registrar a tag correspondente a ele.

### 11.3. Resposta do endpoint

A resposta completa do comando `curl` deve ser registrada nesta seção. Ela permitirá comprovar o funcionamento do endpoint sobre os 24 registros do arquivo `dia.json`.

**Resposta obtida:**

```json
PREENCHER COM A RESPOSTA REAL DO ENDPOINT
```

### 11.4. Consolidação dos resultados

| Indicador | Resultado |
|---|---|
| Data analisada | 15/08/2012 |
| Quantidade de registros enviados | 24 horas |
| Total de aluguéis previsto | A preencher com a resposta real |
| Hora com maior previsão | A preencher com a resposta real |
| Versão do modelo (`model_version`) | A preencher com a resposta real |
| Pipeline de testes | Consultar execução do commit |
| Publicação da imagem | Consultar execução do commit |

A hora com maior previsão deve ser identificada comparando os valores de `cnt` e relacionando a posição do maior valor ao índice correspondente em `dia.json`. Como a primeira posição representa a hora 0, o índice da lista corresponde à hora do dia.

---

## 12. Comandos de referência

A sequência abaixo resume os principais comandos utilizados durante a atividade, considerando que as etapas anteriores do projeto já estejam integradas à branch `main`.

```bash
# Atualizar a branch principal
git switch main
git pull

# Conferir a estrutura do projeto
ls
ls api
ls tests

# Executar os testes automatizados
pytest -q

# Registrar a implementação
git add api tests desafio02
git commit -m "Desafio 2: endpoint /predict/batch"
git push

# Acompanhar o pipeline pelo GitHub Actions
# https://github.com/deivisontakatu/aula-mlops/actions

# Definir a imagem publicada
IMAGE=ghcr.io/$(echo "$GITHUB_REPOSITORY" | tr "A-Z" "a-z")

# Substituir o contêiner anterior
docker rm -f bike-api

# Baixar a imagem publicada
docker pull "$IMAGE:latest"

# Iniciar a API
docker run -d --name bike-api -p 8000:8000 --env-file .env "$IMAGE:latest"

# Aguardar a inicialização
sleep 15

# Consultar o endpoint em lote
curl -s -X POST localhost:8000/predict/batch \
  -H "Content-Type: application/json" \
  -d @desafio02/dia.json

# Registrar o relatório
git add desafio02
git commit -m "Desafio 2: relatório"
git push
```

---

## 13. Conclusão

A atividade evolui a API de previsão de demanda de bicicletas ao adicionar suporte à inferência em lote. A funcionalidade permite enviar os dados de várias horas em uma única requisição, receber as previsões individuais e obter o total consolidado para o período solicitado.

Do ponto de vista de engenharia, a solução reaproveita os schemas e mecanismos de inferência já existentes, estabelece limites para a quantidade de registros recebidos e mantém as validações de cada observação. Os testes automatizados cobrem o processamento de um dia completo, a rejeição de uma lista vazia e a rejeição de uma hora inválida.

A integração com o pipeline de CI/CD complementa a implementação ao automatizar a execução dos testes e a construção/publicação da imagem Docker no GHCR. A execução da imagem publicada e a chamada ao endpoint são etapas essenciais para comprovar que a mudança chegou ao artefato distribuído.

Dessa forma, o trabalho demonstra a evolução de uma API de Machine Learning para um serviço mais adequado a cenários operacionais, conectando validação de dados, inferência, testes automatizados, integração contínua e entrega de uma imagem pronta para execução.

---

## 14. Referências

- [Atividade 02 — Pós-graduação em Inteligência Artificial](https://github.com/deivisontakatu/pos-inteligencia-artificial/tree/main/8.%20MLOps%20e%20Deploy%20de%20Modelos%20em%20Produ%C3%A7%C3%A3o/Atividade/Atividade%2002)
- [Material da aula 02 — repositório aula-mlops](https://github.com/deivisontakatu/aula-mlops/tree/main/aula02)
- [Desafio 02 — repositório aula-mlops](https://github.com/deivisontakatu/aula-mlops/tree/main/desafio02)
- [Documentação do FastAPI](https://fastapi.tiangolo.com/)
- [Documentação do Pydantic](https://docs.pydantic.dev/)
- [Documentação do Docker](https://docs.docker.com/)
- [GitHub Actions](https://docs.github.com/en/actions)
- [GitHub Container Registry](https://docs.github.com/en/packages/working-with-a-github-packages-registry/working-with-the-container-registry)
