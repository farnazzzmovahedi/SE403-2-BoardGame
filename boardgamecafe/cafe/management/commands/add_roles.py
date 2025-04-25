from django.core.management.base import BaseCommand

from cafe.models import TableStatus
from reservations.models import ReservationStatus
# from users.models import Role


class Command(BaseCommand):
    help = 'Add default values for Role, TableStatus, and ReservationStatus models'

    def handle(self, *args, **kwargs):
        # # اضافه کردن نقش‌ها به Role
        # roles = ['ادمین', 'صاحب کافه', 'کارمند']
        # for role_name in roles:
        #     Role.objects.get_or_create(name=role_name)
        #     self.stdout.write(self.style.SUCCESS(f'Added role: {role_name}'))

        # اضافه کردن وضعیت‌ها به TableStatus
        table_statuses = ['در دسترس', 'در حال استفاده', 'رزرو شده']
        for status_name in table_statuses:
            TableStatus.objects.get_or_create(name=status_name)
            self.stdout.write(self.style.SUCCESS(f'Added table status: {status_name}'))

        # اضافه کردن وضعیت‌ها به ReservationStatus
        reservation_statuses = ['رزرو شده', 'کنسل‌ شده', 'تکمیل شده']
        for status_name in reservation_statuses:
            ReservationStatus.objects.get_or_create(name=status_name)
            self.stdout.write(self.style.SUCCESS(f'Added reservation status: {status_name}'))