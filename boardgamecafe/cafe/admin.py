# cafe/admin.py
from .models import Cafe, Table, User, Reservation, Session, CafeGame, GameUsage, Invoice, Game, SessionCustomer, MenuItem, SessionGame, SessionMenuItem
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin


class UserAdmin(BaseUserAdmin):
    # فیلدهای نمایش داده‌شده در لیست کاربرها
    list_display = ('username', 'role', 'is_active', 'is_staff')
    list_filter = ('role', 'is_active', 'is_staff')

    # فیلدهای فرم ویرایش کاربر
    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        ('Personal info', {'fields': ('first_name', 'last_name', 'email')}),
        ('Permissions', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Custom fields', {'fields': ('role', 'cafe', 'created_at')}),
    )

    # فیلدهای فرم اضافه کردن کاربر جدید
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'password1', 'password2', 'role', 'cafe', 'is_active', 'is_staff'),
        }),
    )

    # فیلدهای فقط خواندنی
    readonly_fields = ('created_at',)

    # فیلدهای جستجو و مرتب‌سازی
    search_fields = ('username', 'email')
    ordering = ('username',)


# ثبت مدل‌ها
admin.site.register(User, UserAdmin)
admin.site.register(Cafe)
admin.site.register(Table)
# admin.site.register(User)
admin.site.register(Reservation)
admin.site.register(Session)
admin.site.register(CafeGame)
admin.site.register(GameUsage)
admin.site.register(Invoice)
admin.site.register(Game)
admin.site.register(SessionCustomer)
admin.site.register(MenuItem)
admin.site.register(SessionGame)
admin.site.register(SessionMenuItem)