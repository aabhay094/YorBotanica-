from django.core.management.base import BaseCommand
from django.utils.text import slugify
from store.models import Category, SubCategory, Product

CATALOG = {
'Live Plants': {
'Indoor Plants': ['Monstera Deliciosa','Golden Pothos','Peace Lily','Snake Plant Laurentii','ZZ Plant','Rubber Plant Burgundy','Philodendron Heartleaf','Areca Palm','Bird of Paradise','Calathea Orbifolia'],
'Outdoor & Flowering': ['Bougainvillea Pink','Hibiscus Red','Jasmine Mogra','Desert Rose Adenium','Ixora Dwarf','Hibiscus Yellow','Gardenia Fragrant','Plumeria Champa','Rose Bush Pink','Mandevilla Climber'],
'Succulents & Cacti': ['Echeveria Elegans','Haworthia Zebra','Aloe Vera Compact','Jade Plant','Moon Cactus','Bunny Ear Cactus','String of Pearls','Sedum Golden Moss','Gasteria Little Warty','Crassula Hobbit'],
'Culinary & Aromatic Herbs': ['Sweet Basil','Mint Spearmint','Rosemary Upright','Thyme Common','Coriander Leaf','Lemongrass','Oregano Greek','Parsley Curled','Ajwain Leaf','Sage Culinary'],
'Bonsai & Exotic Plants': ['Ficus Bonsai Starter','Juniper Bonsai','Dwarf Jade Bonsai','Chinese Elm Bonsai','Norfolk Island Pine','Croton Petra','Anthurium Flamingo','Alocasia Polly','Syngonium Pink Splash','Dracaena Compacta'],
},
'Pots, Planters & Stands': {
'Ceramic & Terracotta': ['Ivory Ceramic Pot Small','Sage Glazed Planter','Terracotta Classic Pot','Speckled Stoneware Planter','Matte Charcoal Ceramic Pot','Handpainted Floral Pot','Ribbed Cream Planter','Terracotta Bowl Planter','Minimal Sand Ceramic Pot','Ocean Blue Glazed Pot'],
'Plastic/Hanging/Metal': ['Self Watering Plastic Pot','Macrame Hanging Planter','Black Metal Hanging Basket','Rattan Look Planter','White Rail Planter','Coco Liner Hanging Pot','Galvanized Metal Bucket Planter','Wall Pocket Planter','Lightweight Nursery Pot Set','Brass Finish Hanging Planter'],
'Plant Stands & Display Racks': ['Oak Single Plant Stand','Three Tier Bamboo Rack','Black Iron Plant Stand','Corner Ladder Display Rack','Minimal Metal Pedestal','Foldable Balcony Rack','Round Wooden Plant Stool','Two Level Side Table Stand','Hanging Rail Plant Display','Tall Tripod Plant Stand'],
},
'Seeds & Bulbs': {
'Flowering Seeds': ['Cosmos Sensation Seeds','Sunflower Dwarf Seeds','Zinnia Mix Seeds','Marigold African Seeds','Petunia Grandiflora Seeds','Alyssum Carpet Seeds','Celosia Plume Seeds','Calendula Orange Seeds','Sweet Pea Fragrant Seeds','Portulaca Mix Seeds'],
'Vegetable & Fruit Seeds': ['Cherry Tomato Seeds','Red Amaranth Seeds','English Cucumber Seeds','French Bean Seeds','Red Capsicum Seeds','Spinach Palak Seeds','Okra Bhindi Seeds','Bottle Gourd Seeds','Basil Tomato Companion Kit','Strawberry Alpine Seeds'],
'Flower Bulbs & Tubers': ['Gladiolus Mixed Corms','Dahlia Decorative Tubers','Rain Lily Bulbs','Tuberose Rajanigandha Bulbs','Amaryllis Red Bulb','Lily Asiatic Bulbs','Caladium Pink Bulbs','Begonia Tuber Mix','Canna Dwarf Rhizomes','Iris Blue Rhizomes'],
},
'Soil, Fertilizers & Plant Care': {
'Potting Media': ['Organic Potting Mix 2L','Aroid Chunky Mix 2L','Cactus Succulent Mix 1L','Cocopeat Brick','Perlite Aeration Mix','Vermiculite Seed Mix','Orchid Bark Medium','Seed Starting Blend','Bonsai Soil Granules','Premium Compost Blend'],
'Organic Fertilizers': ['Vermicompost 1kg','Neem Cake Powder 500g','Seaweed Extract 250ml','Mustard Cake Fertilizer','Bone Meal Organic 500g','Liquid Compost Tonic','Panchagavya Plant Feed','Banana Peel Potash Mix','Worm Castings 500g','Slow Release Organic Pellets'],
'Plant Protection & Pest Control': ['Neem Oil Concentrate 100ml','Yellow Sticky Traps Pack','Insecticidal Soap Spray','Horticultural Neem Cake','Fungus Control Bio Mix','Beneficial Nematode Care','Plant Leaf Shine Natural','Root Health Bio Culture','Ant & Mealybug Barrier','Organic Pest Care Kit'],
},
'Gardening Tools & Equipment': {
'Hand Tools & Pruners': ['Stainless Pruning Shears','Mini Garden Trowel','Transplanting Fork','Bonsai Scissor Set','Precision Snips','Hand Weeder Tool','Soil Scoop Steel','Garden Tool Trio','Ergonomic Pruner','Seedling Dibber Set'],
'Watering & Maintenance Gear': ['Long Spout Watering Can','Fine Mist Spray Bottle','Brass Hose Nozzle','Self Watering Spikes Set','Moisture Meter Basic','Plant Support Clips Pack','Coir Moss Pole','Soft Plant Ties Roll','Garden Kneeling Mat','Leaf Cleaning Brush'],
},
'Gift Bundles & Starter Kits': {
'Curated Plant Gifts': ['New Home Green Gift Box','Desk Plant Duo Gift','Petite Succulent Gift Set','Calm Corner Peace Lily Gift','Botanical Birthday Bundle','Monstera Lover Gift Kit','Ceramic Pot Plant Gift','Air Purifying Trio Gift','Plant Parent Celebration Box','Mini Bonsai Gift Set'],
'Growing Kits & Collections': ['Windowsill Herb Growing Kit','First Time Plant Parent Kit','Balcony Pollinator Kit','Microgreens Starter Kit','Succulent Propagation Kit','Kids Seed Explorer Kit','Kitchen Garden Starter Set','Tropical Plant Collection','Low Light Plant Bundle','Seed to Bloom Gift Kit'],
}}
class Command(BaseCommand):
    help = 'Idempotently seed 6 categories, 18 subcategories and 180 curated products.'
    def handle(self, *args, **options):
        made = 0
        for ci, (cat_name, subs) in enumerate(CATALOG.items()):
            cat, _ = Category.objects.update_or_create(slug=slugify(cat_name), defaults={'name':cat_name,'description':f'Explore thoughtfully selected {cat_name.lower()} from YOR BOTANICA.'})
            for si, (sub_name, names) in enumerate(subs.items()):
                sub, _ = SubCategory.objects.update_or_create(category=cat, slug=slugify(sub_name), defaults={'name':sub_name})
                for pi, name in enumerate(names):
                    slug = slugify(name)
                    base = [249,179,99,129,349,89][ci] + (pi * 37 + si * 23) % 420
                    if ci == 1: base = 199 + (pi * 31 + si * 47) % 1100
                    if ci == 2: base = 79 + (pi * 17 + si * 13) % 240
                    if ci == 3: base = 99 + (pi * 29 + si * 19) % 480
                    if ci == 4: base = 89 + (pi * 23 + si * 11) % 650
                    if ci == 5: base = 399 + (pi * 41 + si * 53) % 1400
                    price = round(base / 10) * 10 - 1
                    discount = round(price * .9, 2) if pi % 3 == 0 else None
                    Product.objects.update_or_create(slug=slug, defaults={
                        'category':cat,'subcategory':sub,'name':name,'price':price,'discount_price':discount,
                        'description':f'{name} is selected by YOR BOTANICA for thoughtful, everyday botanical living. Carefully packed with simple care guidance. Product appearance and natural growth may vary.',
                        'stock': 12 + ((pi * 7 + si * 3) % 45),'is_featured': (pi == 0 or (pi == 4 and si % 2 == 0)),
                    })
                    made += 1
        self.stdout.write(self.style.SUCCESS(f'Catalog seeded: {Category.objects.count()} categories, {SubCategory.objects.count()} subcategories, {Product.objects.count()} products (processed {made}).'))
