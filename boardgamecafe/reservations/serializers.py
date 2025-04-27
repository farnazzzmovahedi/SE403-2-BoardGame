from rest_framework import serializers
from django.utils import timezone

from cafe.models import Table, TableStatus
from .models import Session, Reservation, ReservationStatus


class SessionCreateSerializer(serializers.ModelSerializer):
    table_number = serializers.IntegerField()  # تغییر از table_id به table_number
    reservation_id = serializers.IntegerField(required=False, allow_null=True)
    start_time = serializers.DateTimeField(default=timezone.now)

    class Meta:
        model = Session
        fields = ['table_number', 'reservation_id', 'start_time']

    def validate(self, data):
        # پیدا کردن کافه کاربر
        user = self.context['request'].user
        cafe = user.cafe
        if not cafe:
            raise serializers.ValidationError({"table_number": "User is not associated with any cafe"})

        # پیدا کردن Table با table_number و کافه کاربر
        try:
            table = Table.objects.get(table_number=data['table_number'], cafe=cafe)
        except Table.DoesNotExist:
            raise serializers.ValidationError({"table_number": f"Table with number {data['table_number']} not found in cafe {cafe.name}"})

        start_time = data['start_time']

        # چک کردن وضعیت میز
        if table.status.name == "در حال استفاده":
            raise serializers.ValidationError({"table_number": "Table is already in use"})

        # اگه reservation_id داده شده، چک کن که وجود داشته باشه و با جدول سازگار باشه
        if 'reservation_id' in data and data['reservation_id'] is not None:
            try:
                reservation = Reservation.objects.get(reservation_id=data['reservation_id'])
                if reservation.table != table:
                    raise serializers.ValidationError({"reservation_id": "Reservation does not match the table"})
                if not (reservation.start_time <= start_time):
                    raise serializers.ValidationError({"start_time": "Session start time must be after reservation start time"})
                if reservation.end_time is not None and start_time > reservation.end_time:
                    raise serializers.ValidationError({"start_time": "Session start time must be before reservation end time"})
            except Reservation.DoesNotExist:
                raise serializers.ValidationError({"reservation_id": "Reservation not found"})

        # ذخیره table برای استفاده در متد create
        self._validated_table = table
        return data

    def create(self, validated_data):
        table = self._validated_table  # استفاده از table که توی validate پیدا کردیم
        reservation = None
        if 'reservation_id' in validated_data and validated_data['reservation_id'] is not None:
            reservation = Reservation.objects.get(reservation_id=validated_data['reservation_id'])
            reservation.status = ReservationStatus.objects.get(name="تکمیل شده")
            reservation.save()

        table.status = TableStatus.objects.get(name="در حال استفاده")
        table.save()

        session = Session.objects.create(
            table=table,
            reservation=reservation,
            start_time=validated_data['start_time']
        )
        return session
