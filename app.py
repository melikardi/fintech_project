from flask import Flask, jsonify, request, render_template
from config import Config
from models import db, Usuario, Conta, Transacao, CartaoCredito, Emprestimo, Investimento, Pagamento, Notificacao
from sqlalchemy.exc import SQLAlchemyError
import os

# Configure template and static file paths
template_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'templates'))
static_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'static'))

app = Flask(__name__, 
           template_folder=template_dir,
           static_folder=static_dir)
app.config.from_object(Config)
db.init_app(app)

with app.app_context():
    db.create_all()  # cria tabelas se não existirem

# ====== API ======

# Rota de teste da API
@app.route('/api/')
def api_home():
    return jsonify({"mensagem": "API da Fintech funcionando!"})

# Depósito
@app.route('/api/contas/<int:id_conta>/deposito', methods=['POST'])
def deposito(id_conta):
    dados = request.json
    valor = dados.get('valor', 0)
    descricao = dados.get('descricao', '')

    conta = Conta.query.get(id_conta)
    if not conta:
        return jsonify({"erro": "Conta não encontrada"}), 404

    try:
        conta.saldo += valor
        transacao = Transacao(
            id_conta_origem=None,
            id_conta_destino=id_conta,
            valor=valor,
            tipo_transacao='Depósito',
            descricao=descricao,
            status_transacao='concluida'
        )
        db.session.add(transacao)
        db.session.commit()
        return jsonify({"mensagem": "Depósito realizado", "novo_saldo": conta.saldo})
    except SQLAlchemyError as e:
        db.session.rollback()
        return jsonify({"erro": str(e)}), 500

# Saque
@app.route('/api/contas/<int:id_conta>/saque', methods=['POST'])
def saque(id_conta):
    dados = request.json
    valor = dados.get('valor', 0)
    descricao = dados.get('descricao', '')

    conta = Conta.query.get(id_conta)
    if not conta:
        return jsonify({"erro": "Conta não encontrada"}), 404
    if conta.saldo < valor:
        return jsonify({"erro": "Saldo insuficiente"}), 400

    try:
        conta.saldo -= valor
        transacao = Transacao(
            id_conta_origem=id_conta,
            id_conta_destino=None,
            valor=valor,
            tipo_transacao='Saque',
            descricao=descricao,
            status_transacao='concluida'
        )
        db.session.add(transacao)
        db.session.commit()
        return jsonify({"mensagem": "Saque realizado", "novo_saldo": conta.saldo})
    except SQLAlchemyError as e:
        db.session.rollback()
        return jsonify({"erro": str(e)}), 500

# Transferência
@app.route('/api/contas/transferencia', methods=['POST'])
def transferencia():
    dados = request.json
    id_origem = dados.get('id_conta_origem')
    id_destino = dados.get('id_conta_destino')
    valor = dados.get('valor', 0)
    descricao = dados.get('descricao', '')

    conta_origem = Conta.query.get(id_origem)
    conta_destino = Conta.query.get(id_destino)
    if not conta_origem or not conta_destino:
        return jsonify({"erro": "Conta de origem ou destino não encontrada"}), 404
    if conta_origem.saldo < valor:
        return jsonify({"erro": "Saldo insuficiente na conta de origem"}), 400

    try:
        conta_origem.saldo -= valor
        conta_destino.saldo += valor
        transacao = Transacao(
            id_conta_origem=id_origem,
            id_conta_destino=id_destino,
            valor=valor,
            tipo_transacao='Transferência',
            descricao=descricao,
            status_transacao='concluida'
        )
        db.session.add(transacao)
        db.session.commit()
        return jsonify({"mensagem": "Transferência realizada com sucesso"})
    except SQLAlchemyError as e:
        db.session.rollback()
        return jsonify({"erro": str(e)}), 500

# Extrato
@app.route('/api/contas/<int:id_conta>/extrato', methods=['GET'])
def extrato(id_conta):
    transacoes = Transacao.query.filter(
        (Transacao.id_conta_origem == id_conta) | (Transacao.id_conta_destino == id_conta)
    ).order_by(Transacao.data_hora.desc()).all()

    resultado = []
    for t in transacoes:
        resultado.append({
            "id": t.id_transacao,
            "tipo": t.tipo_transacao,
            "valor": t.valor,
            "descricao": t.descricao,
            "data_hora": t.data_hora.strftime("%Y-%m-%d %H:%M:%S"),
            "status": t.status_transacao
        })
    return jsonify(resultado)

