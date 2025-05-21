from drf_yasg import openapi

reservation_create_schema = openapi.Schema(
    type=openapi.TYPE_OBJECT,
    properties={
        "table_id": openapi.Schema(type=openapi.TYPE_INTEGER, description="ID of the table in the cafe"),
        "customer_name": openapi.Schema(type=openapi.TYPE_STRING, description="Name of the customer"),
        "customer_phone": openapi.Schema(type=openapi.TYPE_STRING, description="Phone number of the customer"),
        "start_time": openapi.Schema(type=openapi.TYPE_STRING, format="date-time", example="2025-05-16T18:00:00Z"),
        "end_time": openapi.Schema(type=openapi.TYPE_STRING, format="date-time", example="2025-05-16T20:00:00Z"),
        "number_of_people": openapi.Schema(type=openapi.TYPE_INTEGER, description="Number of people in the reservation"),
        "cafe_game_id": openapi.Schema(
            type=openapi.TYPE_INTEGER,
            description="ID of the cafe game assigned to this reservation (optional)",
            nullable=True
        ),
        "status": openapi.Schema(
            type=openapi.TYPE_STRING,
            description="Reservation status (optional). Valid values: رزرو شده, تکمیل شده"
        ),
    },
    required=[
        "table_id",
        "customer_name",
        "customer_phone",
        "start_time",
        "number_of_people"
    ]
)

reservation_update_schema = openapi.Schema(
    type=openapi.TYPE_OBJECT,
    properties={
        "table_id": openapi.Schema(type=openapi.TYPE_INTEGER, description="New table ID, if changed"),
        "customer_name": openapi.Schema(type=openapi.TYPE_STRING),
        "customer_phone": openapi.Schema(type=openapi.TYPE_STRING),
        "start_time": openapi.Schema(type=openapi.TYPE_STRING, format="date-time"),
        "end_time": openapi.Schema(type=openapi.TYPE_STRING, format="date-time"),
        "number_of_people": openapi.Schema(type=openapi.TYPE_INTEGER),
        "cafe_game_id": openapi.Schema(
            type=openapi.TYPE_INTEGER,
            description="ID of the cafe game assigned to this reservation (optional)",
            nullable=True
        ),
        "status": openapi.Schema(type=openapi.TYPE_STRING, description="New status (e.g. رزرو شده, تکمیل شده)")
    },
    required=[]  # All optional for PATCH-like behavior
)

session_create_schema = openapi.Schema(
    type=openapi.TYPE_OBJECT,
    properties={
        'table_id': openapi.Schema(
            type=openapi.TYPE_INTEGER,
            description='ID of the table for the session'
        ),
        'reservation_id': openapi.Schema(
            type=openapi.TYPE_INTEGER,
            description='ID of the reservation associated with the session (optional)',
            nullable=True
        ),
        'start_time': openapi.Schema(
            type=openapi.TYPE_STRING,
            format='date-time',
            description='Start time of the session in YYYY-MM-DDThh:mm:ss format (defaults to current time)'
        ),
        'customers': openapi.Schema(
            type=openapi.TYPE_ARRAY,
            items=openapi.Schema(
                type=openapi.TYPE_OBJECT,
                properties={
                    'name': openapi.Schema(
                        type=openapi.TYPE_STRING,
                        description='Name of the customer (optional, defaults to "کاربر n ام")',
                        nullable=True
                    ),
                    'end_time': openapi.Schema(
                        type=openapi.TYPE_STRING,
                        format='date-time',
                        description='End time for the customer in YYYY-MM-DDThh:mm:ss format (optional)',
                        nullable=True
                    )
                }
            ),
            description='List of customers for the session (optional)',
            default=[]
        ),
        'games': openapi.Schema(
            type=openapi.TYPE_ARRAY,
            items=openapi.Schema(
                type=openapi.TYPE_INTEGER,
                description='ID of a cafe game to assign to the session'
            ),
            description='List of cafe game IDs to assign to the session (optional)',
            default=[]
        )
    },
    required=['table_id']
)

session_update_schema = openapi.Schema(
    type=openapi.TYPE_OBJECT,
    properties={
        'end_time': openapi.Schema(type=openapi.TYPE_STRING, format='date-time', description='End time of the session'),
        'customers': openapi.Schema(
            type=openapi.TYPE_ARRAY,
            items=openapi.Schema(
                type=openapi.TYPE_OBJECT,
                properties={
                    'customer_id': openapi.Schema(type=openapi.TYPE_INTEGER),
                    'name': openapi.Schema(type=openapi.TYPE_STRING, nullable=True),
                    'join_time': openapi.Schema(type=openapi.TYPE_STRING, format='date-time'),
                    'leave_time': openapi.Schema(type=openapi.TYPE_STRING, format='date-time', nullable=True)
                }
            )
        ),
        'games_to_assign': openapi.Schema(
            type=openapi.TYPE_ARRAY,
            items=openapi.Schema(type=openapi.TYPE_INTEGER)
        ),
        'games_to_unassign': openapi.Schema(
            type=openapi.TYPE_ARRAY,
            items=openapi.Schema(type=openapi.TYPE_INTEGER)
        )
    }
)
