# Atividade 02 — Endpoint de previsão em lote

## Objetivo

Ampliar a API de previsão de demanda de bicicletas para permitir o envio de várias horas em uma única requisição. A implementação disponibiliza o endpoint `POST /predict/batch`, que retorna as previsões individuais, a soma do lote e a versão do modelo utilizado.

## Implementação

Foi criado o schema `Lote`, responsável por receber uma lista de registros horários. A validação restringe o lote a, no mínimo, 1 e, no máximo, 168 registros, equivalente a uma semana de dados. Cada registro segue o schema `Hora`, reaproveitando as validações já existentes na API.

Também foi criado o schema `PrevisaoLote`, com três campos de resposta:

- `cnt`: previsões de aluguéis para cada hora, mantendo a ordem de entrada;
- `total`: soma das previsões do lote;
- `model_version`: versão do modelo que realizou a inferência.

No endpoint `POST /predict/batch`, os registros recebidos são convertidos em um DataFrame do Pandas, com atributos numéricos em formato `float64`. O modelo carregado na aplicação realiza a predição para todas as horas. Os valores são arredondados para inteiros e limitados a zero como mínimo, evitando previsões negativas. Ao final, a API retorna a lista de previsões, o total calculado e a versão do modelo.

## Testes automatizados

Foram adicionados três testes para validar o comportamento do endpoint:

1. **Lote de um dia completo:** envia as 24 horas do arquivo `dia.json`, verifica o código HTTP 200, confirma que foram retornadas 24 previsões e valida que o campo `total` corresponde à soma de `cnt`.
2. **Lote vazio:** envia uma lista sem registros e verifica que a API rejeita a requisição com HTTP 422.
3. **Hora inválida:** envia um lote contendo uma hora com `hr = 25`, fora do intervalo válido, e verifica a rejeição com HTTP 422.

Os testes reaproveitam o cliente e o modelo falso definidos em `test_api.py`, isolando a validação da API do comportamento de um modelo real.

## Dados utilizados

O arquivo `dia.json` contém os atributos de entrada correspondentes às 24 horas de 15/08/2012. Esse conjunto é utilizado no teste de lote completo e na chamada de demonstração ao endpoint.

## Integração e publicação

A alteração deve integrar o código da API e os testes ao fluxo de integração contínua e entrega contínua (CI/CD) já existente. Após o envio das alterações ao repositório, o pipeline executa os testes automatizados e constrói/publica a imagem Docker no GitHub Container Registry (GHCR).

A validação final consiste em executar a imagem publicada pelo pipeline e realizar uma requisição ao endpoint `/predict/batch` com o conteúdo de `dia.json`. Dessa forma, verifica-se que a funcionalidade está disponível também na imagem distribuída, e não apenas no ambiente local.

## Resultado

A atividade implementa a previsão em lote, com validação de entrada, retorno consolidado e testes para os cenários esperado e inválidos. O fluxo de publicação automatizada permite disponibilizar a alteração por meio da imagem Docker gerada pelo pipeline.

> **Observação:** os valores efetivamente retornados para o dia 15/08/2012, a versão do modelo, a identificação da imagem e os detalhes da execução do pipeline devem ser registrados a partir da execução realizada. Esses dados não foram preenchidos aqui porque não constam como evidências completas nos arquivos consultados.
