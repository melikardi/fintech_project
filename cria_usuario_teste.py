from app import app, db
from models import Usuario

with app.app_context():
    usuario = Usuario(
        nome_completo='Usuário Teste',
        cpf_cnpj='12345678900',
        data_nascimento='1990-01-01',
        email='teste@fintech.com',
        telefone='11999999999',
        endereco='Rua Teste, 123',
        status='ativo'
    )
    db.session.add(usuario)
    db.session.commit()
    print(f'Usuário criado com id: {usuario.id_usuario}')
