# reservations/serializers.py
from rest_framework import serializers
from django.utils import timezone

from cafe.models import Table, TableStatus
from .models import Session, Reservation, ReservationStatus, SessionCustomer, CafeGame, SessionGame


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


class EndSessionSerializer(serializers.Serializer):
    session_id = serializers.IntegerField()
    end_time = serializers.DateTimeField(default=timezone.now)

    def validate(self, data):
        # پیدا کردن Session
        try:
            session = Session.objects.get(session_id=data['session_id'])
        except Session.DoesNotExist:
            raise serializers.ValidationError({"session_id": "Session not found"})

        # چک کردن اینکه سشن قبلاً پایان نیافته
        if session.end_time is not None:
            raise serializers.ValidationError({"session_id": "Session has already ended"})

        # چک کردن زمان پایان
        end_time = data['end_time']
        if end_time < session.start_time:
            raise serializers.ValidationError({"end_time": "End time cannot be before start time"})

        # پیدا کردن کافه کاربر
        user = self.context['request'].user
        cafe = user.cafe
        if not cafe:
            raise serializers.ValidationError({"session_id": "User is not associated with any cafe"})

        # چک کردن اینکه سشن به کافه کاربر تعلق داره
        if session.table.cafe != cafe:
            raise serializers.ValidationError({"session_id": "Session does not belong to your cafe"})

        # ذخیره session برای استفاده در متد save
        self._validated_session = session
        return data

    def save(self):
        session = self._validated_session
        end_time = self.validated_data['end_time']

        # 1. آپدیت زمان پایان سشن
        session.end_time = end_time
        session.save()

        # 2. آپدیت وضعیت رزرو اگر وجود دارد
        if session.reservation:
            reservation = session.reservation
            reservation.status = ReservationStatus.objects.get(name="تکمیل شده")
            reservation.save()

        # 3. آپدیت خودکار مشتریان بدون leave_time
        SessionCustomer.objects.filter(
            session=session,
            leave_time__isnull=True
        ).update(leave_time=end_time)

        # 4. آپدیت وضعیت میز
        table = session.table
        current_time = timezone.now()
        active_reservations = Reservation.objects.filter(
            table=table,
            start_time__lte=current_time,
            status__name="رزرو شده"
        ).exclude(reservation_id=session.reservation_id if session.reservation else None)

        table.status = TableStatus.objects.get(
            name="رزرو شده" if active_reservations.exists() else "در دسترس"
        )
        table.save()

        return session


class EndCustomerSessionSerializer(serializers.Serializer):
    customer_id = serializers.IntegerField()
    leave_time = serializers.DateTimeField(default=timezone.now)

    def validate(self, data):
        # پیدا کردن SessionCustomer
        try:
            customer = SessionCustomer.objects.get(customer_id=data['customer_id'])
        except SessionCustomer.DoesNotExist:
            raise serializers.ValidationError({"customer_id": "Customer not found"})

        # چک کردن اینکه مشتری قبلاً سشن رو ترک نکرده
        if customer.leave_time is not None:
            raise serializers.ValidationError({"customer_id": "Customer has already left the session"})

        # چک کردن زمان ترک
        leave_time = data['leave_time']
        if leave_time < customer.join_time:
            raise serializers.ValidationError({"leave_time": "Leave time cannot be before join time"})

        # پیدا کردن کافه کاربر
        user = self.context['request'].user
        cafe = user.cafe
        if not cafe:
            raise serializers.ValidationError({"customer_id": "User is not associated with any cafe"})

        # چک کردن اینکه سشن به کافه کاربر تعلق داره
        session = customer.session
        if session.table.cafe != cafe:
            raise serializers.ValidationError({"customer_id": "Session does not belong to your cafe"})

        # ذخیره customer برای استفاده در متد save
        self._validated_customer = customer
        return data

    def save(self):
        customer = self._validated_customer
        leave_time = self.validated_data['leave_time']

        # تنظیم leave_time برای مشتری
        customer.leave_time = leave_time
        customer.save()

        return customer


