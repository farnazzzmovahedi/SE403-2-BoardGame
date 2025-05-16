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
        "status": openapi.Schema(type=openapi.TYPE_STRING, description="New status (e.g. رزرو شده, تکمیل شده)")
    },
    required=[]  # All optional for PATCH-like behavior
)

session_create_schema = openapi.Schema(
    type=openapi.TYPE_OBJECT,
    properties={
        "table_number": openapi.Schema(
            type=openapi.TYPE_INTEGER,
            description="Number of the table in the cafe"
        ),
        "reservation_id": openapi.Schema(
            type=openapi.TYPE_INTEGER,
            description="ID of the associated reservation (optional)",
            nullable=True
        ),
        "start_time": openapi.Schema(
            type=openapi.TYPE_STRING,
            format="date-time",
            description="Start time of the session (defaults to current time)",
            example="2025-05-16T18:00:00Z"
        ),
    },
    required=["table_number"]
)

add_customer_to_session_schema = openapi.Schema(
    type=openapi.TYPE_OBJECT,
    properties={
        "session_id": openapi.Schema(
            type=openapi.TYPE_INTEGER,
            description="ID of the session to add the customer to"
        ),
        "name": openapi.Schema(
            type=openapi.TYPE_STRING,
            description="Name of the customer (optional)",
            nullable=True
        ),
        "join_time": openapi.Schema(
            type=openapi.TYPE_STRING,
            format="date-time",
            description="Time when the customer joined the session (defaults to current time)",
            example="2025-05-16T18:00:00Z"
        ),
    },
    required=["session_id"]
)

assign_game_to_session_schema = openapi.Schema(
    type=openapi.TYPE_OBJECT,
    properties={
        "session_id": openapi.Schema(
            type=openapi.TYPE_INTEGER,
            description="ID of the session to assign the game to"
        ),
        "cafe_game_id": openapi.Schema(
            type=openapi.TYPE_INTEGER,
            description="ID of the cafe game to assign"
        ),
    },
    required=["session_id", "cafe_game_id"]
)

end_customer_session_schema = openapi.Schema(
    type=openapi.TYPE_OBJECT,
    properties={
        "customer_id": openapi.Schema(
            type=openapi.TYPE_INTEGER,
            description="ID of the customer to end their session"
        ),
        "leave_time": openapi.Schema(
            type=openapi.TYPE_STRING,
            format="date-time",
            description="Time when the customer left the session (defaults to current time)",
            example="2025-05-16T20:00:00Z"
        ),
    },
    required=["customer_id"]
)

end_session_schema = openapi.Schema(
    type=openapi.TYPE_OBJECT,
    properties={
        "session_id": openapi.Schema(
            type=openapi.TYPE_INTEGER,
            description="ID of the session to end"
        ),
        "end_time": openapi.Schema(
            type=openapi.TYPE_STRING,
            format="date-time",
            description="Time when the session ended (defaults to current time)",
            example="2025-05-16T20:00:00Z"
        ),
    },
    required=["session_id"]
)
