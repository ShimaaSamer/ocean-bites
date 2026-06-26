#!/usr/bin/env python3
"""
seed_menu.py — Ocean Dine Menu Seeder
Fetches real seafood images from Unsplash and seeds the database.

Usage:
  python seed_menu.py

Set UNSPLASH_ACCESS_KEY in .env for real images.
Falls back to curated Unsplash URLs if no key is provided.
"""

import os
import sys
import requests
from dotenv import load_dotenv

load_dotenv()

# ── Curated fallback images (no API key needed) ──────────────────
FALLBACK_IMAGES = {
    'Fish': [
        'https://images.unsplash.com/photo-1467003909585-2f8a72700288?w=600&q=80',
        'https://images.unsplash.com/photo-1559410545-0bdcd187e0a6?w=600&q=80',
        'https://images.unsplash.com/photo-1615361200141-f45040f367be?w=600&q=80',
        'https://images.unsplash.com/photo-1519708227418-c8fd9a32b7a2?w=600&q=80',
    ],
    'Shrimp': [
        'https://images.unsplash.com/photo-1565680018434-b513d5e5fd47?w=600&q=80',
        'https://images.unsplash.com/photo-1625943553852-781c6a5a5b3e?w=600&q=80',
        'https://images.unsplash.com/photo-1606850780572-601bbb867081?w=600&q=80',
    ],
    'Calamari': [
        'https://images.unsplash.com/photo-1604909052743-94e838986d24?w=600&q=80',
        'https://images.unsplash.com/photo-1534422298391-e4f8c172dddb?w=600&q=80',
    ],
    'Platters': [
        'https://images.unsplash.com/photo-1498654200943-1088dd4438ae?w=600&q=80',
        'https://images.unsplash.com/photo-1414235077428-338989a2e8c0?w=600&q=80',
        'https://images.unsplash.com/photo-1504674900247-0877df9cc836?w=600&q=80',
    ],
    'Drinks': [
        'https://images.unsplash.com/photo-1544145945-f90425340c7e?w=600&q=80',
        'https://images.unsplash.com/photo-1495474472287-4d71bcdd2085?w=600&q=80',
    ],
}