class ReservationSerializer(serializers.ModelSerializer):
    table_id = serializers.IntegerField(write_only=True)  # Accepts ID from request
    class Meta:
        model = Reservation
        fields = [
            'reservation_id',
            'table_id',  # from client
            'customer_name',
            'customer_phone',
            'start_time',
            'end_time',
            'number_of_people',
            'status',
            'created_at',
        ]
        read_only_fields = ['reservation_id', 'created_at']

    def validate(self, data):
        user = self.context['request'].user
        table_id = data.get('table_id')

        if table_id is not None:
            try:
                table = Table.objects.get(table_id=table_id, cafe=user.cafe)
            except Table.DoesNotExist:
                raise serializers.ValidationError(
                    {'table_id': 'This table does not exist.'})
            self._validated_table = table  # store it only if provided

        return data

    def create(self, validated_data):
        # Make sure _validated_table is set
        if hasattr(self, '_validated_table'):
            table = self._validated_table
        else:
            raise serializers.ValidationError({'table_id': 'Table is required'})

        # Change table status to "رزرو شده"
        reserved_status = TableStatus.objects.get(name="رزرو شده")
        table.status = reserved_status
        table.save()

        # Create reservation with actual table object
        reservation = Reservation.objects.create(
            table=table,
            customer_name=validated_data['customer_name'],
            customer_phone=validated_data['customer_phone'],
            start_time=validated_data['start_time'],
            end_time=validated_data.get('end_time'),
            number_of_people=validated_data['number_of_people'],
            status=ReservationStatus.objects.get(name="رزرو شده")
        )
        return reservation

    def update(self, instance, validated_data):
        # Make sure _validated_table is set
        if hasattr(self, '_validated_table'):
            new_table = self._validated_table
        else:
            new_table = instance.table  # No table change, so keep the existing one

        # Updating status if provided
        if 'status' in validated_data:
            status_name = validated_data.pop('status')
            try:
                instance.status = ReservationStatus.objects.get(name=status_name)
            except ReservationStatus.DoesNotExist:
                raise serializers.ValidationError({"status": "Invalid status value."})

        # If the table has changed, update the status of the previous table and new table
        if instance.table != new_table:
            # Update the status of the old table to 'available'
            old_table_status = TableStatus.objects.get(name="در دسترس")
            instance.table.status = old_table_status
            instance.table.save()

            # Set new table status to 'رزرو شده'
            reserved_status = TableStatus.objects.get(name="رزرو شده")
            new_table.status = reserved_status
            new_table.save()

        # Update the fields
        instance.table = new_table
        instance.customer_name = validated_data.get('customer_name', instance.customer_name)
        instance.customer_phone = validated_data.get('customer_phone', instance.customer_phone)
        instance.start_time = validated_data.get('start_time', instance.start_time)
        instance.end_time = validated_data.get('end_time', instance.end_time)
        instance.number_of_people = validated_data.get('number_of_people', instance.number_of_people)

        instance.save()
        return instance


class AddCustomerToSessionSerializer(serializers.ModelSerializer):
    session_id = serializers.IntegerField()
    name = serializers.CharField(max_length=100, allow_blank=True, allow_null=True)
    join_time = serializers.DateTimeField(default=timezone.now)

    class Meta:
        model = SessionCustomer
        fields = ['session_id', 'name', 'join_time']

    def validate(self, data):
        # پیدا کردن Session
        try:
            session = Session.objects.get(session_id=data['session_id'])
        except Session.DoesNotExist:
            raise serializers.ValidationError({"session_id": "Session not found"})

        # چک کردن اینکه سشن هنوز فعال است
        if session.end_time is not None:
            raise serializers.ValidationError({"session_id": "Session has already ended"})

        # چک کردن زمان پیوستن
        join_time = data['join_time']
        if join_time < session.start_time:
            raise serializers.ValidationError({"join_time": "Join time cannot be before session start time"})

        # پیدا کردن کافه کاربر
        user = self.context['request'].user
        cafe = user.cafe
        if not cafe:
            raise serializers.ValidationError({"session_id": "User is not associated with any cafe"})

        # چک کردن اینکه سشن به کافه کاربر تعلق دارد
        if session.table.cafe != cafe:
            raise serializers.ValidationError({"session_id": "Session does not belong to your cafe"})

        # ذخیره session برای استفاده در متد create
        self._validated_session = session

        # تنظیم نام پیش‌فرض اگر name خالی یا null باشد
        if not data.get('name'):
            # شمارش مشتریان فعلی در این نشست
            customer_count = SessionCustomer.objects.filter(session=session).count()
            # تنظیم نام به صورت «کاربر n ام» (n = customer_count + 1)
            data['name'] = f"کاربر {customer_count + 1} ام"

        return data

    def create(self, validated_data):
        session = self._validated_session
        customer = SessionCustomer.objects.create(
            session=session,
            name=validated_data['name'],
            join_time=validated_data['join_time']
        )
        return customer


