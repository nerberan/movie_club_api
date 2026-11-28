from flask import jsonify, request

from . import app, db
from .models import Opinion
from .views import random_opinion


@app.route('/api/opinions/', methods=['GET'])
def get_opinions():
    title = request.args.get('title')

    if title:
        opinions = Opinion.query.filter(
            Opinion.title.ilike(f'%{title}%')
        ).all()
    else:
        opinions = Opinion.query.all()
    opinions_list = [opinion.to_dict() for opinion in opinions]
    return jsonify({'opinions': opinions_list}), 200


@app.route('/api/opinions/', methods=['POST'])
def add_opinion():
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or 'title' not in data or 'text' not in data:
        return jsonify({'error': 'Поля title и text обязательны'}), 400
    opinion = Opinion()
    opinion.from_dict(data)
    db.session.add(opinion)
    db.session.commit()
    return jsonify({'opinion': opinion.to_dict()}), 201


@app.route('/api/opinions/<int:id>/', methods=['GET'])
def get_opinion(id):
    opinion = Opinion.query.get(id)
    if opinion is None:
        return jsonify({'error': 'Мнение не найдено'}), 404
    return jsonify({'opinion': opinion.to_dict()}), 200


@app.route('/api/opinions/<int:id>/', methods=['PATCH'])
def update_opinion(id):
    data = request.get_json()
    opinion = Opinion.query.get(id)
    if opinion is None:
        return jsonify({'error': 'Мнение не найдено'}), 404
    opinion.from_dict(data)
    opinion.title = data.get('title', opinion.title)
    opinion.text = data.get('text', opinion.text)
    opinion.source = data.get('source', opinion.source)
    opinion.added_by = data.get('added_by', opinion.added_by)
    db.session.commit()
    return jsonify({'opinion': opinion.to_dict()}), 200


@app.route('/api/opinions/<int:id>/', methods=['DELETE'])
def delete_opinion(id):
    opinion = Opinion.query.get(id)
    if opinion is None:
        return jsonify({'error': 'Мнение не найдено'}), 404
    db.session.delete(opinion)
    db.session.commit()
    return '', 204


@app.route('/api/opinions/random/', methods=['GET'])
def get_random_opinion():
    opinion = random_opinion()
    if opinion is None:
        return jsonify({'error': 'В базе нет мнений'}), 404
    return jsonify({'opinion': opinion.to_dict()}), 200
