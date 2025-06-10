# cafe/swagger_schemas.py
from drf_yasg import openapi

game_schema = openapi.Schema(
    type=openapi.TYPE_OBJECT,
    properties={
        "name": openapi.Schema(type=openapi.TYPE_STRING),
        "year_published": openapi.Schema(type=openapi.TYPE_INTEGER),
        "min_players": openapi.Schema(type=openapi.TYPE_INTEGER),
        "max_players": openapi.Schema(type=openapi.TYPE_INTEGER),
        "play_time_minutes": openapi.Schema(type=openapi.TYPE_INTEGER),
        "min_age": openapi.Schema(type=openapi.TYPE_INTEGER),
        "users_rated": openapi.Schema(type=openapi.TYPE_INTEGER),
        "rating_average": openapi.Schema(type=openapi.TYPE_NUMBER, format="float"),
        "bgg_rank": openapi.Schema(type=openapi.TYPE_INTEGER),
        "complexity_average": openapi.Schema(type=openapi.TYPE_NUMBER, format="float"),
        "owned_users": openapi.Schema(type=openapi.TYPE_INTEGER),
        "mechanics": openapi.Schema(type=openapi.TYPE_ARRAY, items=openapi.Schema(type=openapi.TYPE_STRING)),
        "domains": openapi.Schema(type=openapi.TYPE_ARRAY, items=openapi.Schema(type=openapi.TYPE_STRING)),
        "description": openapi.Schema(type=openapi.TYPE_STRING),
    },
    required=["name"]
)

add_new_game_request_schema = openapi.Schema(
    type=openapi.TYPE_OBJECT,
    properties={
        "cafe": openapi.Schema(type=openapi.TYPE_INTEGER),
        "game": game_schema,
        "count": openapi.Schema(type=openapi.TYPE_INTEGER, default=1),
    },
    required=["cafe", "game"]
)

update_game_schema = openapi.Schema(
    type=openapi.TYPE_OBJECT,
    properties={
        "count": openapi.Schema(
            type=openapi.TYPE_INTEGER,
            description="Total number of this game at the cafe",
            minimum=0
        ),
        "in_use": openapi.Schema(
            type=openapi.TYPE_INTEGER,
            description="Number of games currently in use",
            minimum=0
        ),
    },
    required=[]
)

table_create_schema = openapi.Schema(
    type=openapi.TYPE_OBJECT,
    properties={
        "table_number": openapi.Schema(type=openapi.TYPE_INTEGER, description="شماره میز"),
        "capacity": openapi.Schema(type=openapi.TYPE_INTEGER, description="ظرفیت میز"),
        "status": openapi.Schema(
            type=openapi.TYPE_STRING,
            description="وضعیت میز (در دسترس، رزرو شده و ...)",
            default="در دسترس"
        ),
    },
    required=["table_number", "capacity"]
)


session_summary_schema = openapi.Schema(
    type=openapi.TYPE_OBJECT,
    properties={
        'customers_num': openapi.Schema(
            type=openapi.TYPE_INTEGER,
            description="Number of active customers"
        ),
        'games': openapi.Schema(
            type=openapi.TYPE_ARRAY,
            items=openapi.Schema(
                type=openapi.TYPE_OBJECT,
                properties={
                    'cafe_game_id': openapi.Schema(type=openapi.TYPE_INTEGER),
                    'name': openapi.Schema(type=openapi.TYPE_STRING)
                }
            ),
            description="List of games in the session"
        ),
        'start_time': openapi.Schema(
            type=openapi.TYPE_STRING,
            format="time",
            description="Start time (HH:MM)"
        )
    }
)

list_sessions_by_table_response = openapi.Response(
    description="List of active sessions for a specific table",
    schema=openapi.Schema(
        type=openapi.TYPE_ARRAY,
        items=session_summary_schema
    )
)
