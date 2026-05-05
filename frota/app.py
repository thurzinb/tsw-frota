from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3
from datetime import datetime
from werkzeug.security import check_password_hash
from functools import wraps

app = Flask(__name__)
app.secret_key = 'tsw_chave_secreta_2024'

def conectar():
    return sqlite3.connect('frota.db')

def verificar_alertas():
    conn = conectar()
    cursor = conn.cursor()
    alertas = []
    hoje = datetime.now().strftime('%Y-%m-%d')
    hoje_dt = datetime.now()

    # CNH vencida
    cursor.execute('''
        SELECT nome, validade_cnh FROM motoristas
        WHERE validade_cnh < ?
    ''', (hoje,))
    for m in cursor.fetchall():
        alertas.append({
            'tipo': 'danger',
            'icone': '🚫',
            'mensagem': f'CNH de {m[0]} está VENCIDA desde {m[1]}'
        })

    # CNH vencendo em 30 dias
    cursor.execute('SELECT nome, validade_cnh FROM motoristas')
    for m in cursor.fetchall():
        validade = datetime.strptime(m[1], '%Y-%m-%d')
        dias = (validade - hoje_dt).days
        if 0 <= dias <= 30:
            alertas.append({
                'tipo': 'warning',
                'icone': '⚠️',
                'mensagem': f'CNH de {m[0]} vence em {dias} dias ({m[1]})'
            })

    # Caminhão em viagem há mais de 24h
    cursor.execute('''
        SELECT c.placa, c.modelo, v.destino, v.saida
        FROM viagens v
        JOIN caminhoes c ON v.caminhao_id = c.id
        WHERE v.chegada IS NULL
    ''')
    for v in cursor.fetchall():
        saida_dt = datetime.strptime(v[3], '%Y-%m-%d %H:%M:%S')
        horas = (hoje_dt - saida_dt).total_seconds() / 3600
        if horas > 24:
            alertas.append({
                'tipo': 'warning',
                'icone': '🚛',
                'mensagem': f'Caminhão {v[0]} ({v[1]}) está em viagem para {v[2]} há mais de {int(horas)}h!'
            })

    conn.close()
    return alertas

# Decorator para exigir login de admin
def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'usuario_id' not in session:
            flash('Faça login para acessar essa página.', 'erro')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        senha = request.form['senha']

        conn = conectar()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM usuarios WHERE email = ?', (email,))
        usuario = cursor.fetchone()
        conn.close()

        if usuario and check_password_hash(usuario[3], senha):
            session['usuario_id'] = usuario[0]
            session['usuario_nome'] = usuario[1]
            session['usuario_perfil'] = usuario[4]
            return redirect(url_for('index'))
        else:
            flash('Email ou senha incorretos.', 'erro')

    return render_template('login.html')

@app.route('/visualizador')
def visualizador():
    session['visualizador'] = True
    return redirect(url_for('index'))

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/')
def index():
    if 'usuario_id' not in session and 'visualizador' not in session:
        return redirect(url_for('login'))

    conn = conectar()
    cursor = conn.cursor()

    cursor.execute('SELECT COUNT(*) FROM caminhoes')
    total_caminhoes = cursor.fetchone()[0]

    cursor.execute('SELECT COUNT(*) FROM motoristas')
    total_motoristas = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM caminhoes WHERE status = 'em viagem'")
    em_viagem = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM viagens WHERE chegada IS NULL")
    viagens_ativas = cursor.fetchone()[0]

    conn.close()

    alertas = verificar_alertas()

    return render_template('index.html',
        total_caminhoes=total_caminhoes,
        total_motoristas=total_motoristas,
        em_viagem=em_viagem,
        viagens_ativas=viagens_ativas,
        alertas=alertas
    )
@app.route('/caminhoes')
def caminhoes():
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM caminhoes')
    caminhoes = cursor.fetchall()
    conn.close()
    return render_template('caminhoes.html', caminhoes=caminhoes)

@app.route('/motoristas')
def motoristas():
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM motoristas')
    motoristas = cursor.fetchall()
    conn.close()
    now = datetime.now().strftime('%Y-%m-%d')
    return render_template('motoristas.html', motoristas=motoristas, now=now)

