from datetime import timedelta

from django.db import models
from django.utils import timezone
from reservations.models import Session, SessionCustomer


class Invoice(models.Model):
    invoice_id = models.AutoField(primary_key=True)
    session = models.ForeignKey(Session, on_delete=models.CASCADE)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    total_amount_discounted = models.DecimalField(max_digits=10, decimal_places=2)
    discount_percent = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    hourly_rate = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    def __str__(self):
        return f"Invoice {self.invoice_id} for session {self.session.session_id}"

    def save(self, *args, **kwargs):
        # اگر hourly_rate تنظیم نشده، از کافه بگیر
        if not self.hourly_rate:
            self.hourly_rate = self.session.table.cafe.hourly_rate

        # محاسبه total_amount اگه تنظیم نشده
        if not self.total_amount:
            self.total_amount, self.total_amount_discounted = self.calculate_total()

        super().save(*args, **kwargs)

    def calculate_total(self):
        customers = SessionCustomer.objects.filter(session=self.session)
        total_cost = 0
        for customer in customers:
            duration_hours = self.get_customer_duration(customer)
            customer_cost = duration_hours * self.hourly_rate
            total_cost += customer_cost
        discount = total_cost * (self.discount_percent / 100)
        return total_cost, total_cost - discount

    def get_customer_duration(self, customer):
        end_time = customer.leave_time if customer.leave_time else timezone.now()
        duration_seconds = (end_time - customer.join_time).total_seconds()
        duration_hours = duration_seconds / 3600
        return duration_hours

    def get_invoice_details(self):
        customers = SessionCustomer.objects.filter(session=self.session)
        details = []
        for customer in customers:
            duration_hours = self.get_customer_duration(customer)
            customer_cost = duration_hours * float(self.hourly_rate)
            leave_time = customer.leave_time if customer.leave_time else (timezone.now() + timedelta(hours=3, minutes=30))
            details.append({
                'customer_name': customer.name,
                'join_time': customer.join_time,
                'leave_time': leave_time,
                'duration_hours': round(duration_hours, 2),
                'amount': round(customer_cost, 2),
                'discounted amount': float(1 - self.discount_percent/100) * round(customer_cost, 2)
            })
        total_cost = sum(detail['amount'] for detail in details)
        return {
            'items': details,
        }
