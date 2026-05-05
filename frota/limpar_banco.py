import sqlite3

conn = sqlite3.connect('frota.db')

conn.execute('DELETE FROM viagens')
conn.execute('DELETE FROM manutencoes')
conn.execute('DELETE FROM motoristas')
conn.execute('DELETE FROM caminhoes')
conn.execute('DELETE FROM sqlite_sequence')

conn.commit()
conn.close()

print('Banco limpo com sucesso!')