from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from functools import wraps
from app import db
from app.models import MenuItem, Category, Reservation, Order, User

admin = Blueprint('admin', __name__)


def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            flash('Admin access required.', 'danger')
            return redirect(url_for('main.index'))
        return f(*args, **kwargs)
    return decorated


@admin.route('/')
@login_required
@admin_required
def dashboard():
    stats = {
        'menu_items': MenuItem.query.count(),
        'reservations': Reservation.query.filter_by(status='pending').count(),
        'orders': Order.query.filter_by(status='pending').count(),
        'users': User.query.filter_by(is_admin=False).count(),
    }
    recent_orders = Order.query.order_by(Order.created_at.desc()).limit(5).all()
    recent_reservations = Reservation.query.order_by(Reservation.created_at.desc()).limit(5).all()
    return render_template('admin/dashboard.html', stats=stats,
                           recent_orders=recent_orders, recent_reservations=recent_reservations)


# ── Menu Management ───────────────────────────────────────────────────────────

@admin.route('/menu')
@login_required
@admin_required
def menu_list():
    items = MenuItem.query.join(Category).order_by(Category.sort_order, MenuItem.name).all()
    return render_template('admin/menu_list.html', items=items)


@admin.route('/menu/add', methods=['GET', 'POST'])
@login_required
@admin_required
def menu_add():
    categories = Category.query.order_by(Category.sort_order).all()
    if request.method == 'POST':
        item = MenuItem(
            name=request.form['name'],
            description=request.form['description'],
            price=float(request.form['price']),
            image_url=request.form.get('image_url'),
            category_id=int(request.form['category_id']),
            is_featured=bool(request.form.get('is_featured')),
            ingredients=request.form.get('ingredients'),
            prep_time=int(request.form.get('prep_time', 20)),
        )
        db.session.add(item)
        db.session.commit()
        flash('Menu item added!', 'success')
        return redirect(url_for('admin.menu_list'))
    return render_template('admin/menu_form.html', item=None, categories=categories)


@admin.route('/menu/<int:id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def menu_edit(id):
    item = MenuItem.query.get_or_404(id)
    categories = Category.query.order_by(Category.sort_order).all()
    if request.method == 'POST':
        item.name = request.form['name']
        item.description = request.form['description']
        item.price = float(request.form['price'])
        item.image_url = request.form.get('image_url')
        item.category_id = int(request.form['category_id'])
        item.is_featured = bool(request.form.get('is_featured'))
        item.ingredients = request.form.get('ingredients')
        item.prep_time = int(request.form.get('prep_time', 20))
        item.is_available = bool(request.form.get('is_available'))
        db.session.commit()
        flash('Menu item updated!', 'success')
        return redirect(url_for('admin.menu_list'))
    return render_template('admin/menu_form.html', item=item, categories=categories)


@admin.route('/menu/<int:id>/delete', methods=['POST'])
@login_required
@admin_required
def menu_delete(id):
    item = MenuItem.query.get_or_404(id)
    db.session.delete(item)
    db.session.commit()
    flash('Item deleted.', 'info')
    return redirect(url_for('admin.menu_list'))


# ── Reservations ──────────────────────────────────────────────────────────────

@admin.route('/reservations')
@login_required
@admin_required
def reservations():
    status = request.args.get('status', 'all')
    q = Reservation.query.order_by(Reservation.date.desc(), Reservation.time.desc())
    if status != 'all':
        q = q.filter_by(status=status)
    reservations = q.all()
    return render_template('admin/reservations.html', reservations=reservations, status=status)


@admin.route('/reservations/<int:id>/status', methods=['POST'])
@login_required
@admin_required
def reservation_status(id):
    res = Reservation.query.get_or_404(id)
    res.status = request.form.get('status')
    db.session.commit()
    return jsonify({'ok': True})


# ── Orders ────────────────────────────────────────────────────────────────────

@admin.route('/orders')
@login_required
@admin_required
def orders():
    status = request.args.get('status', 'all')
    q = Order.query.order_by(Order.created_at.desc())
    if status != 'all':
        q = q.filter_by(status=status)
    orders = q.all()
    return render_template('admin/orders.html', orders=orders, status=status)


@admin.route('/orders/<int:id>/status', methods=['POST'])
@login_required
@admin_required
def order_status(id):
    order = Order.query.get_or_404(id)
    order.status = request.form.get('status')
    db.session.commit()
    return jsonify({'ok': True})
