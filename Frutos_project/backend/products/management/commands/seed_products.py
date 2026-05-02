"""
Management command: seed_products

Imports all 8 products from src/app/data/products.js into the database.
Safe to run multiple times — uses get_or_create so it won't duplicate.

Usage:
    python manage.py seed_products
"""

from django.core.management.base import BaseCommand
from products.models import Producer, Product, ProductImage


# ── Seed data (mirrors src/app/data/products.js exactly) ─────────────────────

PRODUCERS = {
    'Hacienda del Sol': {
        'quote': (
            '"We practice sustainable farming techniques that have been passed down '
            'through three generations in the Almería province, focusing on water '
            'conservation and soil health."'
        )
    },
    'Rancho Verde': {
        'quote': (
            '"Our family has grown avocados for 40 years. We believe in farming in '
            'harmony with nature — no shortcuts, just patience and care."'
        )
    },
    'Serra dei Fiori': {
        'quote': (
            '"Liguria\'s microclimate is unique. Our greenhouses capture that magic '
            '— basil grown here develops an intensity you simply can\'t replicate '
            'elsewhere."'
        )
    },
    'Highland Harvest Co.': {
        'quote': (
            '"We work with foragers who know every inch of these hills. It\'s slow, '
            'seasonal work — but the flavour is incomparable."'
        )
    },
    'Finca La Paloma': {
        'quote': (
            '"Huelva strawberries have been our family\'s pride for three generations. '
            'Every berry is hand-picked at dawn when the fruit is at its freshest."'
        )
    },
    'Huerta La Vega': {
        'quote': (
            '"Murcia\'s year-round sunshine makes our spinach consistently sweet and '
            'tender. We cut to order every morning."'
        )
    },
    'Les Herbes du Midi': {
        'quote': (
            '"We harvest only from wild plants that have grown for decades. You can '
            'smell the difference the moment you open the pack."'
        )
    },
    'Zumos La Naranjera': {
        'quote': (
            '"We press every bottle to order. Valencia\'s oranges are the finest in '
            'the world — we simply get out of the way and let the fruit do the talking."'
        )
    },
}

