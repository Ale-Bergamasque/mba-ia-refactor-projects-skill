from flask import Blueprint, request, jsonify
from database import db
from models.task import Task
from models.user import User
from models.category import Category
from datetime import datetime
from controllers.task_controller import TaskController
from utils.helpers import utcnow

task_bp = Blueprint('tasks', __name__)


def _is_integer(value):
    return isinstance(value, int) and not isinstance(value, bool)


@task_bp.route('/tasks', methods=['GET'])
def get_tasks():
    return jsonify(TaskController().list_tasks()), 200

@task_bp.route('/tasks/<int:task_id>', methods=['GET'])
def get_task(task_id):
    task = db.session.get(Task, task_id)
    if task:
        data = task.to_dict()
        data['overdue'] = task.is_overdue()
        return jsonify(data), 200
    else:
        return jsonify({'error': 'Task não encontrada'}), 404

@task_bp.route('/tasks', methods=['POST'])
def create_task():
    data = request.get_json()

    if not isinstance(data, dict) or not data:
        return jsonify({'error': 'Dados inválidos'}), 400

    title = data.get('title')
    if not isinstance(title, str) or not title:
        return jsonify({'error': 'Título é obrigatório'}), 400

    if len(title) < 3:
        return jsonify({'error': 'Título muito curto'}), 400

    if len(title) > 200:
        return jsonify({'error': 'Título muito longo'}), 400

    description = data.get('description', '')
    status = data.get('status', 'pending')
    priority = data.get('priority', 3)
    user_id = data.get('user_id')
    category_id = data.get('category_id')
    due_date = data.get('due_date')
    tags = data.get('tags')

    if not isinstance(status, str) or status not in ['pending', 'in_progress', 'done', 'cancelled']:
        return jsonify({'error': 'Status inválido'}), 400

    if not _is_integer(priority) or priority < 1 or priority > 5:
        return jsonify({'error': 'Prioridade deve ser entre 1 e 5'}), 400

    if user_id is not None and not _is_integer(user_id):
        return jsonify({'error': 'Usuário inválido'}), 400
    if category_id is not None and not _is_integer(category_id):
        return jsonify({'error': 'Categoria inválida'}), 400

    if user_id is not None:
        user = db.session.get(User, user_id)
        if not user:
            return jsonify({'error': 'Usuário não encontrado'}), 404

    if category_id is not None:
        cat = db.session.get(Category, category_id)
        if not cat:
            return jsonify({'error': 'Categoria não encontrada'}), 404

    task = Task()
    task.title = title
    task.description = description
    task.status = status
    task.priority = priority
    task.user_id = user_id
    task.category_id = category_id

    if due_date:
        if not isinstance(due_date, str):
            return jsonify({'error': 'Formato de data inválido. Use YYYY-MM-DD'}), 400
        try:
            task.due_date = datetime.strptime(due_date, '%Y-%m-%d')
        except ValueError:
            return jsonify({'error': 'Formato de data inválido. Use YYYY-MM-DD'}), 400

    if tags:
        if type(tags) == list:
            if not all(isinstance(tag, str) for tag in tags):
                return jsonify({'error': 'Tags inválidas'}), 400
            task.tags = ','.join(tags)
        elif isinstance(tags, str):
            task.tags = tags
        else:
            return jsonify({'error': 'Tags inválidas'}), 400

    try:
        db.session.add(task)
        db.session.commit()
        print(f"Task criada: {task.id} - {task.title}")
        return jsonify(task.to_dict()), 201
    except Exception as e:
        db.session.rollback()
        print(f"Erro ao criar task: {str(e)}")
        return jsonify({'error': 'Erro ao criar task'}), 500

