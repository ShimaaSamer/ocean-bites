from flask import Blueprint, render_template, request, redirect, url_for, flash, session, jsonify, Response
from app import db
from app.models import MenuItem, Category, Reservation, Order, OrderItem
from datetime import datetime, date
import json

main = Blueprint('main', __name__)


@main.route('/')
def index():
    featured = MenuItem.query.filter_by(is_featured=True, is_available=True).limit(6).all()
    categories = Category.query.order_by(Category.sort_order).all()
    return render_template('main/index.html', featured=featured, categories=categories)


@main.route('/menu')
def menu():
    categories = Category.query.order_by(Category.sort_order).all()
    cat_id = request.args.get('category', type=int)
    if cat_id:
        items = MenuItem.query.filter_by(category_id=cat_id, is_available=True).all()
        active_cat = cat_id
    else:
        items = MenuItem.query.filter_by(is_available=True).all()
        active_cat = None
    return render_template('main/menu.html', categories=categories, items=items, active_cat=active_cat)


@main.route('/menu/<int:item_id>')
def dish_detail(item_id):
    item = MenuItem.query.get_or_404(item_id)
    related = MenuItem.query.filter_by(category_id=item.category_id, is_available=True)\
        .filter(MenuItem.id != item_id).limit(4).all()
    return render_template('main/dish_detail.html', item=item, related=related)


@main.route('/reserve', methods=['GET', 'POST'])
def reserve():
    if request.method == 'POST':
        name = request.form.get('name')
        phone = request.form.get('phone')
        email = request.form.get('email')
        guests = request.form.get('guests', type=int)
        date_str = request.form.get('date')
        time_str = request.form.get('time')
        notes = request.form.get('notes')

        res_date = datetime.strptime(date_str, '%Y-%m-%d').date()
        res_time = datetime.strptime(time_str, '%H:%M').time()

        reservation = Reservation(
            name=name, phone=phone, email=email,
            guests=guests, date=res_date, time=res_time, notes=notes
        )
        db.session.add(reservation)
        db.session.commit()

        # Try send email
        try:
            from app.utils.email import send_reservation_confirmation
            if email:
                send_reservation_confirmation(reservation)
        except Exception:
            pass

        flash('Reservation confirmed! We\'ll see you soon.', 'success')
        return redirect(url_for('main.reserve_success', id=reservation.id))

    return render_template('main/reserve.html', today=date.today().isoformat())


@main.route('/reserve/success/<int:id>')
def reserve_success(id):
    reservation = Reservation.query.get_or_404(id)
    return render_template('main/reserve_success.html', reservation=reservation)


@main.route('/order')
def order():
    cart = session.get('cart', [])
    return render_template('main/order.html', cart=cart)


@main.route('/cart')
def cart():
    cart_items = session.get('cart', [])
    total = sum(item['price'] * item['qty'] for item in cart_items)
    return render_template('main/cart.html', cart=cart_items, total=total)


@main.route('/checkout', methods=['GET', 'POST'])
def checkout():
    cart_items = session.get('cart', [])
    if not cart_items:
        flash('Your cart is empty.', 'warning')
        return redirect(url_for('main.menu'))

    total = sum(item['price'] * item['qty'] for item in cart_items)

    if request.method == 'POST':
        from flask_login import current_user
        name = request.form.get('name')
        phone = request.form.get('phone')
        address = request.form.get('address')
        notes = request.form.get('notes')
        order_type = request.form.get('order_type', 'delivery')

        order = Order(
            name=name, phone=phone, address=address, notes=notes,
            order_type=order_type, total=total,
            user_id=current_user.id if current_user.is_authenticated else None
        )
        db.session.add(order)
        db.session.flush()

        for ci in cart_items:
            oi = OrderItem(
                order_id=order.id,
                menu_item_id=ci['id'],
                quantity=ci['qty'],
                price=ci['price']
            )
            db.session.add(oi)

        db.session.commit()
        session.pop('cart', None)

        try:
            from app.utils.email import send_order_confirmation
            send_order_confirmation(order)
        except Exception:
            pass

        return redirect(url_for('main.order_confirm', id=order.id))

    return render_template('main/checkout.html', cart=cart_items, total=total)


@main.route('/order/confirm/<int:id>')
def order_confirm(id):
    order = Order.query.get_or_404(id)
    return render_template('main/order_confirm.html', order=order)


@main.route('/about')
def about():
    return render_template('main/about.html')


@main.route('/contact', methods=['GET', 'POST'])
def contact():
    if request.method == 'POST':
        flash('Message sent! We\'ll get back to you shortly.', 'success')
        return redirect(url_for('main.contact'))
    return render_template('main/contact.html')


# ── Sitemap ───────────────────────────────────────────────────────────────────

@main.route('/sitemap.xml')
def sitemap():
    host = request.host_url.rstrip('/')
    items = MenuItem.query.filter_by(is_available=True).all()
    static_urls = [
        ('/', '1.0', 'daily'), ('/menu', '0.9', 'daily'),
        ('/reserve', '0.8', 'weekly'), ('/about', '0.7', 'monthly'),
        ('/contact', '0.6', 'monthly'),
    ]
    xml = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for path, priority, freq in static_urls:
        xml.append(f'  <url><loc>{host}{path}</loc><changefreq>{freq}</changefreq><priority>{priority}</priority></url>')
    for item in items:
        xml.append(f'  <url><loc>{host}/menu/{item.id}</loc><changefreq>weekly</changefreq><priority>0.6</priority></url>')
    xml.append('</urlset>')
    return Response('\n'.join(xml), mimetype='application/xml')


# ── Cart API ──────────────────────────────────────────────────────────────────

@main.route('/cart/add', methods=['POST'])
def cart_add():
    data = request.get_json()
    item = MenuItem.query.get_or_404(data['id'])
    cart = session.get('cart', [])
    for ci in cart:
        if ci['id'] == item.id:
            ci['qty'] += data.get('qty', 1)
            session['cart'] = cart
            return jsonify({'ok': True, 'count': sum(i['qty'] for i in cart)})
    cart.append({'id': item.id, 'name': item.name, 'price': item.price,
                 'image': item.image_url, 'qty': data.get('qty', 1)})
    session['cart'] = cart
    return jsonify({'ok': True, 'count': sum(i['qty'] for i in cart)})


@main.route('/cart/remove', methods=['POST'])
def cart_remove():
    data = request.get_json()
    cart = [i for i in session.get('cart', []) if i['id'] != data['id']]
    session['cart'] = cart
    return jsonify({'ok': True, 'count': sum(i['qty'] for i in cart)})


@main.route('/cart/count')
def cart_count():
    cart = session.get('cart', [])
    return jsonify({'count': sum(i['qty'] for i in cart)})
