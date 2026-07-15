#API é um lugar para disponibilizar recursos e/ou funcionalidades
#1 - Objetovo: criam uma API que disponibiliza a consulta, criação, edição e exclusão de livros;
#2 - URL base: localhost.com
#3 - Endpoints:
    #-localhost/livros (GET)
    #-localhost/livros/id (GET)
    #-localhost/livros/id (PUT)
    #-localhost/livros/id (DELETE)
#4 - Quais recursos: livros

from flask import Flask, jsonify, request

app = Flask(__name__)

livros = [
    {
        'id': 1,
        'titulo': 'O Senhor dos Anéis - A Sociedade do Anel',
        "autor": 'J.R.R. Tolkien'
    },
    {
        'id': 2,
        'titulo': 'Hollywood',
        "autor": 'Bukowski'
    },
    {
        'id': 3,
        'titulo': 'Hábitos Atômicos',
        "autor": 'James Clear'        
    },
]
        

#Consultar(todos)
@app.route('/livros')
def obter_livros():
    return jsonify(livros)
#Consultar(id)
#Editar
#Excluir
app.run(port=5000,host='localhost',debug=True)