# Cartões
@app.route('/api/usuarios/<int:id_usuario>/cartoes', methods=['POST', 'GET'])
def cartoes(id_usuario):
    if request.method == 'POST':
        dados = request.json
        numero = dados.get('numero_cartao')
        validade = dados.get('data_validade')
        cvv = dados.get('cvv')
        limite = dados.get('limite', 0)

        cartao = CartaoCredito(
            id_usuario=id_usuario,
            numero_cartao=numero,
            data_validade=validade,
            cvv=cvv,
            limite=limite,
            status_cartao='ativo'
        )
        db.session.add(cartao)
        db.session.commit()
        return jsonify({"mensagem": "Cartão criado com sucesso"})
    else:
        cartoes = CartaoCredito.query.filter_by(id_usuario=id_usuario).all()
        return jsonify([{
            "id": c.id_cartao,
            "numero": c.numero_cartao,
            "limite": c.limite,
            "status": c.status_cartao
        } for c in cartoes])

# Empréstimos
@app.route('/api/usuarios/<int:id_usuario>/emprestimos', methods=['POST', 'GET'])
def emprestimos(id_usuario):
    if request.method == 'POST':
        dados = request.json
        valor = dados.get('valor_solicitado')
        juros = dados.get('taxa_juros', 0)
        parcelas = dados.get('parcelas', 1)
        valor_parcela = valor / parcelas

        emprestimo = Emprestimo(
            id_usuario=id_usuario,
            valor_solicitado=valor,
            taxa_juros=juros,
            parcelas=parcelas,
            valor_parcela=valor_parcela,
            status_emprestimo='ativo'
        )
        db.session.add(emprestimo)
        db.session.commit()
        return jsonify({"mensagem": "Empréstimo solicitado"})
    else:
        emprestimos = Emprestimo.query.filter_by(id_usuario=id_usuario).all()
        return jsonify([{
            "id": e.id_emprestimo,
            "valor": e.valor_solicitado,
            "parcelas": e.parcelas,
            "status": e.status_emprestimo
        } for e in emprestimos])

# Investimentos
@app.route('/api/usuarios/<int:id_usuario>/investimentos', methods=['POST', 'GET'])
def investimentos(id_usuario):
    if request.method == 'POST':
        dados = request.json
        tipo = dados.get('tipo_investimento')
        valor = dados.get('valor_investido')
        rentabilidade = dados.get('rentabilidade', 0)

        investimento = Investimento(
            id_usuario=id_usuario,
            tipo_investimento=tipo,
            valor_investido=valor,
            rentabilidade=rentabilidade,
            status_investimento='ativo'
        )
        db.session.add(investimento)
        db.session.commit()
        return jsonify({"mensagem": "Investimento realizado"})
    else:
        investimentos = Investimento.query.filter_by(id_usuario=id_usuario).all()
        return jsonify([{
            "id": i.id_investimento,
            "tipo": i.tipo_investimento,
            "valor": i.valor_investido,
            "status": i.status_investimento
        } for i in investimentos])

# Pagamentos
@app.route('/api/usuarios/<int:id_usuario>/pagamentos', methods=['POST', 'GET'])
def pagamentos(id_usuario):
    if request.method == 'POST':
        dados = request.json
        id_conta = dados.get('id_conta')
        valor = dados.get('valor')
        descricao = dados.get('descricao', '')

        pagamento = Pagamento(
            id_usuario=id_usuario,
            id_conta=id_conta,
            valor=valor,
            descricao=descricao,
            status_pagamento='processado'
        )
        db.session.add(pagamento)
        db.session.commit()
        return jsonify({"mensagem": "Pagamento realizado"})
    else:
        pagamentos = Pagamento.query.filter_by(id_usuario=id_usuario).all()
        return jsonify([{
            "id": p.id_pagamento,
            "valor": p.valor,
            "descricao": p.descricao,
            "status": p.status_pagamento
        } for p in pagamentos])

# Nova rota para listar todas as contas
@app.route('/api/contas')
def api_contas():
    contas = Conta.query.all()
    resultado = []
    for c in contas:
        resultado.append({
            'id_conta': c.id_conta,
            'id_usuario': c.id_usuario,
            'numero_conta': c.numero_conta,
            'agencia': c.agencia,
            'saldo': c.saldo,
            'tipo_conta': c.tipo_conta,
            'status_conta': c.status_conta
        })
    return jsonify(resultado)

# ====== Páginas HTML ======

@app.route('/')
def pagina_inicial():
    return render_template('index.html')

@app.route('/transacoes')
def pagina_transacoes():
    return render_template('transacoes.html')

@app.route('/emprestimo')
def pagina_emprestimos():
    return render_template('emprestimo.html')

@app.route('/investimentos')
def pagina_investimentos():
    return render_template('investimentos.html')

@app.route('/pagamentos')
def pagina_pagamentos():
    return render_template('pagamentos.html')

@app.route('/cartao')
def pagina_cartao():
    return render_template('cartao.html')

@app.route('/contas')
def pagina_contas():
    return render_template('contas.html')

@app.route('/deposito')
def pagina_deposito():
    return render_template('deposito.html')

@app.route('/saque')
def pagina_saque():
    return render_template('saque.html')

@app.route('/transferencia')
def pagina_transferencia():
    return render_template('transferencia.html')

# ====== Rodar servidor ======
if __name__ == '__main__':
    app.run(debug=True)