PRODUCTS = [
    {
        'id': 1,
        'name': 'Organic Heirloom Tomatoes',
        'category': 'Vegetables',
        'badge': 'VEGETABLES',
        'badge_color': 'bg-emerald-600 text-white',
        'origin': 'Andalusia',
        'on_sale': False,
        'unit': '1kg bag (approx. 4-5 pcs)',
        'price': 4.20,
        'old_price': None,
        'in_stock': True,
        'rating': 4.6,
        'reviews': 84,
        'image_url': 'https://images.unsplash.com/photo-1546094096-0df4bcaaa337?w=500&auto=format&fit=crop',
        'extra_image_urls': [
            'https://images.unsplash.com/photo-1601004890657-14659e498fde?w=800&auto=format&fit=crop',
            'https://images.unsplash.com/photo-1592924357228-91a4daadcfea?w=800&auto=format&fit=crop',
            'https://images.unsplash.com/photo-1607305387299-a3d9611cd469?w=800&auto=format&fit=crop',
        ],
        'description': (
            'Our Organic Heirloom Tomatoes are hand-selected at the peak of ripeness '
            'in the sun-drenched fields of Andalusia. Known for their rich, complex '
            'flavour and jewel-bright colours, these tomatoes bring a taste of the '
            'Mediterranean to your table.'
        ),
        'short_desc': (
            "Rich, complex flavour with brilliant colour. Hand-selected from Andalusia's "
            "finest organic groves."
        ),
        'key_features': ['Certified organic', 'Hand-sorted for quality', 'Non-GMO & pesticide-free'],
        'best_used_for': ['Fresh salads & gazpacho', 'Bruschetta & antipasti', 'Slow-roasted sauces'],
        'notes': 'Earthy, Sweet, Umami',
        'texture': 'Juicy, Fleshy',
        'producer_name': 'Hacienda del Sol',
        'related_ids': [2, 6, 3],
    },
    {
        'id': 2,
        'name': 'Haas Avocados',
        'category': 'Fruits',
        'badge': 'FRUITS',
        'badge_color': 'bg-emerald-600 text-white',
        'origin': 'Mexico',
        'on_sale': True,
        'unit': 'sold individually',
        'price': 3.20,
        'old_price': 5.00,
        'in_stock': True,
        'rating': 4.8,
        'reviews': 210,
        'image_url': 'https://images.unsplash.com/photo-1523049673857-eb18f1d7b578?w=500&auto=format&fit=crop',
        'extra_image_urls': [
            'https://images.unsplash.com/photo-1601039641847-7857b994d704?w=800&auto=format&fit=crop',
            'https://images.unsplash.com/photo-1619566636858-adf3ef46400b?w=800&auto=format&fit=crop',
            'https://images.unsplash.com/photo-1530062845289-9109b2c9c868?w=800&auto=format&fit=crop',
        ],
        'description': (
            'Creamy, rich Haas Avocados sourced directly from family-run farms in '
            'Michoacán, Mexico. Each avocado is carefully selected at the right stage '
            'of ripeness and air-freighted to preserve its buttery texture and nutty flavour.'
        ),
        'short_desc': 'Buttery, nutty Haas avocados from Michoacán family farms — delivered at perfect ripeness.',
        'key_features': ['Ready-to-eat ripeness', 'Air-freighted for freshness', 'Sustainably grown'],
        'best_used_for': ['Toast & eggs', 'Guacamole', 'Salads & wraps'],
        'notes': 'Buttery, Nutty, Mild',
        'texture': 'Creamy, Smooth',
        'producer_name': 'Rancho Verde',
        'related_ids': [5, 1, 8],
    },
    {
        'id': 3,
        'name': 'Garden Fresh Basil',
        'category': 'Herbs',
        'badge': 'HERBS',
        'badge_color': 'bg-emerald-600 text-white',
        'origin': 'Liguria',
        'on_sale': False,
        'unit': 'fresh bunch (approx. 50g)',
        'price': 2.50,
        'old_price': None,
        'in_stock': True,
        'rating': 4.5,
        'reviews': 62,
        'image_url': 'https://images.unsplash.com/photo-1618375531912-867a820cf4d7?w=500&auto=format&fit=crop',
        'extra_image_urls': [
            'https://images.unsplash.com/photo-1592921870789-04563d55041c?w=800&auto=format&fit=crop',
            'https://images.unsplash.com/photo-1509358271058-acd22cc93898?w=800&auto=format&fit=crop',
            'https://images.unsplash.com/photo-1623227411-f6e21d24af9c?w=800&auto=format&fit=crop',
        ],
        'description': (
            'Fragrant, vibrant basil bunches freshly cut from the greenhouses of Liguria '
            '— the birthplace of pesto. These large-leaved varieties carry a sweeter, '
            'more aromatic note than common supermarket varieties.'
        ),
        'short_desc': 'Intensely fragrant Ligurian basil — the gold standard for pesto and Mediterranean cooking.',
        'key_features': ['Freshly cut same day', 'Large aromatic leaves', 'Certified organic'],
        'best_used_for': ['Classic pesto', 'Caprese salad', 'Pasta & pizza garnish'],
        'notes': 'Anise, Clove, Sweet',
        'texture': 'Tender, Delicate',
        'producer_name': 'Serra dei Fiori',
        'related_ids': [7, 1, 6],
    },
    {
        'id': 4,
        'name': 'Wild Blueberries',
        'category': 'Fruits',
        'badge': 'FRUITS',
        'badge_color': 'bg-emerald-600 text-white',
        'origin': 'Scotland',
        'on_sale': False,
        'unit': '250g punnet',
        'price': 5.80,
        'old_price': None,
        'in_stock': False,
        'rating': 4.7,
        'reviews': 145,
        'image_url': 'https://images.unsplash.com/photo-1498557850523-fd3d118b962e?w=500&auto=format&fit=crop',
        'extra_image_urls': [
            'https://images.unsplash.com/photo-1606914501449-5a96b6ce24ca?w=800&auto=format&fit=crop',
            'https://images.unsplash.com/photo-1471943311424-646960669fbc?w=800&auto=format&fit=crop',
            'https://images.unsplash.com/photo-1425934398893-310a009a77f9?w=800&auto=format&fit=crop',
        ],
        'description': (
            'Wild Scottish blueberries — smaller and more intensely flavoured than '
            'cultivated varieties. Foraged from the Scottish Highlands during peak '
            'summer season, these berries are packed with antioxidants and natural sweetness.'
        ),
        'short_desc': 'Tiny wild berries from the Scottish Highlands — more intense, more antioxidant-rich than cultivated.',
        'key_features': ['Wild-foraged', 'High antioxidant content', 'No added sugars or preservatives'],
        'best_used_for': ['Smoothies & bowls', 'Baking & tarts', 'Fresh on porridge'],
        'notes': 'Tart, Earthy, Sweet',
        'texture': 'Firm, Juicy',
        'producer_name': 'Highland Harvest Co.',
        'related_ids': [5, 4, 2],
    },
    {
        'id': 5,
        'name': 'Organic Strawberries',
        'category': 'Fruits',
        'badge': 'FRUITS',
        'badge_color': 'bg-emerald-600 text-white',
        'origin': 'Huelva',
        'on_sale': False,
        'unit': '400g punnet',
        'price': 6.50,
        'old_price': None,
        'in_stock': True,
        'rating': 4.9,
        'reviews': 318,
        'image_url': 'https://images.unsplash.com/photo-1464965911861-746a04b4bca6?w=500&auto=format&fit=crop',
        'extra_image_urls': [
            'https://images.unsplash.com/photo-1518635017498-87f514b751ba?w=800&auto=format&fit=crop',
            'https://images.unsplash.com/photo-1543528176-61b239494933?w=800&auto=format&fit=crop',
            'https://images.unsplash.com/photo-1587393855524-087f83d95bc9?w=800&auto=format&fit=crop',
        ],
        'description': (
            "Plump, ruby-red Huelva strawberries grown under the warm Andalusian sun. "
            "Huelva's sandy soil and mild winters create ideal conditions that produce "
            "some of the world's finest strawberries — sweet, fragrant, and unmistakably ripe."
        ),
        'short_desc': "Sun-kissed Huelva strawberries — the finest in Europe, grown in Andalusia's golden coastal soil.",
        'key_features': ['Certified organic', 'Harvested at full ripeness', 'Air-freighted within 24h'],
        'best_used_for': ['Fresh eating', 'Pavlova & cream', 'Jam & preserves'],
        'notes': 'Floral, Sweet, Bright',
        'texture': 'Juicy, Tender',
        'producer_name': 'Finca La Paloma',
        'related_ids': [4, 2, 8],
    },
    {
        'id': 6,
        'name': 'Fresh Spinach Bundle',
        'category': 'Vegetables',
        'badge': 'VEGETABLES',
        'badge_color': 'bg-emerald-600 text-white',
        'origin': 'Murcia',
        'on_sale': False,
        'unit': 'fresh bunch (approx. 200g)',
        'price': 3.10,
        'old_price': None,
        'in_stock': True,
        'rating': 4.4,
        'reviews': 56,
        'image_url': 'https://images.unsplash.com/photo-1576045057995-568f588f82fb?w=500&auto=format&fit=crop',
        'extra_image_urls': [
            'https://images.unsplash.com/photo-1580910051074-3eb694886505?w=800&auto=format&fit=crop',
            'https://images.unsplash.com/photo-1622206151226-18ca2c9ab4a1?w=800&auto=format&fit=crop',
            'https://images.unsplash.com/photo-1567632499-f36cda1c18e7?w=800&auto=format&fit=crop',
        ],
        'description': (
            'Dark, glossy spinach bunches cut fresh from the fertile plains of Murcia. '
            'Rich in iron, folate, and vitamins A and C, this spinach is as nutritious '
            'as it is versatile — equally at home raw in a salad or wilted into a warming curry.'
        ),
        'short_desc': "Iron-rich, glossy spinach from Murcia's fertile plains — cut fresh and delivered the same day.",
        'key_features': ['Rich in iron & folate', 'Freshly cut daily', 'Pesticide-free farming'],
        'best_used_for': ['Green salads', 'Stir-fries & curries', 'Smoothies & juices'],
        'notes': 'Earthy, Mild, Fresh',
        'texture': 'Tender, Silky',
        'producer_name': 'Huerta La Vega',
        'related_ids': [1, 3, 7],
    },
    {
        'id': 7,
        'name': 'Rosemary Sprigs',
        'category': 'Herbs',
        'badge': 'HERBS',
        'badge_color': 'bg-emerald-600 text-white',
        'origin': 'Provence',
        'on_sale': True,
        'unit': 'fresh bunch (approx. 30g)',
        'price': 1.90,
        'old_price': 2.80,
        'in_stock': True,
        'rating': 4.6,
        'reviews': 43,
        'image_url': 'https://images.unsplash.com/photo-1515586000433-45406d8e6662?w=500&auto=format&fit=crop',
        'extra_image_urls': [
            'https://images.unsplash.com/photo-1594671958367-74a4da4ede8b?w=800&auto=format&fit=crop',
            'https://images.unsplash.com/photo-1627650939088-7f9be7c6dfea?w=800&auto=format&fit=crop',
            'https://images.unsplash.com/photo-1564894809611-1742fc40ed80?w=800&auto=format&fit=crop',
        ],
        'description': (
            'Aromatic rosemary sprigs harvested from wild-growing bushes in the garrigue '
            'of Provence. The dry, rocky limestone soil of southern France gives these herbs '
            'an intensely resinous, piney character far superior to greenhouse-grown varieties.'
        ),
        'short_desc': 'Wild Provençal rosemary with an intensely resinous, piney aroma — harvested from free-growing hillside bushes.',
        'key_features': ['Wild-harvested', 'Intensely aromatic', 'No artificial inputs'],
        'best_used_for': ['Roast lamb & chicken', 'Focaccia & flatbreads', 'Herb oils & butters'],
        'notes': 'Piney, Resinous, Camphor',
        'texture': 'Firm, Woody',
        'producer_name': 'Les Herbes du Midi',
        'related_ids': [3, 6, 1],
    },
    {
        'id': 8,
        'name': 'Fresh Orange Juice',
        'category': 'Drinks',
        'badge': 'DRINKS',
        'badge_color': 'bg-emerald-600 text-white',
        'origin': 'Valencia',
        'on_sale': False,
        'unit': '1 litre bottle',
        'price': 4.90,
        'old_price': None,
        'in_stock': True,
        'rating': 4.8,
        'reviews': 197,
        'image_url': 'https://images.unsplash.com/photo-1621506289937-a8e4df240d0b?w=500&auto=format&fit=crop',
        'extra_image_urls': [
            'https://images.unsplash.com/photo-1534353473418-4cfa0c56bfb5?w=800&auto=format&fit=crop',
            'https://images.unsplash.com/photo-1582979512210-99b6a53386f9?w=800&auto=format&fit=crop',
            'https://images.unsplash.com/photo-1628557011569-8aa4a82d37f4?w=800&auto=format&fit=crop',
        ],
        'description': (
            'Cold-pressed Valencia orange juice made fresh to order. Valencia oranges '
            'are renowned the world over for their balanced sweetness and vivid acidity '
            '— and this single-variety juice lets that flavour speak for itself. No water, '
            'no added sugar, no preservatives.'
        ),
        'short_desc': 'Single-variety Valencia cold-press — pure juice, nothing added. Made fresh the morning of delivery.',
        'key_features': ['Cold-pressed same day', 'No added sugar or preservatives', 'Single-variety Valencia oranges'],
        'best_used_for': ['Breakfast & brunch', 'Cocktails & mocktails', 'Post-workout refreshment'],
        'notes': 'Bright, Citrusy, Sweet',
        'texture': 'Smooth, Pulpy',
        'producer_name': 'Zumos La Naranjera',
        'related_ids': [2, 5, 1],
    },
]


