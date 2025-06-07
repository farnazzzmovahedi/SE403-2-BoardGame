# billings/models.py
from datetime import timedelta

from django.db import models
from django.utils import timezone

from reservations.models import Session, SessionCustomer


class Invoice(models.Model):
    invoice_id = models.AutoField(primary_key=True)
    session = models.ForeignKey(Session, on_delete=models.CASCADE)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    total_amount_discounted = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    discount_percent = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    hourly_rate = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    def __str__(self):
        return f"Invoice {self.invoice_id} for session {self.session.session_id}"

    def save(self, *args, **kwargs):
        # Set hourly_rate from cafe if not set
        if not self.hourly_rate:
            self.hourly_rate = self.session.table.cafe.hourly_rate

        # Calculate total_amount and discounted total if not set
        if self.total_amount is None or self.total_amount_discounted is None:
            self.total_amount, self.total_amount_discounted = self.calculate_total()

        super().save(*args, **kwargs)

    def calculate_total(self):
        customers = SessionCustomer.objects.filter(session=self.session)
        total_cost = 0
        for customer in customers:
            duration_hours = self.get_customer_duration(customer)
            total_cost += duration_hours * float(self.hourly_rate)

        discount = total_cost * (float(self.discount_percent) / 100)
        return total_cost, total_cost - discount

    def get_customer_duration(self, customer):
        end_time = customer.leave_time or timezone.now()
        duration_seconds = (end_time - customer.join_time).total_seconds()
        return duration_seconds / 3600  # Convert seconds to hours

    def get_invoice_details(self):
        customers = SessionCustomer.objects.filter(session=self.session)
        details = []
        for customer in customers:
            duration_hours = self.get_customer_duration(customer)
            customer_cost = duration_hours * float(self.hourly_rate)
            leave_time = customer.leave_time or (timezone.now() + timedelta(hours=3, minutes=30))
            discounted_amount = customer_cost * (1 - float(self.discount_percent) / 100)

            details.append({
                'customer_name': customer.name,
                'join_time': customer.join_time,
                'leave_time': leave_time,
                'duration_hours': round(duration_hours, 2),
                'amount': round(customer_cost, 2),
                'discounted_amount': round(discounted_amount, 2),
            })

        return {'items': details}
