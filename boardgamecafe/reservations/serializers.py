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
    end_time = serializers.DateTimeField(default=timezone.now)

    def validate(self, data):
        # Get session_id from context
        session_id = self.context.get('session_id')
        if not session_id:
            raise serializers.ValidationError({"session_id": "Session ID is required"})

        # پیدا کردن Session
        try:
            session = Session.objects.get(session_id=session_id)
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
    leave_time = serializers.DateTimeField(default=timezone.now)

    def validate(self, data):
        # Get IDs from context
        session_id = self.context.get('session_id')
        customer_id = self.context.get('id')
        if not session_id or not customer_id:
            raise serializers.ValidationError({"customer_id": "Both session_id and customer_id are required"})

        # پیدا کردن SessionCustomer
        try:
            customer = SessionCustomer.objects.get(
                customer_id=customer_id,
                session_id=session_id
            )
        except SessionCustomer.DoesNotExist:
            raise serializers.ValidationError({"customer_id": "Customer not found in this session"})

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
    table_id = serializers.IntegerField(write_only=True)
    table_number = serializers.CharField(source='table.table_number', read_only=True)
    status = serializers.CharField(required=False)  # Overrides the default behavior

    class Meta:
        model = Reservation
        fields = [
            'reservation_id',
            'table_id',
            'table_number',
            'customer_name',
            'customer_phone',
            'start_time',
            'end_time',
            'number_of_people',
            'status',       # used for both input and output
            'created_at',
        ]
        read_only_fields = ['reservation_id', 'created_at']

    def to_representation(self, instance):
        rep = super().to_representation(instance)

        # Keep readable status
        rep['status'] = instance.status.name if instance.status else None

        # Helper to split datetime into date and time
        def split_datetime(dt):
            if dt:
                return dt.strftime('%Y-%m-%d'), dt.strftime('%H:%M')
            return None, None

        # Split start_time
        start_date, start_clock = split_datetime(instance.start_time)
        rep['start_date'] = start_date
        rep['start_clock'] = start_clock

        # Split end_time
        end_date, end_clock = split_datetime(instance.end_time)
        rep['end_date'] = end_date
        rep['end_clock'] = end_clock

        # Split created_at
        created_date, created_clock = split_datetime(instance.created_at)
        rep['created_date'] = created_date
        rep['created_clock'] = created_clock

        # Optionally remove original fields
        rep.pop('start_time', None)
        rep.pop('end_time', None)
        rep.pop('created_at', None)

        return rep

    def validate(self, data):
        user = self.context['request'].user
        table_id = data.get('table_id')

        if table_id:
            try:
                table = Table.objects.get(table_id=table_id, cafe=user.cafe)
                self._validated_table = table
            except Table.DoesNotExist:
                raise serializers.ValidationError({'table_id': 'This table does not exist.'})

        # Convert Persian status name to model instance
        if 'status' in data:
            status_name = data['status']
            try:
                data['status'] = ReservationStatus.objects.get(name=status_name)
            except ReservationStatus.DoesNotExist:
                raise serializers.ValidationError({'status': 'وضعیت نامعتبر است. مقادیر مجاز رزرو شده یا تکمیل شده هستند.'})

        return data

    def create(self, validated_data):
        table = getattr(self, '_validated_table', None)
        if not table:
            raise serializers.ValidationError({'table_id': 'Table is required'})

        # Set table to 'رزرو شده'
        reserved_status = TableStatus.objects.get(name="رزرو شده")
        table.status = reserved_status
        table.save()

        validated_data['table'] = table
        validated_data['status'] = ReservationStatus.objects.get(name="رزرو شده")
        return Reservation.objects.create(**validated_data)

    def update(self, instance, validated_data):
        new_table = getattr(self, '_validated_table', instance.table)

        if instance.table != new_table:
            available_status = TableStatus.objects.get(name="در دسترس")
            reserved_status = TableStatus.objects.get(name="رزرو شده")

            instance.table.status = available_status
            instance.table.save()

            new_table.status = reserved_status
            new_table.save()

        instance.table = new_table
        instance.customer_name = validated_data.get('customer_name', instance.customer_name)
        instance.customer_phone = validated_data.get('customer_phone', instance.customer_phone)
        instance.start_time = validated_data.get('start_time', instance.start_time)
        instance.end_time = validated_data.get('end_time', instance.end_time)
        instance.number_of_people = validated_data.get('number_of_people', instance.number_of_people)

        if 'status' in validated_data:
            instance.status = validated_data['status']

        instance.save()
        return instance


class AddCustomerToSessionSerializer(serializers.ModelSerializer):
    name = serializers.CharField(max_length=100, allow_blank=True, allow_null=True)
    join_time = serializers.DateTimeField(default=timezone.now)

    class Meta:
        model = SessionCustomer
        fields = ['name', 'join_time']

    def validate(self, data):
        # Get session_id from context
        session_id = self.context.get('session_id')
        if not session_id:
            raise serializers.ValidationError({"session_id": "Session ID is required"})

        # پیدا کردن Session
        try:
            session = Session.objects.get(session_id=session_id)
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
    cafe_game_id = serializers.IntegerField()

    def validate(self, data):
        # Get session_id from context
        session_id = self.context.get('session_id')
        if not session_id:
            raise serializers.ValidationError({"session_id": "Session ID is required"})

        # Find the session
        try:
            session = Session.objects.get(session_id=session_id)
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
        # Get session_id from context
        session_id = self.context.get('session_id')
        if not session_id:
            raise serializers.ValidationError({"session_id": "Session ID is required"})

        # Find the session
        try:
            session = Session.objects.get(session_id=session_id)
        except Session.DoesNotExist:
            raise serializers.ValidationError({"session_id": "Session not found"})

        # Check if session is still active
        if session.end_time is not None:
            raise serializers.ValidationError({"session_id": "Session has already ended"})

        # Find the session game
        try:
            session_game = SessionGame.objects.get(
                session_game_id=data['session_game_id'],
                session=session
            )
        except SessionGame.DoesNotExist:
            raise serializers.ValidationError({"session_game_id": "Game not found in this session"})

        # Get user's cafe
        user = self.context['request'].user
        cafe = user.cafe
        if not cafe:
            raise serializers.ValidationError({"session_id": "User is not associated with any cafe"})

        # Check if session belongs to user's cafe
        if session.table.cafe != cafe:
            raise serializers.ValidationError({"session_id": "Session does not belong to your cafe"})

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
    