@app.route('/viagens')
def viagens():
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT v.id, c.placa, m.nome, v.destino, v.saida, v.chegada, v.km_rodado
        FROM viagens v
        JOIN caminhoes c ON v.caminhao_id = c.id
        JOIN motoristas m ON v.motorista_id = m.id
        ORDER BY v.id DESC
    ''')
    viagens = cursor.fetchall()
    cursor.execute("SELECT * FROM caminhoes WHERE status = 'disponivel'")
    caminhoes = cursor.fetchall()

    # Apenas motoristas sem viagem ativa e com CNH válida
    hoje = datetime.now().strftime('%Y-%m-%d')
    cursor.execute('''
        SELECT * FROM motoristas
        WHERE validade_cnh >= ?
        AND id NOT IN (
            SELECT motorista_id FROM viagens WHERE chegada IS NULL
        )
    ''', (hoje,))
    motoristas = cursor.fetchall()
    conn.close()
    return render_template('viagens.html', viagens=viagens, caminhoes=caminhoes, motoristas=motoristas)

@app.route('/cadastrar_caminhao', methods=['POST'])
@login_required
def cadastrar_caminhao():
    placa = request.form['placa']
    modelo = request.form['modelo']
    ano = request.form['ano']

    conn = conectar()
    cursor = conn.cursor()
    try:
        cursor.execute('INSERT INTO caminhoes (placa, modelo, ano) VALUES (?, ?, ?)', (placa, modelo, ano))
        conn.commit()
    except:
        pass
    conn.close()
    return redirect(url_for('caminhoes'))

@app.route('/cadastrar_motorista', methods=['POST'])
@login_required
def cadastrar_motorista():
    nome = request.form['nome']
    cnh = request.form['cnh']
    validade = request.form['validade']

    conn = conectar()
    cursor = conn.cursor()
    try:
        cursor.execute('INSERT INTO motoristas (nome, cnh, validade_cnh) VALUES (?, ?, ?)', (nome, cnh, validade))
        conn.commit()
    except:
        pass
    conn.close()
    return redirect(url_for('motoristas'))

@app.route('/registrar_saida', methods=['POST'])
@login_required
def registrar_saida():
    caminhao_id = request.form['caminhao_id']
    motorista_id = request.form['motorista_id']
    destino = request.form['destino']
    agora = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    hoje = datetime.now().strftime('%Y-%m-%d')

    conn = conectar()
    cursor = conn.cursor()

    # Verifica se motorista já está em viagem
    cursor.execute('''
        SELECT id FROM viagens
        WHERE motorista_id = ? AND chegada IS NULL
    ''', (motorista_id,))
    if cursor.fetchone():
        conn.close()
        flash('Erro: Motorista já está em uma viagem em andamento!', 'erro')
        return redirect(url_for('viagens'))

    # Verifica se CNH está vencida
    cursor.execute('SELECT validade_cnh, nome FROM motoristas WHERE id = ?', (motorista_id,))
    motorista = cursor.fetchone()
    if motorista and motorista[0] < hoje:
        conn.close()
        flash(f'Erro: CNH do motorista {motorista[1]} está vencida! Não é possível iniciar a viagem.', 'erro')
        return redirect(url_for('viagens'))

    cursor.execute('INSERT INTO viagens (caminhao_id, motorista_id, destino, saida) VALUES (?, ?, ?, ?)',
                   (caminhao_id, motorista_id, destino, agora))
    cursor.execute("UPDATE caminhoes SET status = 'em viagem' WHERE id = ?", (caminhao_id,))
    conn.commit()
    conn.close()
    return redirect(url_for('viagens'))

@app.route('/registrar_chegada/<int:viagem_id>', methods=['POST'])
@login_required
def registrar_chegada(viagem_id):
    km = request.form['km_rodado']
    agora = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    conn = conectar()
    cursor = conn.cursor()
    cursor.execute('SELECT caminhao_id FROM viagens WHERE id = ?', (viagem_id,))
    viagem = cursor.fetchone()
    cursor.execute('UPDATE viagens SET chegada = ?, km_rodado = ? WHERE id = ?', (agora, km, viagem_id))
    cursor.execute("UPDATE caminhoes SET status = 'disponivel' WHERE id = ?", (viagem[0],))
    conn.commit()
    conn.close()
    return redirect(url_for('viagens'))

@app.route('/motorista', methods=['GET', 'POST'])
def motorista_portal():
    motorista = None
    viagem_ativa = None
    caminhoes = []
    now = datetime.now().strftime('%Y-%m-%d')

    if 'motorista_cnh' in session:
        conn = conectar()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM motoristas WHERE cnh = ?', (session['motorista_cnh'],))
        motorista = cursor.fetchone()

        if motorista:
            cursor.execute('''
                SELECT v.id, c.placa, c.modelo, v.destino, v.saida
                FROM viagens v
                JOIN caminhoes c ON v.caminhao_id = c.id
                WHERE v.motorista_id = ? AND v.chegada IS NULL
            ''', (motorista[0],))
            viagem_ativa = cursor.fetchone()

            cursor.execute("SELECT * FROM caminhoes WHERE status = 'disponivel'")
            caminhoes = cursor.fetchall()

        conn.close()

    if request.method == 'POST':
        cnh = request.form['cnh']
        conn = conectar()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM motoristas WHERE cnh = ?', (cnh,))
        motorista = cursor.fetchone()
        conn.close()

        if not motorista:
            flash('CNH não encontrada. Verifique o número ou contate o gestor.', 'erro')
            return redirect(url_for('motorista_portal'))

        session['motorista_cnh'] = cnh
        return redirect(url_for('motorista_portal'))

    return render_template('motorista_portal.html',
        motorista=motorista,
        viagem_ativa=viagem_ativa,
        caminhoes=caminhoes,
        now=now
    )

@app.route('/motorista/saida', methods=['POST'])
def motorista_saida():
    if 'motorista_cnh' not in session:
        return redirect(url_for('motorista_portal'))

    motorista_id = request.form['motorista_id']
    caminhao_id = request.form['caminhao_id']
    destino = request.form['destino']
    agora = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    hoje = datetime.now().strftime('%Y-%m-%d')

    conn = conectar()
    cursor = conn.cursor()

    # Verifica se motorista já está em viagem
    cursor.execute('''
        SELECT id FROM viagens
        WHERE motorista_id = ? AND chegada IS NULL
    ''', (motorista_id,))
    if cursor.fetchone():
        conn.close()
        flash('Você já está em uma viagem em andamento!', 'erro')
        return redirect(url_for('motorista_portal'))

    # Verifica CNH vencida
    cursor.execute('SELECT validade_cnh FROM motoristas WHERE id = ?', (motorista_id,))
    motorista = cursor.fetchone()
    if motorista and motorista[0] < hoje:
        conn.close()
        flash('Sua CNH está vencida! Não é possível iniciar uma viagem.', 'erro')
        return redirect(url_for('motorista_portal'))

    cursor.execute('INSERT INTO viagens (caminhao_id, motorista_id, destino, saida) VALUES (?, ?, ?, ?)',
                   (caminhao_id, motorista_id, destino, agora))
    cursor.execute("UPDATE caminhoes SET status = 'em viagem' WHERE id = ?", (caminhao_id,))
    conn.commit()
    conn.close()

    flash('Saída registrada com sucesso! Boa viagem! 🚛', 'sucesso')
    return redirect(url_for('motorista_portal'))

@app.route('/motorista/chegada/<int:viagem_id>', methods=['POST'])
def motorista_chegada(viagem_id):
    if 'motorista_cnh' not in session:
        return redirect(url_for('motorista_portal'))

    km = request.form['km_rodado']
    agora = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    conn = conectar()
    cursor = conn.cursor()
    cursor.execute('SELECT caminhao_id FROM viagens WHERE id = ?', (viagem_id,))
    viagem = cursor.fetchone()
    cursor.execute('UPDATE viagens SET chegada = ?, km_rodado = ? WHERE id = ?', (agora, km, viagem_id))
    cursor.execute("UPDATE caminhoes SET status = 'disponivel' WHERE id = ?", (viagem[0],))
    conn.commit()
    conn.close()

    flash('Chegada registrada com sucesso! Bem vindo de volta! ✅', 'sucesso')
    return redirect(url_for('motorista_portal'))

@app.route('/motorista/sair', methods=['POST'])
def motorista_sair():
    session.pop('motorista_cnh', None)
    return redirect(url_for('motorista_portal'))

@app.route('/relatorios')
def relatorios():
    conn = conectar()
    cursor = conn.cursor()

    # Totais gerais
    cursor.execute('SELECT COUNT(*) FROM viagens')
    total_viagens = cursor.fetchone()[0]

    cursor.execute('SELECT COALESCE(SUM(km_rodado), 0) FROM viagens')
    km_total = round(cursor.fetchone()[0], 1)

    cursor.execute('SELECT COUNT(*) FROM viagens WHERE chegada IS NOT NULL')
    viagens_concluidas = cursor.fetchone()[0]

    km_media = round(km_total / viagens_concluidas, 1) if viagens_concluidas > 0 else 0

    # KM por motorista
    cursor.execute('''
        SELECT m.nome, COALESCE(SUM(v.km_rodado), 0)
        FROM motoristas m
        LEFT JOIN viagens v ON m.id = v.motorista_id
        GROUP BY m.id, m.nome
        ORDER BY SUM(v.km_rodado) DESC
    ''')
    motoristas_data = cursor.fetchall()
    motoristas_labels = [r[0].split()[0] for r in motoristas_data]
    motoristas_km = [round(r[1], 1) for r in motoristas_data]

    # KM por caminhão
    cursor.execute('''
        SELECT c.placa, COALESCE(SUM(v.km_rodado), 0)
        FROM caminhoes c
        LEFT JOIN viagens v ON c.id = v.caminhao_id
        GROUP BY c.id, c.placa
        ORDER BY SUM(v.km_rodado) DESC
    ''')
    caminhoes_data = cursor.fetchall()
    caminhoes_labels = [r[0] for r in caminhoes_data]
    caminhoes_km = [round(r[1], 1) for r in caminhoes_data]

    # Destinos mais frequentes
    cursor.execute('''
        SELECT destino, COUNT(*) as total
        FROM viagens
        GROUP BY destino
        ORDER BY total DESC
        LIMIT 6
    ''')
    destinos_data = cursor.fetchall()
    destinos_labels = [r[0] for r in destinos_data]
    destinos_count = [r[1] for r in destinos_data]

    conn.close()

    return render_template('relatorios.html',
        total_viagens=total_viagens,
        km_total=km_total,
        km_media=km_media,
        viagens_concluidas=viagens_concluidas,
        motoristas_labels=motoristas_labels,
        motoristas_km=motoristas_km,
        caminhoes_labels=caminhoes_labels,
        caminhoes_km=caminhoes_km,
        destinos_labels=destinos_labels,
        destinos_count=destinos_count
    )
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.units import cm
from flask import make_response
import io

@app.route('/exportar_pdf')
@login_required
def exportar_pdf():
    conn = conectar()
    cursor = conn.cursor()

    cursor.execute('''
        SELECT v.id, c.placa, c.modelo, m.nome, v.destino, v.saida, v.chegada, v.km_rodado
        FROM viagens v
        JOIN caminhoes c ON v.caminhao_id = c.id
        JOIN motoristas m ON v.motorista_id = m.id
        ORDER BY v.id DESC
    ''')
    viagens = cursor.fetchall()

    cursor.execute('SELECT COUNT(*) FROM viagens')
    total_viagens = cursor.fetchone()[0]

    cursor.execute('SELECT COALESCE(SUM(km_rodado), 0) FROM viagens')
    km_total = round(cursor.fetchone()[0], 1)

    cursor.execute('SELECT COUNT(*) FROM caminhoes')
    total_caminhoes = cursor.fetchone()[0]

    cursor.execute('SELECT COUNT(*) FROM motoristas')
    total_motoristas = cursor.fetchone()[0]

    conn.close()

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4,
                            rightMargin=2*cm, leftMargin=2*cm,
                            topMargin=2*cm, bottomMargin=2*cm)

    elements = []
    styles = getSampleStyleSheet()

    # Título
    title_style = ParagraphStyle('title',
        fontSize=22, fontName='Helvetica-Bold',
        textColor=colors.HexColor('#2b7be0'),
        spaceAfter=4)
    sub_style = ParagraphStyle('sub',
        fontSize=10, fontName='Helvetica',
        textColor=colors.HexColor('#64748b'),
        spaceAfter=20)

    elements.append(Paragraph('TSW - Tech Secure Wheel', title_style))
    elements.append(Paragraph(f'Relatório de Frota — gerado em {datetime.now().strftime("%d/%m/%Y às %H:%M")}', sub_style))
    elements.append(Spacer(1, 0.3*cm))

    # Cards de resumo
    resumo_data = [
        ['Total de Viagens', 'KM Total Rodado', 'Caminhões', 'Motoristas'],
        [str(total_viagens), f'{km_total} km', str(total_caminhoes), str(total_motoristas)]
    ]
    resumo_table = Table(resumo_data, colWidths=[4.2*cm]*4)
    resumo_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#2b7be0')),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,0), 10),
        ('BACKGROUND', (0,1), (-1,1), colors.HexColor('#f0f6ff')),
        ('FONTNAME', (0,1), (-1,1), 'Helvetica-Bold'),
        ('FONTSIZE', (0,1), (-1,1), 16),
        ('TEXTCOLOR', (0,1), (-1,1), colors.HexColor('#1e3a5f')),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('ROWBACKGROUND', (0,0), (-1,-1), [colors.HexColor('#2b7be0'), colors.HexColor('#f0f6ff')]),
        ('ROUNDEDCORNERS', [8, 8, 8, 8]),
        ('TOPPADDING', (0,0), (-1,-1), 12),
        ('BOTTOMPADDING', (0,0), (-1,-1), 12),
    ]))
    elements.append(resumo_table)
    elements.append(Spacer(1, 0.8*cm))

    # Título da tabela de viagens
    elements.append(Paragraph('Histórico de Viagens', ParagraphStyle('h2',
        fontSize=14, fontName='Helvetica-Bold',
        textColor=colors.HexColor('#1e3a5f'), spaceAfter=10)))

    # Tabela de viagens
    header = ['ID', 'Placa', 'Motorista', 'Destino', 'Saída', 'Chegada', 'KM']
    data = [header]
    for v in viagens:
        data.append([
            f'#{v[0]}',
            v[1],
            v[3],
            v[4][:20] + '...' if len(v[4]) > 20 else v[4],
            v[5][:16] if v[5] else '-',
            v[6][:16] if v[6] else 'Em andamento',
            f'{v[7]} km' if v[7] else '-'
        ])

    col_widths = [1.2*cm, 2.5*cm, 3.5*cm, 3.5*cm, 3.2*cm, 3.2*cm, 1.9*cm]
    tabela = Table(data, colWidths=col_widths, repeatRows=1)
    tabela.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#2b7be0')),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,-1), 8),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('ROWBACKGROUND', (0,1), (-1,-1), [colors.white, colors.HexColor('#f8faff')]),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#e2eaf5')),
        ('TOPPADDING', (0,0), (-1,-1), 8),
        ('BOTTOMPADDING', (0,0), (-1,-1), 8),
    ]))
    elements.append(tabela)

    doc.build(elements)
    buffer.seek(0)

    response = make_response(buffer.read())
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = f'attachment; filename=relatorio_tsw_{datetime.now().strftime("%d%m%Y")}.pdf'
    return response

import qrcode
import base64

@app.route('/qrcode/<int:caminhao_id>')
@login_required
def gerar_qrcode(caminhao_id):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM caminhoes WHERE id = ?', (caminhao_id,))
    caminhao = cursor.fetchone()
    conn.close()

    if not caminhao:
        return redirect(url_for('caminhoes'))

    # Gera a URL que o QR Code vai apontar
    url = f'http://127.0.0.1:5000/motorista?caminhao_id={caminhao_id}'

    # Gera o QR Code
    qr = qrcode.QRCode(version=1, box_size=10, border=4)
    qr.add_data(url)
    qr.make(fit=True)
    img = qr.make_image(fill_color='#1e3a5f', back_color='white')

    # Converte pra base64 pra exibir no HTML
    buffer = io.BytesIO()
    img.save(buffer, format='PNG')
    buffer.seek(0)
    img_base64 = base64.b64encode(buffer.read()).decode('utf-8')

    return render_template('qrcode.html', caminhao=caminhao, img_base64=img_base64, url=url)

@app.route('/manutencoes')
def manutencoes():
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT m.*, c.placa, c.modelo,
               (SELECT COALESCE(SUM(v.km_rodado), 0) FROM viagens v WHERE v.caminhao_id = m.caminhao_id) as km_total
        FROM manutencoes m
        JOIN caminhoes c ON m.caminhao_id = c.id
        ORDER BY m.id DESC
    ''')
    manutencoes = cursor.fetchall()
    cursor.execute('SELECT * FROM caminhoes')
    caminhoes = cursor.fetchall()
    conn.close()
    return render_template('manutencoes.html', manutencoes=manutencoes, caminhoes=caminhoes)

