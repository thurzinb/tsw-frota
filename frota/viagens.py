import sqlite3
from datetime import datetime

def conectar():
    return sqlite3.connect('frota.db')

def registrar_saida(caminhao_id, motorista_id, destino):
    conn = conectar()
    cursor = conn.cursor()

    # Verifica se o caminhão está disponível
    cursor.execute('SELECT status FROM caminhoes WHERE id = ?', (caminhao_id,))
    caminhao = cursor.fetchone()

    if not caminhao:
        print("Erro: Caminhão não encontrado!")
        conn.close()
        return

    if caminhao[0] != 'disponivel':
        print("Erro: Caminhão já está em viagem!")
        conn.close()
        return

    # Registra a saída
    agora = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    cursor.execute('''
        INSERT INTO viagens (caminhao_id, motorista_id, destino, saida)
        VALUES (?, ?, ?, ?)
    ''', (caminhao_id, motorista_id, destino, agora))

    # Atualiza status do caminhão
    cursor.execute('''
        UPDATE caminhoes SET status = 'em viagem' WHERE id = ?
    ''', (caminhao_id,))

    conn.commit()
    conn.close()
    print(f"Saída registrada com sucesso! Destino: {destino} | Horário: {agora}")

def registrar_chegada(viagem_id, km_rodado):
    conn = conectar()
    cursor = conn.cursor()

    # Busca a viagem
    cursor.execute('SELECT caminhao_id FROM viagens WHERE id = ?', (viagem_id,))
    viagem = cursor.fetchone()

    if not viagem:
        print("Erro: Viagem não encontrada!")
        conn.close()
        return

    # Registra a chegada
    agora = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    cursor.execute('''
        UPDATE viagens SET chegada = ?, km_rodado = ? WHERE id = ?
    ''', (agora, km_rodado, viagem_id))

    # Atualiza status do caminhão para disponível
    cursor.execute('''
        UPDATE caminhoes SET status = 'disponivel' WHERE id = ?
    ''', (viagem[0],))

    conn.commit()
    conn.close()
    print(f"Chegada registrada! KM rodado: {km_rodado} | Horário: {agora}")

def listar_viagens():
    conn = conectar()
    cursor = conn.cursor()

    cursor.execute('''
        SELECT v.id, c.placa, m.nome, v.destino, v.saida, v.chegada, v.km_rodado
        FROM viagens v
        JOIN caminhoes c ON v.caminhao_id = c.id
        JOIN motoristas m ON v.motorista_id = m.id
    ''')

    viagens = cursor.fetchall()

    print("\n===== VIAGENS REGISTRADAS =====")
    if viagens:
        for v in viagens:
            chegada = v[5] if v[5] else "Em andamento"
            km = v[6] if v[6] else "-"
            print(f"ID: {v[0]} | Placa: {v[1]} | Motorista: {v[2]} | Destino: {v[3]} | Saída: {v[4]} | Chegada: {chegada} | KM: {km}")
    else:
        print("Nenhuma viagem registrada.")

    conn.close()

# Testando
registrar_saida(1, 1, "São Paulo - SP")
listar_viagens()
registrar_chegada(1, 350.5)
listar_viagens()