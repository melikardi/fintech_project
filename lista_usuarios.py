from app import app
from models import Usuario

with app.app_context():
    usuarios = Usuario.query.all()
    for u in usuarios:
        print(f'ID: {u.id_usuario} | Nome: {u.nome_completo} | Email: {u.email}')
    if not usuarios:
        print('Nenhum usuário encontrado.')
