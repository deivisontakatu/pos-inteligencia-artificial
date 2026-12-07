# Encontro III · Monitoramento de modelos

Os notebooks desta aula rodam no **Google Colab**. Não é preciso Codespace, DagsHub nem MLflow.

## Como abrir

1. Acesse [colab.research.google.com](https://colab.research.google.com).
2. **Arquivo → Fazer upload de notebook** e escolha o notebook da tarefa.
3. Rode a primeira célula de código (**0. Preparação**). Ela baixa os dados do UCI e treina o modelo de 2011.

Cada notebook roda sozinho: a célula de preparação é a mesma em todos.

## Tarefas

| Notebook | Assunto |
|---|---|
| `t1_performance.ipynb` | resíduo, RMSE, MAE, viés e a regra de alerta, mês a mês em 2012 |
| `t2_drift_visual.ipynb` | histograma, ECDF e a maior distância entre as curvas |
| `t3_testes_ks_ad.ipynb` | p-valor, testes KS e Anderson-Darling, data drift × concept drift |
| `t4_gatilhos.ipynb` | gatilhos de retreino comparados ao longo de 2012 |

As tarefas têm três partes: **Parte 1 · juntos**, **Parte 2 · sozinhos** (complete os `TODO`) e **Parte 3**, que mostra como o que foi feito entra no projeto da disciplina (API, scripts e GitHub Actions).

## Dados

Fanaee-T, H. & Gama, J. (2013). *Bike Sharing Dataset*. UCI Machine Learning Repository. Licença CC BY 4.0.
Se o UCI estiver fora do ar, a célula de preparação usa uma cópia do mesmo arquivo no GitHub.