class Command(BaseCommand):
    help = 'Seeds the database with the initial 8 products from products.js'

    def handle(self, *args, **options):
        self.stdout.write('─' * 60)
        self.stdout.write('Seeding producers …')

        # ── Step 1: Create producers ──────────────────────────────────────────
        producer_map = {}
        for name, data in PRODUCERS.items():
            producer, created = Producer.objects.get_or_create(
                name=name, defaults={'quote': data['quote']}
            )
            producer_map[name] = producer
            status = 'created' if created else 'already exists'
            self.stdout.write(f'  {name}: {status}')

        self.stdout.write('\nSeeding products …')

        # ── Step 2: Create products (without related links yet) ───────────────
        product_map = {}
        for data in PRODUCTS:
            product, created = Product.objects.get_or_create(
                name=data['name'],
                defaults={
                    'category':     data['category'],
                    'badge':        data['badge'],
                    'badge_color':  data['badge_color'],
                    'origin':       data['origin'],
                    'on_sale':      data['on_sale'],
                    'unit':         data['unit'],
                    'price':        data['price'],
                    'old_price':    data['old_price'],
                    'in_stock':     data['in_stock'],
                    'rating':       data['rating'],
                    'reviews':      data['reviews'],
                    'image_url':    data['image_url'],
                    'description':  data['description'],
                    'short_desc':   data['short_desc'],
                    'key_features': data['key_features'],
                    'best_used_for':data['best_used_for'],
                    'notes':        data['notes'],
                    'texture':      data['texture'],
                    'producer':     producer_map.get(data['producer_name']),
                }
            )
            product_map[data['id']] = product

            # Gallery images (only add if product was newly created)
            if created:
                for i, url in enumerate(data['extra_image_urls'], start=1):
                    ProductImage.objects.create(
                        product=product,
                        image_url=url,
                        order=i,
                    )

            flag = '✓ created' if created else '↺ skipped (exists)'
            self.stdout.write(f'  {data["name"]}: {flag}')

        # ── Step 3: Wire up related products ──────────────────────────────────
        self.stdout.write('\nLinking related products …')
        for data in PRODUCTS:
            product = product_map[data['id']]
            related_objs = [
                product_map[rid]
                for rid in data['related_ids']
                if rid in product_map
            ]
            product.related_products.set(related_objs)

        self.stdout.write('─' * 60)
        self.stdout.write(
            self.style.SUCCESS(
                f'\n✅  Done! {len(PRODUCTS)} products seeded successfully.\n'
                'Visit /admin/ to manage them, or hit /api/products/ to verify.\n'
            )
        )