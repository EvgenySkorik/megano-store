from django.contrib import admin

from .models import Order, OrderItem


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['id', 'fullName', 'totalCost', 'status', 'createdAt']
    list_filter = ['status', 'deliveryType', 'paymentType']
    search_fields = ['fullName', 'email']
    inlines = [OrderItemInline]
