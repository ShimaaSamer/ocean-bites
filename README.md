# 🌊 Ocean Dine — Premium Seafood Restaurant Web App

A production-ready Flask web application for a luxury seafood restaurant, featuring online ordering, table reservations, an admin dashboard, dark mode, and real food photography from Unsplash.

---

## 📸 Features

| Feature | Details |
|---|---|
| 🏠 Home Page | Hero, featured dishes, about preview, CTA, testimonials, map |
| 🍽️ Menu Page | Category filter, dish cards, real food images, add to cart |
| 🦐 Dish Detail | Ingredients, related dishes, quantity selector |
| 📅 Reservations | Full booking form, DB storage, email confirmation |
| 🛒 Cart & Checkout | Session cart, delivery/pickup toggle, order placement |
| 👤 Auth System | Signup, login, profile with order history |
| 🔐 Admin Dashboard | Menu CRUD, reservation management, order status updates |
| 🌙 Dark Mode | CSS variables, localStorage persistence, toggle button |
| 📧 Email | Reservation & order confirmation via Flask-Mail |
| 🗺️ Sitemap | Auto-generated `/sitemap.xml` for SEO |
| 🔒 Security | CSRF protection, bcrypt hashing, .env secrets |

---

## 🚀 Quick Start

### 1. Clone & Setup

```bash
git clone https://github.com/yourname/ocean-dine.git
cd ocean-dine

# Create virtual environment
python -m venv venv
source venv/bin/activate        # macOS/Linux
venv\Scripts\activate           # Windows

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure Environment

```bash
cp .env.example .env
```

Edit `.env`:

```env
SECRET_KEY=your-very-secure-random-key-here
DATABASE_URL=sqlite:///seafood.db

# Optional: Get free key at https://unsplash.com/developers
UNSPLASH_ACCESS_KEY=your_unsplash_key

# Optional: Email (Gmail App Password)
MAIL_USERNAME=you@gmail.com
MAIL_PASSWORD=your_app_password

# Admin login credentials
ADMIN_EMAIL=admin@oceandine.com
ADMIN_PASSWORD=Admin@123
```

### 3. Initialize & Seed

```bash
# The database is auto-created on first run
python run.py

# In a separate terminal — seed the menu with real images:
python seed_menu.py
```

### 4. Visit Your Restaurant

| URL | Description |
|---|---|
| http://localhost:5000 | Public site |
| http://localhost:5000/admin | Admin dashboard |
| http://localhost:5000/auth/login | User login |

**Default admin:** `admin@oceandine.com` / `Admin@123`

---

## 📁 Project Structure

```
ocean-dine/
├── run.py                    # App entry point
├── seed_menu.py              # Menu seeder with image API
├── gunicorn.conf.py          # Production server config
├── Procfile                  # Render/Railway deployment
├── requirements.txt
├── .env.example
├── .gitignore
└── app/
    ├── __init__.py           # App factory, extensions
    ├── models/
    │   └── __init__.py       # User, MenuItem, Category, Reservation, Order, OrderItem
    ├── routes/
    │   ├── main.py           # Public pages, cart API, sitemap
    │   ├── auth.py           # Signup, login, logout, profile
    │   ├── admin.py          # Admin dashboard, menu CRUD, orders, reservations
    │   └── api.py            # JSON API endpoints
    ├── utils/
    │   └── email.py          # Email confirmation helpers
    ├── static/
    │   ├── css/
    │   │   └── style.css     # Full design system (light + dark)
    │   ├── js/
    │   │   └── main.js       # Theme, cart, animations, admin utilities
    │   └── robots.txt
    └── templates/
        ├── base.html         # Master layout: navbar, footer, flash messages
        ├── main/
        │   ├── index.html    # Home page
        │   ├── menu.html     # Menu with category filter
        │   ├── dish_detail.html
        │   ├── reserve.html
        │   ├── reserve_success.html
        │   ├── cart.html
        │   ├── checkout.html
        │   ├── order_confirm.html
        │   ├── about.html
        │   └── contact.html
        ├── auth/
        │   ├── login.html
        │   ├── signup.html
        │   └── profile.html
        └── admin/
            ├── base_admin.html
            ├── dashboard.html
            ├── menu_list.html
            ├── menu_form.html
            ├── reservations.html
            └── orders.html
