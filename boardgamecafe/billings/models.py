from django.db import models
from reservations.models import Session


class Invoice(models.Model):
    invoice_id = models.AutoField(primary_key=True)
    session = models.ForeignKey(Session, on_delete=models.CASCADE)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    discount_percent = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    hourly_rate = models.DecimalField(max_digits=10, decimal_places=2)  # فیلد جدید

    def __str__(self):
        return f"Invoice {self.invoice_id} for session {self.session.session_id}"

    def save(self, *args, **kwargs):
        # اگر hourly_rate تنظیم نشده، از کافه بگیر
        if not self.hourly_rate:
            self.hourly_rate = self.session.table.cafe.hourly_rate

        # محاسبه total_amount اگه تنظیم نشده
        if not self.total_amount:
            self.total_amount = self.calculate_total()

        super().save(*args, **kwargs)