@app.route('/cadastrar_manutencao', methods=['POST'])
@login_required
def cadastrar_manutencao():
    caminhao_id = request.form['caminhao_id']
    tipo = request.form['tipo']
    descricao = request.form['descricao']
    km_realizado = request.form['km_realizado']
    km_proximo = request.form['km_proximo']
    data = request.form['data']
    responsavel = request.form['responsavel']

    conn = conectar()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO manutencoes (caminhao_id, tipo, descricao, km_realizado, km_proximo, data, responsavel)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (caminhao_id, tipo, descricao or None, km_realizado or None, km_proximo or None, data, responsavel or None))
    conn.commit()
    conn.close()
    return redirect(url_for('manutencoes'))

@app.route('/excluir_viagem/<int:viagem_id>', methods=['POST'])
@login_required
def excluir_viagem(viagem_id):
    conn = conectar()
    cursor = conn.cursor()

    # Busca o caminhão da viagem
    cursor.execute('SELECT caminhao_id, chegada FROM viagens WHERE id = ?', (viagem_id,))
    viagem = cursor.fetchone()

    if viagem:
        # Se a viagem estava em andamento, libera o caminhão
        if not viagem[1]:
            cursor.execute("UPDATE caminhoes SET status = 'disponivel' WHERE id = ?", (viagem[0],))

        cursor.execute('DELETE FROM viagens WHERE id = ?', (viagem_id,))
        conn.commit()

    conn.close()
    return redirect(url_for('viagens'))

