import sqlite3

conn = sqlite3.connect('frota.db')
cursor = conn.cursor()

# Tabela de caminhões
cursor.execute('''
    CREATE TABLE IF NOT EXISTS caminhoes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        placa TEXT NOT NULL UNIQUE,
        modelo TEXT NOT NULL,
        ano INTEGER,
        status TEXT DEFAULT 'disponivel'
    )
''')

# Tabela de motoristas
cursor.execute('''
    CREATE TABLE IF NOT EXISTS motoristas (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nome TEXT NOT NULL,
        cnh TEXT NOT NULL UNIQUE,
        validade_cnh TEXT NOT NULL
    )
''')

# Tabela de viagens
cursor.execute('''
    CREATE TABLE IF NOT EXISTS viagens (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        caminhao_id INTEGER NOT NULL,
        motorista_id INTEGER NOT NULL,
        destino TEXT NOT NULL,
        saida TEXT NOT NULL,
        chegada TEXT,
        km_rodado REAL,
        FOREIGN KEY (caminhao_id) REFERENCES caminhoes(id),
        FOREIGN KEY (motorista_id) REFERENCES motoristas(id)
    )
''')

# Tabela de usuários (NOVA!)
cursor.execute('''
    CREATE TABLE IF NOT EXISTS usuarios (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nome TEXT NOT NULL,
        email TEXT NOT NULL UNIQUE,
        senha TEXT NOT NULL,
        perfil TEXT DEFAULT 'admin'
    )
''')

# Tabela de manutenções (NOVA!)
cursor.execute('''
    CREATE TABLE IF NOT EXISTS manutencoes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        caminhao_id INTEGER NOT NULL,
        tipo TEXT NOT NULL,
        descricao TEXT,
        km_realizado REAL,
        km_proximo REAL,
        data TEXT NOT NULL,
        responsavel TEXT,
        FOREIGN KEY (caminhao_id) REFERENCES caminhoes(id)
    )
''')

conn.commit()
conn.close()

print("Banco de dados atualizado com sucesso!")