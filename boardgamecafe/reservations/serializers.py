# reservations/serializers.py
from zoneinfo import ZoneInfo

from dateutil.parser import parse
from rest_framework import serializers
from django.utils import timezone
from datetime import datetime
from analytics.serializers import GameUsageSerializer
from cafe.models import Table, TableStatus
from .models import Session, Reservation, ReservationStatus, SessionCustomer, CafeGame, SessionGame
from django.utils import timezone
from jalali_date import datetime2jalali, date2jalali


class SessionCreateSerializer(serializers.ModelSerializer):
    table_id = serializers.IntegerField()
    reservation_id = serializers.IntegerField(required=False, allow_null=True)
    start_date = serializers.DateField()
    start_time = serializers.TimeField()
    customer_count = serializers.IntegerField(min_value=1)
    games = serializers.ListField(
        child=serializers.IntegerField(),
        required=False,
        default=list
    )

    class Meta:
        model = Session
        fields = ['table_id', 'reservation_id', 'start_date', 'start_time', 'customer_count', 'games']

    def validate(self, data):
        user = self.context['request'].user
        cafe = user.cafe
        if not cafe:
            raise serializers.ValidationError({"table_id": "User is not associated with any cafe"})

        try:
            table = Table.objects.get(table_id=data['table_id'], cafe=cafe)
        except Table.DoesNotExist:
            raise serializers.ValidationError(
                {"table_id": f"Table with ID {data['table_id']} not found in cafe {cafe.name}"})

        try:
            start_datetime = datetime.combine(data['start_date'], data['start_time'])
            start_datetime = timezone.make_aware(start_datetime)
        except ValueError:
            raise serializers.ValidationError({"start_date": "Invalid start_date or start_time format"})

        if table.status.name == "در حال استفاده":
            raise serializers.ValidationError({"table_id": "Table is already in use"})

        if 'reservation_id' in data and data['reservation_id'] is not None:
            try:
                reservation = Reservation.objects.get(reservation_id=data['reservation_id'])
                if reservation.end_time is not None and start_datetime > reservation.end_time:
                    raise serializers.ValidationError(
                        {"start_time": "Session start time must be before reservation end time"})
            except Reservation.DoesNotExist:
                raise serializers.ValidationError({"reservation_id": "Reservation not found"})

        customer_count = data.get('customer_count')
        if customer_count < 1:
            raise serializers.ValidationError({"customer_count": "Customer count must be at least 1"})

        games = data.get('games', [])
        for game_id in games:
            try:
                cafe_game = CafeGame.objects.get(cafe_game_id=game_id, cafe=cafe)
                if cafe_game.in_use >= cafe_game.count:
                    raise serializers.ValidationError({"games": f"Game {cafe_game.game.name} is not available"})
            except CafeGame.DoesNotExist:
                raise serializers.ValidationError({"games": f"Game with ID {game_id} not found in your cafe"})

        self._validated_table = table
        self._validated_start_time = start_datetime
        return data

    def create(self, validated_data):
        table = self._validated_table
        start_time = self._validated_start_time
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
            start_time=start_time
        )

        created_customers = []
        for i in range(validated_data['customer_count']):
            customer = SessionCustomer.objects.create(
                session=session,
                name=f"مشتری {i + 1}",
                join_time=start_time
            )
            created_customers.append(customer)

        created_games = []
        for game_id in validated_data.get('games', []):
            cafe_game = CafeGame.objects.get(cafe_game_id=game_id)
            session_game = SessionGame.objects.create(
                session=session,
                cafe_game=cafe_game
            )
            cafe_game.in_use += 1
            cafe_game.save()
            game_usage_data = {
                'cafe_id': cafe_game.cafe.cafe_id,
                'game_id': cafe_game.cafe_game_id,
                'usage_date': session.start_time
            }
            game_usage_serializer = GameUsageSerializer(data=game_usage_data)
            if game_usage_serializer.is_valid():
                game_usage_serializer.save()
            else:
                raise serializers.ValidationError({"game_usage": game_usage_serializer.errors})
            created_games.append(session_game)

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
            session=obj,
            leave_time__isnull=True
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
        if obj.start_time:
            # تبدیل تاریخ میلادی به جلالی
            return date2jalali(obj.start_time).strftime('%Y/%m/%d')
        return None

    def get_start_time(self, obj):
        return obj.start_time.strftime('%H:%M:%S') if obj.start_time else None

    def get_end_date(self, obj):
        if obj.end_time:
            # تبدیل تاریخ میلادی به جلالی
            return date2jalali(obj.end_time).strftime('%Y/%m/%d')
        return None

    def get_end_time(self, obj):
        return obj.end_time.strftime('%H:%M:%S') if obj.end_time else None


