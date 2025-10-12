import os
import django
import random
import requests
from faker import Faker
from django.core.files.base import ContentFile

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'simple_ecomm.settings')
django.setup()

from store.models import Product, Category

fake = Faker()

categories = ['Electronics', 'Books', 'Clothing', 'Home', 'Toys']
category_objs = []

for cat_name in categories:
    cat, created = Category.objects.get_or_create(name=cat_name, slug=cat_name.lower())
    category_objs.append(cat)

for _ in range(100):
    category = random.choice(category_objs)
    name = fake.unique.word().capitalize() + " " + fake.word().capitalize()
    price = round(random.uniform(10, 500), 2)
    slug = name.lower().replace(" ", "-")
    
    # Random image download
    img_url = f"https://picsum.photos/seed/{random.randint(1,1000)}/400/300"
    img_data = requests.get(img_url).content

    product = Product(
        name=name,
        price=price,
        category=category,
        slug=slug,
        description=fake.text(max_nb_chars=200)
    )
    # Save image to Product model
    product.image.save(f"{slug}.jpg", ContentFile(img_data), save=True)

print("✅ 100 products created successfully!")
