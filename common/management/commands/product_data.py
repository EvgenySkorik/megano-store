from django.core.management.base import BaseCommand
from products.models import Category, Tag, Product
from core.models import Image


class Command(BaseCommand):
    help = 'Заполняет БД тестовыми данными'

    def handle(self, *args, **options):

        supercars = Category.objects.create(title='Суперкары')

        lambo = Category.objects.create(title='Ламборджини', parent=supercars)


        fast = Tag.objects.create(name='Скоростные', category=supercars)

        # Товар
        product = Product.objects.create(
            category=supercars,
            title='Ламборджини Галардо',
            price=89657410.00,
            count=2,
            description='Мощный сучка',
            is_limited=True,
            sort_index=10
        )
        product.tags.add(fast)
        print(product.tags.all())
        print(fast.product_tags.all())

        self.stdout.write(self.style.SUCCESS('Тестовые данные созданы!'))