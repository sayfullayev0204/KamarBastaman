from django.contrib import admin
from .models import Category, Service, ServiceImage, PaymentReceipt, Order, UserCategory

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name',  'is_active', 'order')
    list_filter = ['is_active']


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ('title', 'user', 'category', 'tariff', 'status', 'created_at')
    list_filter = ('tariff', 'status', 'category')


@admin.register(PaymentReceipt)
class PaymentReceiptAdmin(admin.ModelAdmin):
    list_display = ('user', 'amount', 'status', 'created_at')
    list_filter = ('status',)
    actions = ['approve_receipt']

    def approve_receipt(self, request, queryset):
        for receipt in queryset:
            if receipt.status == 'pending':
                receipt.status = 'approved'
                # Userning barcha xizmatlarini Pro ga o'tkazish
                Service.objects.filter(user=receipt.user).update(tariff='pro', expires_at=None)
                receipt.save()
        self.message_user(request, "Tanlangan to'lovlar tasdiqlandi va Pro tarifga o'tkazildi.")
    approve_receipt.short_description = "Tasdiqlash va Pro ga o'tkazish"


admin.site.register([ServiceImage, Order, UserCategory])