class SessionDetailSerializer(serializers.ModelSerializer):
    table_number = serializers.IntegerField(source='table.table_number')
    cafe_name = serializers.CharField(source='table.cafe.name')
    customers = serializers.SerializerMethodField()
    games = serializers.SerializerMethodField()
    start_date = serializers.SerializerMethodField()
    start_time = serializers.SerializerMethodField()
    end_date = serializers.SerializerMethodField()
    end_time = serializers.SerializerMethodField()

    class Meta:
        model = Session
        fields = [
            'session_id',
            'table_number',
            'cafe_name',
            'start_date',
            'start_time',
            'end_date',
            'end_time',
            'customers',
            'games'
        ]

    def get_customers(self, obj):
        customers = SessionCustomer.objects.filter(session=obj)
        return [
            {
                'customer_id': customer.customer_id,
                'name': customer.name,
                'join_date': date2jalali(customer.join_time).strftime('%Y/%m/%d') if customer.join_time else None,
                'join_time': customer.join_time.strftime('%H:%M:%S') if customer.join_time else None,
                'leave_date': date2jalali(customer.leave_time).strftime('%Y/%m/%d') if customer.leave_time else None,
                'leave_time': customer.leave_time.strftime('%H:%M:%S') if customer.leave_time else None
            }
            for customer in customers
        ]

    def get_games(self, obj):
        return [
            {
                'cafe_game_id': sg.cafe_game.cafe_game_id,
                'name': sg.cafe_game.game.name
            }
            for sg in SessionGame.objects.filter(session=obj)
        ]

    def get_start_date(self, obj):
        if obj.start_time:
            # تبدیل تاریخ میلادی به جلالی
            return date2jalali(obj.start_time).strftime('%Y/%m/%d')
        return None

    def get_start_time(self, obj):
        return obj.start_time.strftime('%H:%M:%S') if obj.start_time else None

    def get_end_date(self, obj):
        if obj.end_time:
            # تبدیل تاریخ میلادی به جلالی
            return date2jalali(obj.end_time).strftime('%Y/%m/%d')
        return None

    def get_end_time(self, obj):
        return obj.end_time.strftime('%H:%M:%S') if obj.end_time else None


