import sqlite3
from werkzeug.security import generate_password_hash

conn = sqlite3.connect('frota.db')
cursor = conn.cursor()

nome = "Admin"
email = "admin@tsw.com"
senha = generate_password_hash("admin123")

try:
    cursor.execute('''
        INSERT INTO usuarios (nome, email, senha, perfil)
        VALUES (?, ?, ?, ?)
    ''', (nome, email, senha, 'admin'))
    conn.commit()
    print("Usuário admin criado com sucesso!")
    print("Email: admin@tsw.com")
    print("Senha: admin123")
except sqlite3.IntegrityError:
    print("Usuário já existe!")

conn.close()