"""
FARMTECH SOLUTIONS — FASE 2
Banco de Dados Estruturado (MER/DER) — Usando SQLite como substituto portável do Oracle

Estrutura do banco:
  - TALHOES:     cadastro dos talhões da fazenda
  - LEITURAS:    dados coletados pelos sensores IoT (Fase 3)
  - ALERTAS:     log de alertas disparados pelo sistema
  - CULTURAS:    tabela de referência das culturas suportadas

CRUD completo implementado para cada tabela.
"""

import sqlite3
import os
from datetime import datetime
from typing import Optional

# ─────────────────────────────────────────────────────────
#  CONFIGURAÇÃO DO BANCO
# ─────────────────────────────────────────────────────────
DB_PATH = os.path.join("src", "dados", "farmtech.db")


def get_connection() -> sqlite3.Connection:
    """Retorna uma conexão com o banco SQLite."""
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row   # resultados como dicionário
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


# ─────────────────────────────────────────────────────────
#  CRIAÇÃO DAS TABELAS (DDL)
# ─────────────────────────────────────────────────────────
DDL = """
CREATE TABLE IF NOT EXISTS CULTURAS (
    ID_CULTURA      INTEGER PRIMARY KEY AUTOINCREMENT,
    NOME            TEXT    NOT NULL UNIQUE,
    PH_IDEAL_MIN    REAL    NOT NULL,
    PH_IDEAL_MAX    REAL    NOT NULL,
    UMIDADE_MIN_PCT REAL    NOT NULL,
    UMIDADE_MAX_PCT REAL    NOT NULL
);

CREATE TABLE IF NOT EXISTS TALHOES (
    ID_TALHAO   INTEGER PRIMARY KEY AUTOINCREMENT,
    NOME        TEXT    NOT NULL,
    AREA_M2     REAL    NOT NULL,
    ID_CULTURA  INTEGER NOT NULL,
    CRIADO_EM   TEXT    DEFAULT (datetime('now','localtime')),
    FOREIGN KEY (ID_CULTURA) REFERENCES CULTURAS(ID_CULTURA)
);

CREATE TABLE IF NOT EXISTS LEITURAS (
    ID_LEITURA      INTEGER PRIMARY KEY AUTOINCREMENT,
    ID_TALHAO       INTEGER NOT NULL,
    DATA_HORA       TEXT    DEFAULT (datetime('now','localtime')),
    UMIDADE_SOLO    REAL    NOT NULL,
    PH_CALCULADO    REAL    NOT NULL,
    NUTRIENTE_N     TEXT    CHECK(NUTRIENTE_N IN ('OK','DEFICIENTE')) DEFAULT 'OK',
    NUTRIENTE_P     TEXT    CHECK(NUTRIENTE_P IN ('OK','DEFICIENTE')) DEFAULT 'OK',
    NUTRIENTE_K     TEXT    CHECK(NUTRIENTE_K IN ('OK','DEFICIENTE')) DEFAULT 'OK',
    STATUS_BOMBA    TEXT    CHECK(STATUS_BOMBA IN ('LIGADA','DESLIGADA')) DEFAULT 'DESLIGADA',
    FOREIGN KEY (ID_TALHAO) REFERENCES TALHOES(ID_TALHAO)
);

CREATE TABLE IF NOT EXISTS ALERTAS (
    ID_ALERTA   INTEGER PRIMARY KEY AUTOINCREMENT,
    ID_LEITURA  INTEGER,
    TIPO        TEXT    NOT NULL,
    MENSAGEM    TEXT    NOT NULL,
    DATA_HORA   TEXT    DEFAULT (datetime('now','localtime')),
    ENVIADO     INTEGER DEFAULT 0,
    FOREIGN KEY (ID_LEITURA) REFERENCES LEITURAS(ID_LEITURA)
);
"""


def inicializar_banco() -> None:
    """Cria as tabelas e insere dados de seed se o banco estiver vazio."""
    conn = get_connection()
    with conn:
        conn.executescript(DDL)

    # Seed de culturas
    culturas_seed = [
        ("Tomate", 5.5, 6.8, 60.0, 80.0),
        ("Milho",  5.8, 7.0, 55.0, 75.0),
        ("Soja",   6.0, 7.0, 60.0, 80.0),
    ]
    with conn:
        for c in culturas_seed:
            conn.execute(
                "INSERT OR IGNORE INTO CULTURAS(NOME,PH_IDEAL_MIN,PH_IDEAL_MAX,UMIDADE_MIN_PCT,UMIDADE_MAX_PCT) VALUES (?,?,?,?,?)",
                c,
            )
    conn.close()
    print(f"✅ Banco de dados inicializado em: {DB_PATH}")


# ─────────────────────────────────────────────────────────
#  CRUD — TALHOES
# ─────────────────────────────────────────────────────────

def criar_talhao(nome: str, area_m2: float, id_cultura: int = 1) -> int:
    conn = get_connection()
    with conn:
        cur = conn.execute(
            "INSERT INTO TALHOES(NOME,AREA_M2,ID_CULTURA) VALUES (?,?,?)",
            (nome, area_m2, id_cultura),
        )
    conn.close()
    print(f"✅ Talhão '{nome}' criado com ID={cur.lastrowid}")
    return cur.lastrowid


