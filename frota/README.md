# 🚛 TSW - Tech Secure Wheel

Sistema de gestão de frotas desenvolvido com Python e Flask, com interface web moderna e banco de dados SQLite.

![Python](https://img.shields.io/badge/Python-3.14-blue?style=flat-square&logo=python)
![Flask](https://img.shields.io/badge/Flask-3.1-black?style=flat-square&logo=flask)
![SQLite](https://img.shields.io/badge/SQLite-3-lightblue?style=flat-square&logo=sqlite)

---

## 📋 Sobre o Projeto

O TSW é um sistema completo de gestão de frotas desenvolvido do zero como projeto de aprendizado. O sistema permite controlar caminhões, motoristas, viagens, manutenções e gerar relatórios completos com gráficos e exportação em PDF.

---

## ✨ Funcionalidades

- 🔐 **Sistema de Login** — Admin, Visualizador e Portal do Motorista
- 📊 **Dashboard** — Visão geral da frota com alertas automáticos
- 🚛 **Gestão de Caminhões** — Cadastro, status e QR Code por veículo
- 👤 **Gestão de Motoristas** — Cadastro e controle de validade da CNH
- 🛣️ **Registro de Viagens** — Saída, chegada e KM percorrido
- 📱 **Portal do Motorista** — Motorista registra suas próprias viagens pela CNH
- 📱 **QR Code** — Cada caminhão tem um QR Code único para acesso rápido
- 🔧 **Controle de Manutenções** — Registro de trocas de óleo, pneus e revisões
- 📈 **Relatórios e Gráficos** — KM por motorista, caminhão e destinos mais frequentes
- 📄 **Exportar PDF** — Relatório completo da frota em PDF
- 🚨 **Alertas Automáticos** — CNH vencida, CNH vencendo em 30 dias, caminhão em viagem há mais de 24h

---

## 🛠️ Tecnologias Utilizadas

- **Python 3.14** — Linguagem principal
- **Flask** — Framework web
- **SQLite** — Banco de dados
- **Chart.js** — Gráficos interativos
- **ReportLab** — Geração de PDF
- **qrcode** — Geração de QR Codes
- **Werkzeug** — Segurança e autenticação
- **HTML/CSS** — Interface web responsiva com design moderno

---

## 🚀 Como Rodar o Projeto

### Pré-requisitos
- Python 3.10 ou superior
- pip

### Instalação

1. Clone o repositório:
```bash
git clone https://github.com/thurzinb/tsw-frota.git
cd tsw-frota
```

2. Instale as dependências:
```bash
pip install flask werkzeug reportlab qrcode pillow matplotlib
```

3. Crie o banco de dados:
```bash
python banco.py
```

4. Crie o usuário admin:
```bash
python criar_admin.py
```

5. Rode o servidor:
```bash
python app.py
```

6. Acesse no navegador:
http://127.0.0.1:5000

### Credenciais padrão
| Campo | Valor |
|-------|-------|
| Email | admin@tsw.com |
| Senha | admin123 |

---

## 📁 Estrutura do Projeto

tsw-frota/
│
├── app.py                  # Servidor Flask e rotas
├── banco.py                # Criação do banco de dados
├── criar_admin.py          # Criação do usuário admin
├── frota.db                # Banco de dados SQLite
│
└── templates/
├── login.html          # Tela de login
├── index.html          # Dashboard
├── caminhoes.html      # Gestão de caminhões
├── motoristas.html     # Gestão de motoristas
├── viagens.html        # Registro de viagens
├── motorista_portal.html # Portal do motorista
├── manutencoes.html    # Controle de manutenções
├── relatorios.html     # Relatórios e gráficos
└── qrcode.html         # QR Code por caminhão

---

## 📸 Telas do Sistema

> Dashboard, Caminhões, Motoristas, Viagens, Portal do Motorista, Relatórios, Manutenções e QR Code.

---

## 👨‍💻 Autor

Desenvolvido por **Arthur Brasil**

[![LinkedIn](https://img.shields.io/badge/LinkedIn-blue?style=flat-square&logo=linkedin)](https://www.linkedin.com/in/arthur-brasil-554741282/)
[![GitHub](https://img.shields.io/badge/GitHub-black?style=flat-square&logo=github)](https://github.com/thurzinb)

---

## 📝 Licença

Este projeto está sob a licença MIT.