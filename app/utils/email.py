from flask_mail import Message
from app import mail
from flask import current_app


def send_reservation_confirmation(reservation):
    try:
        msg = Message(
            subject='Reservation Confirmed – Ocean Dine',
            recipients=[reservation.email],
            html=f"""
            <h2>Your Reservation is Confirmed! 🌊</h2>
            <p>Hi <strong>{reservation.name}</strong>,</p>
            <p>We look forward to seeing you:</p>
            <ul>
                <li><strong>Date:</strong> {reservation.date.strftime('%B %d, %Y')}</li>
                <li><strong>Time:</strong> {reservation.time.strftime('%I:%M %p')}</li>
                <li><strong>Guests:</strong> {reservation.guests}</li>
            </ul>
            <p>If you need to change your reservation, please call us at (555) 123-4567.</p>
            <p>See you soon!</p>
            <p><em>Ocean Dine Team</em></p>
            """
        )
        mail.send(msg)
    except Exception as e:
        current_app.logger.error(f"Email error: {e}")


def send_order_confirmation(order):
    try:
        items_html = ''.join(
            f"<li>{oi.menu_item.name} x{oi.quantity} — ${oi.price * oi.quantity:.2f}</li>"
            for oi in order.items
        )
        msg = Message(
            subject=f'Order Confirmed #{order.id} – Ocean Dine',
            recipients=[order.name],
            html=f"""
            <h2>Order Received! 🦐</h2>
            <p>Hi <strong>{order.name}</strong>, your order is being prepared.</p>
            <ul>{items_html}</ul>
            <p><strong>Total: ${order.total:.2f}</strong></p>
            <p>Order type: {order.order_type.title()}</p>
            """
        )
        mail.send(msg)
    except Exception as e:
        current_app.logger.error(f"Email error: {e}")
