import sqlite3

def conectar():
    return sqlite3.connect('frota.db')

def listar_caminhoes():
    conn = conectar()
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM caminhoes')
    caminhoes = cursor.fetchall()
    
    print("\n===== CAMINHÕES CADASTRADOS =====")
    if caminhoes:
        for c in caminhoes:
            print(f"ID: {c[0]} | Placa: {c[1]} | Modelo: {c[2]} | Ano: {c[3]} | Status: {c[4]}")
    else:
        print("Nenhum caminhão cadastrado.")
    
    conn.close()

def listar_motoristas():
    conn = conectar()
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM motoristas')
    motoristas = cursor.fetchall()
    
    print("\n===== MOTORISTAS CADASTRADOS =====")
    if motoristas:
        for m in motoristas:
            print(f"ID: {m[0]} | Nome: {m[1]} | CNH: {m[2]} | Validade: {m[3]}")
    else:
        print("Nenhum motorista cadastrado.")
    
    conn.close()

listar_caminhoes()
listar_motoristas()