```

---

## 🎨 Design System

### Color Palette

```css
--navy:   #0B1D2A   /* Deep backgrounds */
--ocean:  #0E4D64   /* Primary brand */
--sea:    #137177   /* Accents */
--sand:   #F4EDE4   /* Light bg */
--coral:  #FF6B5C   /* CTAs, highlights */
```

### Typography
- **Headings:** Playfair Display (luxury serif)
- **Body:** Open Sans (clean, readable)

### Dark Mode
Toggle via navbar moon/sun button. Preference saved to `localStorage`.

---

## 🔐 Admin Panel

Visit `/admin` and log in with your admin credentials.

### Menu Management
- Add/edit/delete menu items with image preview
- Mark items as featured or unavailable
- Assign categories and prep times

### Reservations
- View all bookings with filters (pending/confirmed/cancelled)
- One-click status updates via AJAX

### Orders
- Real-time status pipeline: pending → preparing → ready → delivered
- See full order contents and customer details

---

## 📧 Email Setup (Gmail)

1. Enable 2FA on your Google account
2. Generate an App Password: Google Account → Security → App Passwords
3. Add to `.env`:
   ```
   MAIL_USERNAME=you@gmail.com
   MAIL_PASSWORD=xxxx xxxx xxxx xxxx
   ```

---

## 🖼️ Real Food Images

```bash
# With Unsplash API key (recommended):
UNSPLASH_ACCESS_KEY=your_key python seed_menu.py

# Without key — uses curated Unsplash URLs:
python seed_menu.py
```

The seeder populates **19 menu items** across 5 categories with real seafood photography.

---

## 🚀 Deployment

### Option A: Render (Recommended — Free tier)

1. Push to GitHub
2. Go to [render.com](https://render.com) → New Web Service
3. Connect your repo
4. Set Build Command: `pip install -r requirements.txt`
5. Set Start Command: `gunicorn run:app -c gunicorn.conf.py`
6. Add Environment Variables from your `.env`
7. For PostgreSQL: Add a Render Postgres database and set `DATABASE_URL`

### Option B: Railway

1. Push to GitHub
2. Go to [railway.app](https://railway.app) → New Project → Deploy from GitHub
3. Add PostgreSQL plugin
4. Set environment variables
5. Railway auto-detects the `Procfile`

### Option C: VPS (Ubuntu)

```bash
# Install dependencies
sudo apt update && sudo apt install python3-pip python3-venv nginx -y

# Clone & setup
git clone https://github.com/yourname/ocean-dine /var/www/oceandine
cd /var/www/oceandine
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env && nano .env   # Fill in your values
python seed_menu.py

# Run with Gunicorn
gunicorn run:app -c gunicorn.conf.py --daemon

# Nginx reverse proxy (create /etc/nginx/sites-available/oceandine):
# server {
#     listen 80;
#     server_name yourdomain.com;
#     location / { proxy_pass http://127.0.0.1:8000; }
# }
```

### Switch to PostgreSQL

```bash
pip install psycopg2-binary
# In .env:
DATABASE_URL=postgresql://user:password@host:5432/dbname
```

---

## 🔒 Security Checklist

- [x] CSRF protection on all forms (Flask-WTF)
- [x] Bcrypt password hashing
- [x] Admin route protection (`@admin_required`)
- [x] Login required for protected routes
- [x] `.env` excluded from git
- [ ] Set `FLASK_ENV=production` in prod
- [ ] Use HTTPS (Render/Railway handle this automatically)
- [ ] Rotate `SECRET_KEY` before deploying

---

## 🧪 Development Tips

```bash
# Run in debug mode
FLASK_DEBUG=1 python run.py

# Reset and re-seed the database
rm instance/seafood.db
python run.py          # recreates tables + admin
python seed_menu.py    # repopulates menu

# Test admin panel
# Login: admin@oceandine.com / Admin@123
```

---

## 📄 License

MIT — free to use for personal and commercial projects.

---

*Built with 🌊 Flask · SQLAlchemy · Playfair Display · Unsplash*
