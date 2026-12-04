# Desafio 2: a previsão do dia inteiro

**Contexto.** A equipe de operações quer planejar a redistribuição das bicicletas na véspera. Em vez de 24
chamadas ao `/predict`, ela quer mandar as horas do dia de uma vez e receber as previsões e o total.
Sua missão: criar o endpoint `POST /predict/batch`, cobrir com testes e fazer a mudança chegar à imagem
publicada **pelo pipeline**, sem nenhum passo manual.

**Pré-requisitos:** T0–T3 concluídas, com o merge da `aula_02` na `main` (último passo da T3). O desafio é feito
na `main`: no Codespace, `git switch main` e `git pull` antes de começar.

**Antes de começar:** arraste a pasta `desafio02/` para a raiz do seu repositório no Codespace.

**O que você recebe e o que você constrói:**

| O que você recebe | O que você constrói |
|---|---|
| A API da T1, com `/health` e `/predict` | O endpoint `POST /predict/batch` e os dois schemas dele |
| `desafio02/test_batch.py`, com a estrutura dos testes | Os 3 testes |
| `desafio02/dia.json`, as 24 horas de 15/08/2012 | A chamada ao endpoint na imagem publicada |
| O pipeline da T3 | Uma execução verde, com a imagem nova no GitHub Container Registry |
| `desafio02/RELATORIO.md`, com as seções | As evidências e as duas respostas |

## Passo 1: o endpoint

Em `api/main.py`, acrescente os schemas logo depois da classe `Previsao` e o endpoint no fim do arquivo.
Complete os `TODO`.

```python
class Lote(BaseModel):
    # TODO: a lista precisa ter de 1 a 168 horas (uma semana): use min_length e max_length no Field
    horas: list[Hora] = Field(..., description="de 1 a 168 horas (uma semana)")


class PrevisaoLote(BaseModel):
    cnt: list[int] = Field(description="aluguéis previstos, na ordem das horas enviadas")
    total: int = Field(description="soma das previsões")
    model_version: str = Field(description="versão do modelo que respondeu")
```

```python
@app.post("/predict/batch")
def predict_batch(lote: Lote) -> PrevisaoLote:
    X = pd.DataFrame([hora.model_dump() for hora in lote.horas]).astype("float64")
    cnt = [max(0, round(float(valor))) for valor in estado["modelo"].predict(X)]
    return PrevisaoLote(cnt=cnt, total=sum(cnt), model_version=estado["versao"])
```

Confira no `/docs`: o endpoint novo aparece com os schemas `Lote` e `PrevisaoLote`.

## Passo 2: os testes

Copie `desafio02/test_batch.py` para a pasta `tests/` e complete os 3 `TODO`. Depois:

```bash
pytest -q        # 8 testes: os 5 da T1 e os 3 novos
```

## Passo 3: publicar pelo pipeline

```bash
git add api tests desafio02
git commit -m "Desafio 2: endpoint /predict/batch"
git push
```

Acompanhe na aba **Actions**: os jobs `testes` e `imagem` precisam ficar verdes. Guarde o endereço dessa
execução para o relatório.

## Passo 4: usar a imagem publicada

Rode a imagem que o pipeline publicou (os comandos do passo 2 da Parte 2 da T3) e chame o endpoint novo:

```bash
docker rm -f bike-api
IMAGE=ghcr.io/$(echo "$GITHUB_REPOSITORY" | tr "A-Z" "a-z")
docker pull "$IMAGE:latest"
docker run -d --name bike-api -p 8000:8000 --env-file .env "$IMAGE:latest"
sleep 15
curl -s -X POST localhost:8000/predict/batch -H "Content-Type: application/json" -d @desafio02/dia.json
```

## Passo 5: relatório

Preencha `desafio02/RELATORIO.md`. As instruções estão em cada seção.

## Passo 6: entrega

```bash
git add desafio02
git commit -m "Desafio 2: relatório"
git push
```

Envie o link do repositório no Canvas.