MENU_DATA = [
    # ── Fish ──────────────────────────────────────────────────────
    {
        'category': 'Fish', 'featured': True,
        'name': 'Pan-Seared Atlantic Salmon',
        'description': 'Wild-caught Atlantic salmon pan-seared to perfection with lemon butter, fresh dill, capers, and roasted asparagus.',
        'price': 32.99, 'prep_time': 22,
        'ingredients': 'Atlantic Salmon, Lemon Butter, Fresh Dill, Capers, Asparagus, Sea Salt',
        'query': 'seared salmon dish restaurant',
    },
    {
        'category': 'Fish', 'featured': True,
        'name': 'Whole Grilled Sea Bass',
        'description': 'Mediterranean sea bass grilled whole over charcoal, served with herb salsa verde, grilled lemon, and seasonal vegetables.',
        'price': 38.99, 'prep_time': 30,
        'ingredients': 'Sea Bass, Salsa Verde, Lemon, Rosemary, Thyme, Garlic, Olive Oil',
        'query': 'grilled whole fish seafood',
    },
    {
        'category': 'Fish',
        'name': 'Blackened Mahi-Mahi Tacos',
        'description': 'Cajun-spiced mahi-mahi in warm corn tortillas with mango slaw, avocado crema, and jalapeño lime sauce.',
        'price': 24.99, 'prep_time': 18,
        'ingredients': 'Mahi-Mahi, Corn Tortillas, Mango, Avocado, Jalapeño, Lime, Cilantro',
        'query': 'fish tacos restaurant',
    },
    {
        'category': 'Fish',
        'name': 'Alaskan Halibut Fillet',
        'description': 'Certified sustainable Alaskan halibut with truffle mashed potatoes, beurre blanc, and microgreen salad.',
        'price': 41.99, 'prep_time': 28,
        'ingredients': 'Halibut, Truffle, Potato, Beurre Blanc, Cream, Microgreens',
        'query': 'halibut fillet fine dining',
    },
    {
        'category': 'Fish',
        'name': 'Crispy Flounder Meunière',
        'description': 'Delicate flounder lightly dusted in seasoned flour, pan-fried golden brown, finished with brown butter and parsley.',
        'price': 28.99, 'prep_time': 20,
        'ingredients': 'Flounder, Brown Butter, Parsley, Capers, Lemon, Flour',
        'query': 'crispy fish fillet plate',
    },

    # ── Shrimp ────────────────────────────────────────────────────
    {
        'category': 'Shrimp', 'featured': True,
        'name': 'Tiger Prawn Scampi',
        'description': 'Jumbo tiger prawns sautéed in white wine, garlic butter, and fresh herbs, served over al dente linguine.',
        'price': 29.99, 'prep_time': 20,
        'ingredients': 'Tiger Prawns, Linguine, White Wine, Garlic, Butter, Parsley, Lemon',
        'query': 'shrimp scampi pasta plate',
    },
    {
        'category': 'Shrimp',
        'name': 'Coconut Curry Shrimp',
        'description': 'Gulf shrimp simmered in rich Thai coconut curry with lemongrass, kaffir lime, and jasmine rice.',
        'price': 26.99, 'prep_time': 25,
        'ingredients': 'Gulf Shrimp, Coconut Milk, Thai Curry, Lemongrass, Kaffir Lime, Jasmine Rice',
        'query': 'coconut curry shrimp dish',
    },
    {
        'category': 'Shrimp',
        'name': 'Grilled Shrimp Skewers',
        'description': 'Marinated in lemon, garlic, and Mediterranean herbs, grilled over wood fire, served with tzatziki and warm pita.',
        'price': 22.99, 'prep_time': 15,
        'ingredients': 'Large Shrimp, Lemon, Garlic, Herbs, Pita, Tzatziki',
        'query': 'grilled shrimp skewers bbq',
    },
    {
        'category': 'Shrimp',
        'name': 'Spicy Cajun Shrimp Bowl',
        'description': 'Bold Cajun-spiced shrimp over dirty rice with andouille sausage, bell peppers, and remoulade sauce.',
        'price': 24.99, 'prep_time': 22,
        'ingredients': 'Shrimp, Cajun Spice, Rice, Andouille Sausage, Bell Peppers, Remoulade',
        'query': 'cajun shrimp bowl rice',
    },

    # ── Calamari ──────────────────────────────────────────────────
    {
        'category': 'Calamari', 'featured': True,
        'name': 'Crispy Fried Calamari',
        'description': 'Tender calamari rings lightly battered in seasoned breadcrumbs, flash-fried and served with marinara and aioli.',
        'price': 18.99, 'prep_time': 12,
        'ingredients': 'Calamari, Breadcrumbs, Egg, Flour, Marinara, Aioli, Lemon',
        'query': 'fried calamari rings plate',
    },
    {
        'category': 'Calamari',
        'name': 'Grilled Calamari al Forno',
        'description': 'Whole baby squid scored and grilled, dressed with chili, lemon zest, olive oil, and fresh parsley.',
        'price': 21.99, 'prep_time': 18,
        'ingredients': 'Baby Squid, Chili, Lemon, Olive Oil, Parsley, Sea Salt',
        'query': 'grilled squid calamari mediterranean',
    },
    {
        'category': 'Calamari',
        'name': 'Calamari Ink Risotto',
        'description': 'Creamy Carnaroli risotto cooked in squid ink with tender calamari, finished with aged Parmesan and crispy pancetta.',
        'price': 27.99, 'prep_time': 35,
        'ingredients': 'Squid Ink, Carnaroli Rice, Calamari, Parmesan, Pancetta, White Wine',
        'query': 'squid ink risotto seafood',
    },

    # ── Platters ──────────────────────────────────────────────────
    {
        'category': 'Platters', 'featured': True,
        'name': 'Grand Ocean Platter for Two',
        'description': 'A magnificent spread: whole crab, oysters, shrimp cocktail, salmon gravlax, and sea scallops with three sauces.',
        'price': 89.99, 'prep_time': 35,
        'ingredients': 'Crab, Oysters, Shrimp, Salmon, Scallops, Cocktail Sauce, Mignonette, Aioli',
        'query': 'seafood platter restaurant luxury',
    },
    {
        'category': 'Platters',
        'name': 'Lobster & Crab Feast',
        'description': 'Half Maine lobster and Dungeness crab served with drawn butter, corn on the cob, and red potatoes.',
        'price': 72.99, 'prep_time': 40,
        'ingredients': 'Maine Lobster, Dungeness Crab, Drawn Butter, Corn, Potatoes, Old Bay',
        'query': 'lobster crab seafood feast',
    },
    {
        'category': 'Platters',
        'name': 'Raw Bar Selection',
        'description': 'Pristine selection of East Coast oysters, littleneck clams, and fresh ceviche on crushed ice with classic accompaniments.',
        'price': 54.99, 'prep_time': 15,
        'ingredients': 'Oysters, Clams, Ceviche, Mignonette, Cocktail Sauce, Lemon, Horseradish',
        'query': 'oysters raw bar seafood',
    },
    {
        'category': 'Platters',
        'name': 'Fisherman\'s Basket',
        'description': 'Golden fried assortment of cod, shrimp, calamari, and crab cakes with house fries and coleslaw.',
        'price': 34.99, 'prep_time': 20,
        'ingredients': 'Cod, Shrimp, Calamari, Crab Cakes, Fries, Coleslaw, Tartar Sauce',
        'query': 'fried seafood basket platter',
    },

    # ── Drinks ────────────────────────────────────────────────────
    {
        'category': 'Drinks',
        'name': 'Ocean Breeze Cocktail',
        'description': 'Our signature: fresh cucumber, lime, gin, elderflower liqueur, and sparkling water with a salt rim. Refreshing perfection.',
        'price': 14.99, 'prep_time': 5,
        'ingredients': 'Gin, Cucumber, Lime, Elderflower, Sparkling Water, Salt',
        'query': 'craft cocktail bar refreshing',
    },
    {
        'category': 'Drinks',
        'name': 'Chardonnay by the Glass',
        'description': 'Curated Burgundy Chardonnay — perfectly paired with our seafood dishes. Crisp, mineral, with hints of lemon and green apple.',
        'price': 12.99, 'prep_time': 2,
        'ingredients': 'Chardonnay, Burgundy',
        'query': 'white wine glass chardonnay',
    },
    {
        'category': 'Drinks',
        'name': 'Mango Passion Mocktail',
        'description': 'Tropical mango, passion fruit, fresh lime, and ginger ale over crushed ice. A refreshing non-alcoholic option.',
        'price': 8.99, 'prep_time': 3,
        'ingredients': 'Mango, Passion Fruit, Lime, Ginger Ale, Mint, Ice',
        'query': 'tropical mocktail drink',
    },
]