class UpdateSessionCustomerSerializer(serializers.ModelSerializer):
    customer_id = serializers.IntegerField()
    name = serializers.CharField(max_length=100, allow_blank=True, allow_null=True)
    join_time = serializers.DateTimeField()
    leave_time = serializers.DateTimeField(allow_null=True, required=False)

    class Meta:
        model = SessionCustomer
        fields = ['customer_id', 'name', 'join_time', 'leave_time']

    def validate(self, data):
        # پیدا کردن SessionCustomer
        try:
            customer = SessionCustomer.objects.get(customer_id=data['customer_id'])
        except SessionCustomer.DoesNotExist:
            raise serializers.ValidationError({"customer_id": "Customer not found"})

        # پیدا کردن Session مرتبط
        session = customer.session

        # چک کردن اینکه سشن هنوز فعال است
        if session.end_time is not None:
            raise serializers.ValidationError({"customer_id": "Session has already ended"})

        # پیدا کردن کافه کاربر
        user = self.context['request'].user
        cafe = user.cafe
        if not cafe:
            raise serializers.ValidationError({"customer_id": "User is not associated with any cafe"})

        # چک کردن اینکه سشن به کافه کاربر تعلق دارد
        if session.table.cafe != cafe:
            raise serializers.ValidationError({"customer_id": "Session does not belong to your cafe"})

        # اعتبارسنجی join_time
        join_time = data.get('join_time')
        if join_time < session.start_time:
            raise serializers.ValidationError({"join_time": "Join time cannot be before session start time"})

        # اعتبارسنجی leave_time (اگر ارائه شده باشد)
        leave_time = data.get('leave_time')
        if leave_time:
            if leave_time < join_time:
                raise serializers.ValidationError({"leave_time": "Leave time cannot be before join time"})

        # تنظیم نام پیش‌فرض اگر name خالی یا null باشد
        if not data.get('name'):
            customer_count = SessionCustomer.objects.filter(session=session).count()
            data['name'] = f"کاربر {customer_count} ام"

        # ذخیره customer برای استفاده در متد update
        self.instance = customer
        return data

    def create(self, validated_data):
        # این سریالایزر فقط برای به‌روزرسانی است، نه ایجاد
        raise serializers.ValidationError({"error": "This serializer is only for updating, not creating"})

    def update(self, instance, validated_data):
        print("Updating instance:", instance)
        print("Instance session:", instance.session)
        print("Validated data:", validated_data)

        # به‌روزرسانی فیلدهای مجاز
        instance.name = validated_data.get('name', instance.name)
        instance.join_time = validated_data.get('join_time', instance.join_time)
        instance.leave_time = validated_data.get('leave_time', instance.leave_time)

        # اطمینان از اینکه session تغییر نمی‌کند
        if instance.session is None:
            raise serializers.ValidationError({"session": "Session cannot be null"})

        # ذخیره شیء
        instance.save()
        return instance


class AssignGameToSessionSerializer(serializers.Serializer):
    session_id = serializers.IntegerField()
    cafe_game_id = serializers.IntegerField()

    def validate(self, data):
        # Find the session
        try:
            session = Session.objects.get(session_id=data['session_id'])
        except Session.DoesNotExist:
            raise serializers.ValidationError({"session_id": "Session not found"})

        # Check if session is still active
        if session.end_time is not None:
            raise serializers.ValidationError({"session_id": "Session has already ended"})

        # Find the cafe game
        try:
            cafe_game = CafeGame.objects.get(cafe_game_id=data['cafe_game_id'])
        except CafeGame.DoesNotExist:
            raise serializers.ValidationError({"cafe_game_id": "Cafe game not found"})

        # Get user's cafe
        user = self.context['request'].user
        cafe = user.cafe
        if not cafe:
            raise serializers.ValidationError({"session_id": "User is not associated with any cafe"})

        # Check if session belongs to user's cafe
        if session.table.cafe != cafe:
            raise serializers.ValidationError({"session_id": "Session does not belong to your cafe"})

        # Check if cafe game belongs to user's cafe
        if cafe_game.cafe != cafe:
            raise serializers.ValidationError({"cafe_game_id": "Game does not belong to your cafe"})

        # Check if game is available (in_use < count)
        if cafe_game.in_use >= cafe_game.count:
            raise serializers.ValidationError({"cafe_game_id": "All copies of this game are currently in use"})

        # Store validated objects for use in save method
        self._validated_session = session
        self._validated_cafe_game = cafe_game
        return data

    def save(self):
        session = self._validated_session
        cafe_game = self._validated_cafe_game

        # Create session game
        session_game = SessionGame.objects.create(
            session=session,
            cafe_game=cafe_game
        )

        # Increment in_use counter
        cafe_game.in_use += 1
        cafe_game.save()

        return session_game


class UnassignGameFromSessionSerializer(serializers.Serializer):
    session_game_id = serializers.IntegerField()

    def validate(self, data):
        # Find the session game
        try:
            session_game = SessionGame.objects.get(session_game_id=data['session_game_id'])
        except SessionGame.DoesNotExist:
            raise serializers.ValidationError({"session_game_id": "Session game not found"})

        # Check if session is still active
        if session_game.session.end_time is not None:
            raise serializers.ValidationError({"session_game_id": "Session has already ended"})

        # Get user's cafe
        user = self.context['request'].user
        cafe = user.cafe
        if not cafe:
            raise serializers.ValidationError({"session_game_id": "User is not associated with any cafe"})

        # Check if session belongs to user's cafe
        if session_game.session.table.cafe != cafe:
            raise serializers.ValidationError({"session_game_id": "Session does not belong to your cafe"})

        # Store validated object for use in save method
        self._validated_session_game = session_game
        return data

    def save(self):
        session_game = self._validated_session_game
        cafe_game = session_game.cafe_game

        # Delete the session game
        session_game.delete()

        # Decrement in_use counter
        cafe_game.in_use -= 1
        cafe_game.save()

        return session_game
    