@task_bp.route('/tasks/<int:task_id>', methods=['PUT'])
def update_task(task_id):
    task = db.session.get(Task, task_id)
    if not task:
        return jsonify({'error': 'Task não encontrada'}), 404

    data = request.get_json()
    if not isinstance(data, dict) or not data:
        return jsonify({'error': 'Dados inválidos'}), 400

    if 'title' in data:
        if not isinstance(data['title'], str):
            return jsonify({'error': 'Título inválido'}), 400
        if len(data['title']) < 3:
            return jsonify({'error': 'Título muito curto'}), 400
        if len(data['title']) > 200:
            return jsonify({'error': 'Título muito longo'}), 400
        task.title = data['title']

    if 'description' in data:
        if data['description'] is not None and not isinstance(data['description'], str):
            return jsonify({'error': 'Descrição inválida'}), 400
        task.description = data['description']

    if 'status' in data:
        if not isinstance(data['status'], str) or data['status'] not in ['pending', 'in_progress', 'done', 'cancelled']:
            return jsonify({'error': 'Status inválido'}), 400
        task.status = data['status']

    if 'priority' in data:
        if not _is_integer(data['priority']) or data['priority'] < 1 or data['priority'] > 5:
            return jsonify({'error': 'Prioridade deve ser entre 1 e 5'}), 400
        task.priority = data['priority']

    if 'user_id' in data:
        if data['user_id'] is not None and not _is_integer(data['user_id']):
            return jsonify({'error': 'Usuário inválido'}), 400
        if data['user_id']:
            user = db.session.get(User, data['user_id'])
            if not user:
                return jsonify({'error': 'Usuário não encontrado'}), 404
        task.user_id = data['user_id']

    if 'category_id' in data:
        if data['category_id'] is not None and not _is_integer(data['category_id']):
            return jsonify({'error': 'Categoria inválida'}), 400
        if data['category_id']:
            cat = db.session.get(Category, data['category_id'])
            if not cat:
                return jsonify({'error': 'Categoria não encontrada'}), 404
        task.category_id = data['category_id']

    if 'due_date' in data:
        if data['due_date']:
            if not isinstance(data['due_date'], str):
                return jsonify({'error': 'Formato de data inválido'}), 400
            try:
                task.due_date = datetime.strptime(data['due_date'], '%Y-%m-%d')
            except ValueError:
                return jsonify({'error': 'Formato de data inválido'}), 400
        else:
            task.due_date = None

    if 'tags' in data:
        if type(data['tags']) == list:
            if not all(isinstance(tag, str) for tag in data['tags']):
                return jsonify({'error': 'Tags inválidas'}), 400
            task.tags = ','.join(data['tags'])
        elif isinstance(data['tags'], str):
            task.tags = data['tags']
        else:
            return jsonify({'error': 'Tags inválidas'}), 400

    task.updated_at = utcnow()

    try:
        db.session.commit()
        print(f"Task atualizada: {task.id}")
        return jsonify(task.to_dict()), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Erro ao atualizar'}), 500

@task_bp.route('/tasks/<int:task_id>', methods=['DELETE'])
def delete_task(task_id):
    task = db.session.get(Task, task_id)
    if not task:
        return jsonify({'error': 'Task não encontrada'}), 404

    try:
        db.session.delete(task)
        db.session.commit()
        print(f"Task deletada: {task_id}")
        return jsonify({'message': 'Task deletada com sucesso'}), 200
    except:
        db.session.rollback()
        return jsonify({'error': 'Erro ao deletar'}), 500

@task_bp.route('/tasks/search', methods=['GET'])
def search_tasks():
    query = request.args.get('q', '')
    status = request.args.get('status', '')
    priority = request.args.get('priority', '')
    user_id = request.args.get('user_id', '')

    tasks = Task.query

    if query:
        tasks = tasks.filter(
            db.or_(
                Task.title.like(f'%{query}%'),
                Task.description.like(f'%{query}%')
            )
        )

    if status:
        tasks = tasks.filter(Task.status == status)

    if priority:
        try:
            parsed_priority = int(priority)
        except ValueError:
            return jsonify({'error': 'Prioridade inválida'}), 400
        if parsed_priority < 1 or parsed_priority > 5:
            return jsonify({'error': 'Prioridade inválida'}), 400
        tasks = tasks.filter(Task.priority == parsed_priority)

    if user_id:
        try:
            parsed_user_id = int(user_id)
        except ValueError:
            return jsonify({'error': 'Usuário inválido'}), 400
        tasks = tasks.filter(Task.user_id == parsed_user_id)

    results = tasks.all()
    output = []
    for t in results:
        output.append(t.to_dict())

    return jsonify(output), 200

@task_bp.route('/tasks/stats', methods=['GET'])
def task_stats():
    total = Task.query.count()
    pending = Task.query.filter_by(status='pending').count()
    in_progress = Task.query.filter_by(status='in_progress').count()
    done = Task.query.filter_by(status='done').count()
    cancelled = Task.query.filter_by(status='cancelled').count()

    all_tasks = Task.query.all()
    overdue_count = 0
    for t in all_tasks:
        if t.is_overdue():
            overdue_count += 1

    stats = {
        'total': total,
        'pending': pending,
        'in_progress': in_progress,
        'done': done,
        'cancelled': cancelled,
        'overdue': overdue_count,
        'completion_rate': round((done / total) * 100, 2) if total > 0 else 0
    }

    return jsonify(stats), 200