def get_image_url(query: str, category: str, index: int, unsplash_key: str) -> str:
    """Fetch image from Unsplash API or fall back to curated URLs."""
    if unsplash_key:
        try:
            res = requests.get(
                'https://api.unsplash.com/search/photos',
                params={'query': query, 'per_page': 3, 'orientation': 'landscape'},
                headers={'Authorization': f'Client-ID {unsplash_key}'},
                timeout=5
            )
            if res.status_code == 200:
                results = res.json().get('results', [])
                if results:
                    return results[0]['urls']['regular']
        except Exception as e:
            print(f'  [Unsplash API error] {e}')

    # Fallback to curated images
    imgs = FALLBACK_IMAGES.get(category, list(FALLBACK_IMAGES.values())[0])
    return imgs[index % len(imgs)]


def seed():
    # Import inside function to use app context
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from app import create_app, db
    from app.models import Category, MenuItem

    app = create_app()
    unsplash_key = os.environ.get('UNSPLASH_ACCESS_KEY', '')

    if unsplash_key:
        print(f'🔑 Using Unsplash API key: {unsplash_key[:8]}...')
    else:
        print('⚠️  No UNSPLASH_ACCESS_KEY found — using curated fallback images.')
        print('   Get a free key at https://unsplash.com/developers\n')

    with app.app_context():
        # Clear existing items
        print('🗑️  Clearing existing menu items...')
        MenuItem.query.delete()
        db.session.commit()

        category_counters = {}
        created = 0

        for item_data in MENU_DATA:
            cat_name = item_data['category']
            cat = Category.query.filter_by(name=cat_name).first()
            if not cat:
                print(f'  ⚠️  Category "{cat_name}" not found, skipping.')
                continue

            idx = category_counters.get(cat_name, 0)
            category_counters[cat_name] = idx + 1

            print(f'  📷 Fetching image for: {item_data["name"]}...')
            image_url = get_image_url(item_data['query'], cat_name, idx, unsplash_key)

            item = MenuItem(
                name=item_data['name'],
                description=item_data['description'],
                price=item_data['price'],
                image_url=image_url,
                category_id=cat.id,
                is_featured=item_data.get('featured', False),
                ingredients=item_data.get('ingredients', ''),
                prep_time=item_data.get('prep_time', 20),
                is_available=True,
            )
            db.session.add(item)
            created += 1
            print(f'  ✅ {item_data["name"]} — ${item_data["price"]}')

        db.session.commit()
        print(f'\n🌊 Done! {created} menu items seeded successfully.')
        print('   Visit http://localhost:5000 to see your restaurant!\n')


if __name__ == '__main__':
    seed()