class SessionUpdateSerializer(serializers.Serializer):
    end_date = serializers.DateField(required=False, allow_null=True)
    end_time = serializers.TimeField(required=False, allow_null=True)
    customers = serializers.ListField(
        child=serializers.DictField(allow_empty=True),
        required=False,
        default=list
    )
    games = serializers.ListField(
        child=serializers.IntegerField(),
        required=False,
        default=list
    )

    def validate(self, data):
        session_id = self.context.get('session_id')
        if not session_id:
            raise serializers.ValidationError({"session_id": "Session ID is required"})

        try:
            session = Session.objects.get(session_id=session_id)
        except Session.DoesNotExist:
            raise serializers.ValidationError({"session_id": "Session not found"})

        user = self.context['request'].user
        cafe = user.cafe
        if not cafe:
            raise serializers.ValidationError({"session_id": "User is not associated with any cafe"})

        if session.table.cafe != cafe:
            raise serializers.ValidationError({"session_id": "Session does not belong to your cafe"})

        end_date = data.get('end_date')
        end_time = data.get('end_time')
        if end_date and end_time:
            try:
                end_datetime = datetime.combine(end_date, end_time)
                end_datetime = timezone.make_aware(end_datetime)
                if session.end_time is not None:
                    raise serializers.ValidationError({"end_time": "Session has already ended"})
                if end_datetime < session.start_time:
                    raise serializers.ValidationError({"end_time": "End time cannot be before start time"})
                data['end_time'] = end_datetime
            except ValueError:
                raise serializers.ValidationError({"end_time": "Invalid end_date or end_time format"})
        elif end_date or end_time:
            raise serializers.ValidationError({"end_time": "Both end_date and end_time must be provided together"})

        customers = data.get('customers', [])
        for i, customer_data in enumerate(customers):
            if not isinstance(customer_data, dict):
                raise serializers.ValidationError({"customers": f"Customer at index {i} must be a dictionary"})

            customer_id = customer_data.get('customer_id')
            if customer_id:
                # ویرایش مشتری موجود
                try:
                    customer_id = int(customer_id)
                    customer = SessionCustomer.objects.get(customer_id=customer_id, session=session)
                except (ValueError, TypeError):
                    raise serializers.ValidationError({"customers": f"Customer ID at index {i} must be an integer"})
                except SessionCustomer.DoesNotExist:
                    raise serializers.ValidationError(
                        {"customers": f"Customer with ID {customer_id} not found in this session"})
            else:
                # افزودن مشتری جدید
                if not customer_data.get('join_time'):
                    raise serializers.ValidationError(
                        {"customers": f"Customer at index {i} must have a 'join_time' field for new customers"})

            # Parse join_time
            join_time = customer_data.get('join_time')
            if join_time:
                try:
                    if isinstance(join_time, str):
                        join_time = parse(join_time)  # Parse ISO 8601 string
                        if not timezone.is_aware(join_time):
                            join_time = timezone.make_aware(join_time)
                    customer_data['join_time'] = join_time
                    if join_time < session.start_time:
                        raise serializers.ValidationError(
                            {"customers": f"Customer {i}'s join time cannot be before session start time"})
                except ValueError:
                    raise serializers.ValidationError({
                                                          "customers": f"Invalid join_time format for customer {i}. Expected ISO 8601 format (e.g., '2025-05-22T14:00:00Z')"})

            # Parse leave_time
            leave_time = customer_data.get('leave_time')
            if leave_time:
                try:
                    if isinstance(leave_time, str):
                        leave_time = parse(leave_time)  # Parse ISO 8601 string
                        if not timezone.is_aware(leave_time):
                            leave_time = timezone.make_aware(leave_time)
                    customer_data['leave_time'] = leave_time
                    if leave_time < (join_time or session.start_time):
                        raise serializers.ValidationError({
                                                              "customers": f"Customer {i}'s leave time cannot be before join time or session start time"})
                except ValueError:
                    raise serializers.ValidationError({
                                                          "customers": f"Invalid leave_time format for customer {i}. Expected ISO 8601 format (e.g., '2025-05-22T14:00:00Z')"})

        games = data.get('games', [])
        for game_id in games:
            try:
                cafe_game = CafeGame.objects.get(cafe_game_id=game_id, cafe=cafe)
                if cafe_game.in_use >= cafe_game.count and not SessionGame.objects.filter(session=session,
                                                                                          cafe_game=cafe_game).exists():
                    raise serializers.ValidationError({"games": f"Game {cafe_game.game.name} is not available"})
            except CafeGame.DoesNotExist:
                raise serializers.ValidationError({"games": f"Game with ID {game_id} not found in your cafe"})

        self._validated_session = session
        return data

    def save(self):
        session = self._validated_session
        response_data = {
            "status": "Session updated successfully",
            "session_id": session.session_id,
            "customers": [],
            "assigned_games": [],
            "unassigned_games": []
        }

        if 'end_time' in self.validated_data and self.validated_data['end_time'] is not None:
            session.end_time = self.validated_data['end_time']
            session.save()
            table = session.table
            if Reservation.objects.filter(table=table, status=ReservationStatus.objects.get(name="رزرو شده")).exists():
                table.status = TableStatus.objects.get(name="رزرو شده")
            else:
                table.status = TableStatus.objects.get(name="در دسترس")
            table.save()

            if session.reservation:
                reservation = session.reservation
                reservation.status = ReservationStatus.objects.get(name="تکمیل شده")
                reservation.save()

            SessionCustomer.objects.filter(
                session=session,
                leave_time__isnull=True
            ).update(leave_time=self.validated_data['end_time'])

            response_data["end_time"] = session.end_time

        customers = self.validated_data.get('customers', [])
        for customer_data in customers:
            customer_id = customer_data.get('customer_id')
            if customer_id:
                # ویرایش مشتری موجود
                customer = SessionCustomer.objects.get(customer_id=customer_id, session=session)
                customer.name = customer_data.get('name',
                                                  customer.name) or f"مشتری {SessionCustomer.objects.filter(session=session).count()}"
                customer.join_time = customer_data.get('join_time', customer.join_time)
                customer.leave_time = customer_data.get('leave_time', customer.leave_time)
            else:
                # افزودن مشتری جدید
                customer = SessionCustomer.objects.create(
                    session=session,
                    name=customer_data.get(
                        'name') or f"مشتری {SessionCustomer.objects.filter(session=session).count() + 1}",
                    join_time=customer_data.get('join_time'),
                    leave_time=customer_data.get('leave_time')
                )
            customer.save()
            response_data["customers"].append({
                "customer_id": customer.customer_id,
                "name": customer.name,
                "join_time": customer.join_time,
                "leave_time": customer.leave_time
            })

        requested_games = set(self.validated_data.get('games', []))
        current_games = set(sg.cafe_game.cafe_game_id for sg in SessionGame.objects.filter(session=session))

        games_to_assign = requested_games - current_games
        games_to_unassign = current_games - requested_games

        for game_id in games_to_assign:
            cafe_game = CafeGame.objects.get(cafe_game_id=game_id)
            session_game = SessionGame.objects.create(
                session=session,
                cafe_game=cafe_game
            )
            cafe_game.in_use += 1
            cafe_game.save()
            game_usage_data = {
                'cafe_id': cafe_game.cafe.cafe_id,
                'game_id': cafe_game.cafe_game_id,
                'usage_date': session.start_time
            }
            game_usage_serializer = GameUsageSerializer(data=game_usage_data)
            if game_usage_serializer.is_valid():
                game_usage_serializer.save()
            else:
                raise serializers.ValidationError({"game_usage": game_usage_serializer.errors})
            response_data["assigned_games"].append({
                "session_game_id": session_game.session_game_id,
                "game_name": session_game.cafe_game.game.name
            })

        for game_id in games_to_unassign:
            session_game = SessionGame.objects.get(session=session, cafe_game__cafe_game_id=game_id)
            cafe_game = session_game.cafe_game
            response_data["unassigned_games"].append({
                "session_game_id": session_game.session_game_id,
                "game_name": cafe_game.game.name
            })
            session_game.delete()
            cafe_game.in_use -= 1
            cafe_game.save()

        return response_data