@app.route('/excluir_motorista/<int:motorista_id>', methods=['POST'])
@login_required
def excluir_motorista(motorista_id):
    conn = conectar()
    cursor = conn.cursor()

    # Verifica se tem viagens vinculadas
    cursor.execute('SELECT COUNT(*) FROM viagens WHERE motorista_id = ?', (motorista_id,))
    total = cursor.fetchone()[0]

    if total > 0:
        conn.close()
        flash('Erro: Motorista possui viagens registradas e não pode ser excluído!', 'erro')
        return redirect(url_for('motoristas'))

    cursor.execute('DELETE FROM motoristas WHERE id = ?', (motorista_id,))
    conn.commit()
    conn.close()
    flash('Motorista excluído com sucesso!', 'sucesso')
    return redirect(url_for('motoristas'))

@app.route('/excluir_caminhao/<int:caminhao_id>', methods=['POST'])
@login_required
def excluir_caminhao(caminhao_id):
    conn = conectar()
    cursor = conn.cursor()

    # Verifica se tem viagens vinculadas
    cursor.execute('SELECT COUNT(*) FROM viagens WHERE caminhao_id = ?', (caminhao_id,))
    total = cursor.fetchone()[0]

    if total > 0:
        conn.close()
        flash('Erro: Caminhão possui viagens registradas e não pode ser excluído!', 'erro')
        return redirect(url_for('caminhoes'))

    cursor.execute('DELETE FROM caminhoes WHERE id = ?', (caminhao_id,))
    conn.commit()
    conn.close()
    flash('Caminhão excluído com sucesso!', 'sucesso')
    return redirect(url_for('caminhoes'))

if __name__ == '__main__':
    app.run(debug=True)