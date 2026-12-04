"""Desafio 2: testes do endpoint /predict/batch.

Copie este arquivo para a pasta tests/ e complete os TODO.
O modelo falso dos testes responde 123,4 para qualquer hora.

Se baseie em testes/funções já existentes em /tests/test_api.py
"""
import json

from test_api import client  # noqa: F401  (reaproveita o cliente com o modelo falso)

DIA = json.load(open("desafio02/dia.json"))  # {"horas": [...]} com as 24 horas de 15/08/2012


def test_batch_dia_inteiro(client):
    r = ... # TODO: mande o DIA para /predict/batch
    assert r.status_code == 200
    corpo = r.json()
    assert len(corpo["cnt"]) == 24
    assert corpo["total"] == sum(corpo["cnt"])


def test_batch_vazio(client):
    # TODO: uma lista de horas vazia (..., json={"horas": []}) deve ser recusada (422) ("status_code")
    ...


def test_batch_hora_invalida(client):
    horas = [*DIA["horas"][:3], {**DIA["horas"][3], "hr": 25}]
    # TODO: um lote em que uma das horas tem "hr": 25 deve ser recusado (422) ("status_code")
    ...

