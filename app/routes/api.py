from flask import Blueprint, jsonify, request
from app.models import MenuItem, Category

api = Blueprint('api', __name__)


@api.route('/menu')
def menu_items():
    cat_id = request.args.get('category', type=int)
    q = MenuItem.query.filter_by(is_available=True)
    if cat_id:
        q = q.filter_by(category_id=cat_id)
    return jsonify([i.to_dict() for i in q.all()])


@api.route('/categories')
def categories():
    cats = Category.query.order_by(Category.sort_order).all()
    return jsonify([{'id': c.id, 'name': c.name, 'icon': c.icon} for c in cats])
