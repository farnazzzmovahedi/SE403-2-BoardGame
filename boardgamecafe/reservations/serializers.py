# reservations/serializers.py
from rest_framework import serializers
from django.utils import timezone

from cafe.models import Table, TableStatus
from .models import Session, Reservation, ReservationStatus, SessionCustomer, CafeGame, SessionGame


class SessionCreateSerializer(serializers.ModelSerializer):
    table_id = serializers.IntegerField()
    reservation_id = serializers.IntegerField(required=False, allow_null=True)
    start_time = serializers.DateTimeField(default=timezone.now)
    customers = serializers.ListField(
        child=serializers.DictField(
            child=serializers.CharField(allow_blank=True, allow_null=True)
        ),
        required=False,
        default=list
    )
    games = serializers.ListField(
        child=serializers.IntegerField(),
        required=False,
        default=list
    )

    class Meta:
        model = Session
        fields = ['table_id', 'reservation_id', 'start_time', 'customers', 'games']

    def validate(self, data):
        # پیدا کردن کافه کاربر
        user = self.context['request'].user
        cafe = user.cafe
        if not cafe:
            raise serializers.ValidationError({"table_id": "User is not associated with any cafe"})

        # پیدا کردن Table با table_id و کافه کاربر
        try:
            table = Table.objects.get(table_id=data['table_id'], cafe=cafe)
        except Table.DoesNotExist:
            raise serializers.ValidationError({"table_id": f"Table with ID {data['table_id']} not found in cafe {cafe.name}"})

        start_time = data['start_time']

        # چک کردن وضعیت میز
        if table.status.name == "در حال استفاده":
            raise serializers.ValidationError({"table_id": "Table is already in use"})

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

        # Validate customers data
        customers = data.get('customers', [])
        for i, customer in enumerate(customers):
            if not isinstance(customer, dict):
                raise serializers.ValidationError({"customers": f"Customer at index {i} must be a dictionary"})
            if 'name' not in customer:
                raise serializers.ValidationError({"customers": f"Customer at index {i} must have a 'name' field"})
            if 'end_time' in customer and customer['end_time']:
                try:
                    end_time = timezone.datetime.strptime(customer['end_time'], '%Y-%m-%dT%H:%M:%S')
                    if end_time < start_time:
                        raise serializers.ValidationError({"customers": f"Customer {i}'s end time cannot be before session start time"})
                except ValueError:
                    raise serializers.ValidationError({"customers": f"Customer {i}'s end time must be in format YYYY-MM-DDThh:mm:ss"})

        # Validate games data
        games = data.get('games', [])
        for game_id in games:
            try:
                cafe_game = CafeGame.objects.get(cafe_game_id=game_id, cafe=cafe)
                if cafe_game.in_use >= cafe_game.count:
                    raise serializers.ValidationError({"games": f"Game {cafe_game.game.name} is not available"})
            except CafeGame.DoesNotExist:
                raise serializers.ValidationError({"games": f"Game with ID {game_id} not found in your cafe"})

        # ذخیره table برای استفاده در متد create
        self._validated_table = table
        return data

    def create(self, validated_data):
        table = self._validated_table
        reservation = None
        if 'reservation_id' in validated_data and validated_data['reservation_id'] is not None:
            reservation = Reservation.objects.get(reservation_id=validated_data['reservation_id'])
            reservation.status = ReservationStatus.objects.get(name="تکمیل شده")
            reservation.save()

        table.status = TableStatus.objects.get(name="در حال استفاده")
        table.save()

        # Create the session
        session = Session.objects.create(
            table=table,
            reservation=reservation,
            start_time=validated_data['start_time']
        )

        # Create customers for the session
        customers = validated_data.get('customers', [])
        created_customers = []
        for i, customer_data in enumerate(customers):
            name = customer_data.get('name')
            if not name:
                name = f"کاربر {i + 1} ام"
            
            end_time = None
            if 'end_time' in customer_data and customer_data['end_time']:
                end_time = timezone.datetime.strptime(customer_data['end_time'], '%Y-%m-%dT%H:%M:%S')
            
            customer = SessionCustomer.objects.create(
                session=session,
                name=name,
                join_time=validated_data['start_time'],
                leave_time=end_time
            )
            created_customers.append(customer)

        # Assign games to the session
        games = validated_data.get('games', [])
        created_games = []
        for game_id in games:
            cafe_game = CafeGame.objects.get(cafe_game_id=game_id)
            session_game = SessionGame.objects.create(
                session=session,
                cafe_game=cafe_game
            )
            cafe_game.in_use += 1
            cafe_game.save()
            created_games.append(session_game)

        # Store created objects for response
        self._created_customers = created_customers
        self._created_games = created_games
        return session