def listar_talhoes() -> list:
    conn = get_connection()
    rows = conn.execute("""
        SELECT T.ID_TALHAO, T.NOME, T.AREA_M2, C.NOME AS CULTURA, T.CRIADO_EM
        FROM TALHOES T JOIN CULTURAS C ON T.ID_CULTURA = C.ID_CULTURA
    """).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def atualizar_talhao(id_talhao: int, nome: str = None, area_m2: float = None) -> None:
    conn = get_connection()
    with conn:
        if nome:
            conn.execute("UPDATE TALHOES SET NOME=? WHERE ID_TALHAO=?", (nome, id_talhao))
        if area_m2:
            conn.execute("UPDATE TALHOES SET AREA_M2=? WHERE ID_TALHAO=?", (area_m2, id_talhao))
    conn.close()
    print(f"✅ Talhão ID={id_talhao} atualizado.")


def deletar_talhao(id_talhao: int) -> None:
    conn = get_connection()
    with conn:
        conn.execute("DELETE FROM TALHOES WHERE ID_TALHAO=?", (id_talhao,))
    conn.close()
    print(f"🗑️ Talhão ID={id_talhao} removido.")


# ─────────────────────────────────────────────────────────
#  CRUD — LEITURAS
# ─────────────────────────────────────────────────────────

def inserir_leitura(
    id_talhao: int,
    umidade: float,
    ph: float,
    nutriente_n: str = "OK",
    nutriente_p: str = "OK",
    nutriente_k: str = "OK",
    status_bomba: str = "DESLIGADA",
) -> int:
    conn = get_connection()
    with conn:
        cur = conn.execute(
            """INSERT INTO LEITURAS
               (ID_TALHAO, UMIDADE_SOLO, PH_CALCULADO,
                NUTRIENTE_N, NUTRIENTE_P, NUTRIENTE_K, STATUS_BOMBA)
               VALUES (?,?,?,?,?,?,?)""",
            (id_talhao, umidade, ph,
             nutriente_n, nutriente_p, nutriente_k, status_bomba),
        )
    conn.close()
    return cur.lastrowid


def buscar_ultimas_leituras(id_talhao: int, limite: int = 10) -> list:
    conn = get_connection()
    rows = conn.execute(
        """SELECT * FROM LEITURAS WHERE ID_TALHAO=?
           ORDER BY DATA_HORA DESC LIMIT ?""",
        (id_talhao, limite),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def buscar_todas_leituras() -> list:
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM LEITURAS ORDER BY DATA_HORA DESC"
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


# ─────────────────────────────────────────────────────────
#  CRUD — ALERTAS
# ─────────────────────────────────────────────────────────

def registrar_alerta(tipo: str, mensagem: str, id_leitura: Optional[int] = None) -> int:
    conn = get_connection()
    with conn:
        cur = conn.execute(
            "INSERT INTO ALERTAS(ID_LEITURA,TIPO,MENSAGEM) VALUES (?,?,?)",
            (id_leitura, tipo, mensagem),
        )
    conn.close()
    return cur.lastrowid


def listar_alertas(enviado: int = None) -> list:
    conn = get_connection()
    query = "SELECT * FROM ALERTAS"
    params = []
    if enviado is not None:
        query += " WHERE ENVIADO=?"
        params.append(enviado)
    query += " ORDER BY DATA_HORA DESC"
    rows = conn.execute(query, params).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def marcar_alerta_enviado(id_alerta: int) -> None:
    conn = get_connection()
    with conn:
        conn.execute("UPDATE ALERTAS SET ENVIADO=1 WHERE ID_ALERTA=?", (id_alerta,))
    conn.close()


# ─────────────────────────────────────────────────────────
#  EXECUÇÃO STANDALONE
# ─────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("\n🚀 Iniciando Fase 2 — Banco de Dados Estruturado...")
    inicializar_banco()

    # CREATE
    id_t = criar_talhao("Talhão Norte - Tomate", 1500.0, id_cultura=1)
    criar_talhao("Talhão Sul - Milho", 2200.0, id_cultura=2)

    # READ
    print("\n📋 Talhões cadastrados:")
    for t in listar_talhoes():
        print(f"  [{t['ID_TALHAO']}] {t['NOME']} — {t['AREA_M2']} m² — {t['CULTURA']}")

    # INSERT leitura de teste
    id_l = inserir_leitura(id_t, umidade=58.0, ph=6.1, status_bomba="LIGADA")
    inserir_leitura(id_t, umidade=72.0, ph=6.3)

    print("\n📊 Últimas leituras do Talhão Norte:")
    for l in buscar_ultimas_leituras(id_t):
        print(f"  [{l['ID_LEITURA']}] {l['DATA_HORA']} | U={l['UMIDADE_SOLO']}% pH={l['PH_CALCULADO']} Bomba={l['STATUS_BOMBA']}")

    # ALERTA
    registrar_alerta("UMIDADE_BAIXA", "Umidade abaixo de 60% no Talhão Norte!", id_leitura=id_l)

    print("\n🚨 Alertas registrados:")
    for a in listar_alertas():
        print(f"  [{a['ID_ALERTA']}] {a['TIPO']} — {a['MENSAGEM']}")

    print("\n✅ Fase 2 concluída com sucesso!")
