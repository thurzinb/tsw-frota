import sqlite3

def conectar():
    return sqlite3.connect('frota.db')

def cadastrar_caminhao(placa, modelo, ano):
    conn = conectar()
    cursor = conn.cursor()
    
    try:
        cursor.execute('''
            INSERT INTO caminhoes (placa, modelo, ano)
            VALUES (?, ?, ?)
        ''', (placa, modelo, ano))
        
        conn.commit()
        print(f"Caminhão {placa} cadastrado com sucesso!")
    
    except sqlite3.IntegrityError:
        print(f"Erro: Placa {placa} já existe no banco!")
    
    finally:
        conn.close()

def cadastrar_motorista(nome, cnh, validade):
    conn = conectar()
    cursor = conn.cursor()
    
    try:
        cursor.execute('''
            INSERT INTO motoristas (nome, cnh, validade_cnh)
            VALUES (?, ?, ?)
        ''', (nome, cnh, validade))
        
        conn.commit()
        print(f"Motorista {nome} cadastrado com sucesso!")
    
    except sqlite3.IntegrityError:
        print(f"Erro: CNH {cnh} já existe no banco!")
    
    finally:
        conn.close()

# Testando os cadastros
cadastrar_caminhao("ABC-1234", "Volvo FH", 2020)
cadastrar_caminhao("DEF-5678", "Scania R450", 2019)
cadastrar_motorista("João Silva", "12345678900", "2026-05-10")
cadastrar_motorista("Carlos Souza", "98765432100", "2025-12-01")