class SessionListSerializer(serializers.ModelSerializer):
    table_number = serializers.IntegerField(source='table.table_number')
    cafe_name = serializers.CharField(source='table.cafe.name')
    customers_num = serializers.SerializerMethodField()
    games = serializers.SerializerMethodField()
    start_date = serializers.SerializerMethodField()
    start_time = serializers.SerializerMethodField()
    end_date = serializers.SerializerMethodField()
    end_time = serializers.SerializerMethodField()

    class Meta:
        model = Session
        fields = [
            'cafe_name',
            'table_number',
            'session_id',
            'start_date',
            'start_time',
            'end_date',
            'end_time',
            'customers_num',
            'games'
        ]

    def get_customers_num(self, obj):
        return SessionCustomer.objects.filter(
            session=obj
        ).count()

    def get_games(self, obj):
        return [
            {
                'cafe_game_id': sg.cafe_game.cafe_game_id,
                'name': sg.cafe_game.game.name
            }
            for sg in SessionGame.objects.filter(session=obj)
        ]

    def get_start_date(self, obj):
        return obj.start_time.strftime('%Y-%m-%d') if obj.start_time else None

    def get_start_time(self, obj):
        return obj.start_time.strftime('%H:%M') if obj.start_time else None

    def get_end_date(self, obj):
        return obj.end_time.strftime('%Y-%m-%d') if obj.end_time else None

    def get_end_time(self, obj):
        return obj.end_time.strftime('%H:%M') if obj.end_time else None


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


class UpdateSessionCustomerSerializer(serializers.ModelSerializer):
    name = serializers.CharField(max_length=100, allow_blank=True, allow_null=True)
    join_time = serializers.DateTimeField()
    leave_time = serializers.DateTimeField(allow_null=True, required=False)

    class Meta:
        model = SessionCustomer
        fields = ['name', 'join_time', 'leave_time']

    def validate(self, data):
        # Get IDs from context
        session_id = self.context.get('session_id')
        customer_id = self.context.get('id')
        if not session_id or not customer_id:
            raise serializers.ValidationError({"customer_id": "Both session_id and customer_id are required"})

        # Find the SessionCustomer
        try:
            customer = SessionCustomer.objects.get(
                customer_id=customer_id,
                session_id=session_id
            )
        except SessionCustomer.DoesNotExist:
            raise serializers.ValidationError({"customer_id": "Customer not found in this session"})

        # Get user's cafe
        user = self.context['request'].user
        cafe = user.cafe
        if not cafe:
            raise serializers.ValidationError({"customer_id": "User is not associated with any cafe"})

        # Check if session belongs to user's cafe
        if customer.session.table.cafe != cafe:
            raise serializers.ValidationError({"customer_id": "Session does not belong to your cafe"})

        # Validate join_time
        join_time = data.get('join_time')
        if join_time < customer.session.start_time:
            raise serializers.ValidationError({"join_time": "Join time cannot be before session start time"})

        # Validate leave_time if provided
        leave_time = data.get('leave_time')
        if leave_time:
            if leave_time < join_time:
                raise serializers.ValidationError({"leave_time": "Leave time cannot be before join time"})
            if customer.leave_time is not None:
                raise serializers.ValidationError({"leave_time": "Customer has already left the session"})

        # Set default name if not provided
        if not data.get('name'):
            customer_count = SessionCustomer.objects.filter(session=customer.session).count()
            data['name'] = f"کاربر {customer_count} ام"

        # Store customer for use in update method
        self.instance = customer
        return data

    def create(self, validated_data):
        # This serializer is only for updating, not creating
        raise serializers.ValidationError({"error": "This serializer is only for updating, not creating"})

    def update(self, instance, validated_data):
        # Update allowed fields
        instance.name = validated_data.get('name', instance.name)
        instance.join_time = validated_data.get('join_time', instance.join_time)
        instance.leave_time = validated_data.get('leave_time', instance.leave_time)

        # Ensure session doesn't change
        if instance.session is None:
            raise serializers.ValidationError({"session": "Session cannot be null"})

        # Save the instance
        instance.save()
        return instance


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
    def validate(self, data):
        # Get IDs from context
        session_id = self.context.get('session_id')
        session_game_id = self.context.get('session_game_id')
        if not session_id or not session_game_id:
            raise serializers.ValidationError({"session_id": "Both session_id and session_game_id are required from URL"})

        # Find the session game and validate it belongs to the session from URL
        try:
            session_game = SessionGame.objects.get(
                session_game_id=session_game_id,
                session_id=session_id  # Ensure game belongs to the session from URL
            )
        except SessionGame.DoesNotExist:
            raise serializers.ValidationError({"session_game_id": "Game not found in this session"})

        # Get user's cafe
        user = self.context['request'].user
        cafe = user.cafe
        if not cafe:
            raise serializers.ValidationError({"session_id": "User is not associated with any cafe"})

        # Check if session belongs to user's cafe
        if session_game.session.table.cafe != cafe:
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
    