class ReservationSerializer(serializers.ModelSerializer):
    table_id = serializers.IntegerField(write_only=True)
    cafe_game_id = serializers.IntegerField(write_only=True, required=False, allow_null=True)
    table_number = serializers.CharField(source='table.table_number', read_only=True)
    status = serializers.CharField(required=False)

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
            'cafe_game_id',
            'cafe_game',
            'status',
            'created_at',
        ]
        read_only_fields = ['reservation_id', 'created_at']

    def to_representation(self, instance):
        rep = super().to_representation(instance)
        rep['status'] = instance.status.name if instance.status else None
        if instance.cafe_game:
            rep['cafe_game'] = {
                'cafe_game_id': instance.cafe_game.cafe_game_id,
                'game_name': instance.cafe_game.game.name if instance.cafe_game.game else None,
            }
        else:
            rep['cafe_game'] = None

        def split_datetime_jalali(dt):
            if dt:
                iran_tz = ZoneInfo("Asia/Tehran")
                dt_iran = dt.astimezone(iran_tz)
                j_date = date2jalali(dt_iran)
                return j_date.strftime('%Y/%m/%d'), dt_iran.strftime('%H:%M:%S')
            return None, None

        rep['start_date'], rep['start_clock'] = split_datetime_jalali(instance.start_time)
        rep['end_date'], rep['end_clock'] = split_datetime_jalali(instance.end_time)
        rep['created_date'], rep['created_clock'] = split_datetime_jalali(instance.created_at)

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

        cafe_game_id = self.initial_data.get('cafe_game_id')
        if cafe_game_id:
            try:
                cafe_game = CafeGame.objects.get(cafe_game_id=cafe_game_id, cafe=user.cafe)
                data['cafe_game'] = cafe_game
            except CafeGame.DoesNotExist:
                raise serializers.ValidationError({'cafe_game': 'This game not found in your cafe.'})

        if 'status' in data:
            status_name = data['status']
            try:
                data['status'] = ReservationStatus.objects.get(name=status_name)
            except ReservationStatus.DoesNotExist:
                raise serializers.ValidationError(
                    {'status': 'وضعیت نامعتبر است. مقادیر مجاز رزرو شده یا تکمیل شده هستند.'})

        return data

    def update_table_status_if_needed(self, table):

        in_use_status = TableStatus.objects.get(name="در حال استفاده")
        reserved_status = TableStatus.objects.get(name="رزرو شده")
        available_status = TableStatus.objects.get(name="در دسترس")

        if table.status == in_use_status:
            return

        upcoming_reservations = Reservation.objects.filter(
            table=table,
            start_time__gte=timezone.now(),
            status__name="رزرو شده"
        ).exists()

        if table.status == reserved_status and upcoming_reservations:
            return

        table.status = available_status
        table.save()

    def create(self, validated_data):
        table = getattr(self, '_validated_table', None)
        if not table:
            raise serializers.ValidationError({'table_id': 'Table is required'})

        reserved_status = TableStatus.objects.get(name="رزرو شده")
        if table.status == TableStatus.objects.get(name="در دسترس"):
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

        # Reset alert_sent if start_time is changed
        if 'start_time' in validated_data and validated_data['start_time'] != instance.start_time:
            instance.alert_sent = False

        instance.start_time = validated_data.get('start_time', instance.start_time)
        instance.end_time = validated_data.get('end_time', instance.end_time)
        instance.number_of_people = validated_data.get('number_of_people', instance.number_of_people)

        if 'status' in validated_data:
            instance.status = validated_data['status']
            if validated_data['status'].name == "تکمیل شده":
                from django.utils import timezone
                instance.end_time = timezone.now()

        if 'cafe_game_id' in self.initial_data:
            instance.cafe_game = validated_data.get('cafe_game', instance.cafe_game)
        instance.save()

        #   Check and update table status if status changed to "تکمیل شده"
        if 'status' in validated_data and validated_data['status'].name == "تکمیل شده":
            self.update_table_status_if_needed(instance.table)

        return instance

