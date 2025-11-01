from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class Usuario(db.Model):
    __tablename__ = 'usuario'
    id_usuario = db.Column(db.BigInteger, primary_key=True)
    nome_completo = db.Column(db.String(255), nullable=False)
    cpf_cnpj = db.Column(db.String(20), nullable=False)
    data_nascimento = db.Column(db.Date)
    email = db.Column(db.String(255), nullable=False)
    telefone = db.Column(db.String(30))
    endereco = db.Column(db.String(255))
    data_criacao = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(20), default='ativo')

    contas = db.relationship('Conta', backref='usuario', lazy=True)
    cartoes = db.relationship('CartaoCredito', backref='usuario', lazy=True)
    emprestimos = db.relationship('Emprestimo', backref='usuario', lazy=True)
    investimentos = db.relationship('Investimento', backref='usuario', lazy=True)
    pagamentos = db.relationship('Pagamento', backref='usuario', lazy=True)
    notificacoes = db.relationship('Notificacao', backref='usuario', lazy=True)

class Conta(db.Model):
    __tablename__ = 'conta'
    id_conta = db.Column(db.BigInteger, primary_key=True)
    id_usuario = db.Column(db.BigInteger, db.ForeignKey('usuario.id_usuario'), nullable=False)
    numero_conta = db.Column(db.String(20), nullable=False)
    agencia = db.Column(db.String(10), nullable=False)
    saldo = db.Column(db.Float, default=0.0)
    tipo_conta = db.Column(db.String(20))
    data_abertura = db.Column(db.DateTime, default=datetime.utcnow)
    status_conta = db.Column(db.String(20), default='ativa')

class Transacao(db.Model):
    __tablename__ = 'transacao'
    id_transacao = db.Column(db.BigInteger, primary_key=True)
    id_conta_origem = db.Column(db.BigInteger, db.ForeignKey('conta.id_conta'), nullable=True)
    id_conta_destino = db.Column(db.BigInteger, db.ForeignKey('conta.id_conta'), nullable=True)
    valor = db.Column(db.Float, nullable=False)
    tipo_transacao = db.Column(db.String(20), nullable=False)
    data_hora = db.Column(db.DateTime, default=datetime.utcnow)
    descricao = db.Column(db.String(255))
    status_transacao = db.Column(db.String(20), default='concluida')

class CartaoCredito(db.Model):
    __tablename__ = 'cartao_credito'
    id_cartao = db.Column(db.BigInteger, primary_key=True)
    id_usuario = db.Column(db.BigInteger, db.ForeignKey('usuario.id_usuario'), nullable=False)
    numero_cartao = db.Column(db.String(16), nullable=False)
    data_validade = db.Column(db.Date)
    cvv = db.Column(db.String(3))
    limite = db.Column(db.Float, default=0.0)
    data_emissao = db.Column(db.DateTime, default=datetime.utcnow)
    status_cartao = db.Column(db.String(20), default='ativo')

class Pagamento(db.Model):
    __tablename__ = 'pagamento'
    id_pagamento = db.Column(db.BigInteger, primary_key=True)
    id_usuario = db.Column(db.BigInteger, db.ForeignKey('usuario.id_usuario'), nullable=False)
    id_conta = db.Column(db.BigInteger, db.ForeignKey('conta.id_conta'), nullable=False)
    valor = db.Column(db.Float, nullable=False)
    data_pagamento = db.Column(db.DateTime, default=datetime.utcnow)
    descricao = db.Column(db.String(255))
    status_pagamento = db.Column(db.String(20), default='pendente')

class Emprestimo(db.Model):
    __tablename__ = 'emprestimo'
    id_emprestimo = db.Column(db.BigInteger, primary_key=True)
    id_usuario = db.Column(db.BigInteger, db.ForeignKey('usuario.id_usuario'), nullable=False)
    valor_solicitado = db.Column(db.Float, nullable=False)
    taxa_juros = db.Column(db.Float, default=0.0)
    parcelas = db.Column(db.Integer, nullable=False)
    valor_parcela = db.Column(db.Float)
    data_inicio = db.Column(db.DateTime, default=datetime.utcnow)
    data_termino = db.Column(db.DateTime)
    status_emprestimo = db.Column(db.String(20), default='ativo')

class Investimento(db.Model):
    __tablename__ = 'investimento'
    id_investimento = db.Column(db.BigInteger, primary_key=True)
    id_usuario = db.Column(db.BigInteger, db.ForeignKey('usuario.id_usuario'), nullable=False)
    tipo_investimento = db.Column(db.String(50))
    valor_investido = db.Column(db.Float, nullable=False)
    rentabilidade = db.Column(db.Float)
    data_inicio = db.Column(db.DateTime, default=datetime.utcnow)
    data_resgate = db.Column(db.DateTime)
    status_investimento = db.Column(db.String(20), default='ativo')

class Notificacao(db.Model):
    __tablename__ = 'notificacao'
    id_notificacao = db.Column(db.BigInteger, primary_key=True)
    id_usuario = db.Column(db.BigInteger, db.ForeignKey('usuario.id_usuario'), nullable=False)
    titulo = db.Column(db.String(100))
    mensagem = db.Column(db.String(255))
    data_envio = db.Column(db.DateTime, default=datetime.utcnow)
    status_notificacao = db.Column(db.String(20), default='nao_lida')
