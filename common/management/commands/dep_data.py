from django.core.management.base import BaseCommand
from products.models import Category, Tag, Product
from core.models import Image


class Command(BaseCommand):
    help = 'Заполняет БД тестовыми данными'

    def handle(self, *args, **options):
        # Создаём категории
        electronics = Category.objects.create(title='Электроника')

        # Подкатегории
        phones = Category.objects.create(title='Телефоны', parent=electronics)
        laptops = Category.objects.create(title='Ноутбуки', parent=electronics)

        # Теги
        gaming = Tag.objects.create(name='Игровой', category=laptops)

        # Товар
        product = Product.objects.create(
            category=laptops,
            title='Игровой ноутбук X',
            price=99999.99,
            count=5,
            description='Мощный ноутбук',
            is_limited=True,
            sort_index=100
        )
        product.tags.add(gaming)
        print(product.tags.all())
        print(gaming.product_tags.all())

        self.stdout.write(self.style.SUCCESS('Тестовые данные созданы!'))