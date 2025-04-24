from django.db import models

from reservations.models import Session


class Invoice(models.Model):
    invoice_id = models.AutoField(primary_key=True)
    session = models.ForeignKey(Session, on_delete=models.CASCADE)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    discount_percent = models.DecimalField(max_digits=5, decimal_places=2, default=0)

    def __str__(self):
        return f"Invoice {self.invoice_id} for session {self.session.session_id}"

    def save(self, *args, **kwargs):
        if not self.total_amount:
            self.total_amount = self.calculate_total()
        super().save(*args, **kwargs)

    def calculate_total(self):
        base_cost = self.session.calculate_duration() * self.session.table.cafe.hourly_rate
        return base_cost * (1 - self.discount_percent / 100)
