from django.core.management import call_command
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = 'Загружает все фикстуры'

    def handle(self, *args, **options):
        self.stdout.write('Загрузка пользователей...')
        call_command('loaddata', 'fixtures/users.json')

        self.stdout.write('Загрузка изображений...')
        call_command('loaddata', 'fixtures/images.json')

        self.stdout.write('Загрузка товаров...')
        call_command('loaddata', 'fixtures/products.json')

        self.stdout.write('Загрузка заказов...')
        call_command('loaddata', 'fixtures/orders.json')

        self.stdout.write(self.style.SUCCESS('Все фикстуры загружены!'))
