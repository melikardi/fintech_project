from app import app, db
from models import Usuario, Conta

with app.app_context():
    usuario = Usuario.query.filter_by(email='teste@fintech.com').first()
    if usuario:
        conta = Conta(
            id_usuario=usuario.id_usuario,
            numero_conta='12345-6',
            agencia='0001',
            saldo=1000.0,
            tipo_conta='corrente',
            status_conta='ativa'
        )
        db.session.add(conta)
        db.session.commit()
        print(f'Conta criada para usuário {usuario.nome_completo} (id: {usuario.id_usuario})')
    else:
        print('Usuário de teste não encontrado.')
