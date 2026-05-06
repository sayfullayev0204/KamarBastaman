from django.db import models
from django.utils import timezone
from django.contrib.auth import get_user_model
from datetime import timedelta

User = get_user_model()


# services/models.py
from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone
from datetime import timedelta

User = get_user_model()


class Category(models.Model):
    """Asosiy Kategoriyalar (Salomatlik, Ta'lim, Uy xizmatlari va h.k.)"""
    name = models.CharField(max_length=200, verbose_name="Asosiy Kategoriya")
    slug = models.SlugField(unique=True)
    icon = models.CharField(max_length=100, blank=True)
    is_active = models.BooleanField(default=True)
    order = models.IntegerField(default=0)

    class Meta:
        verbose_name_plural = "1. Asosiy Kategoriyalar"
        ordering = ['order']

    def __str__(self):
        return self.name


class SubCategory(models.Model):
    """Subkategoriyalar"""
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='subcategories')
    name = models.CharField(max_length=200, verbose_name="Subkategoriya nomi")
    slug = models.SlugField(unique=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name_plural = "2. Subkategoriyalar"
        ordering = ['category', 'name']

    def __str__(self):
        return f"{self.category.name} → {self.name}"


class Service(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='services')
    
    category = models.ForeignKey(Category, on_delete=models.CASCADE, verbose_name="Asosiy Kategoriya")
    subcategory = models.ForeignKey(SubCategory, on_delete=models.CASCADE, verbose_name="Subkategoriya")
    
    title = models.CharField(max_length=255)
    description = models.TextField()
    price = models.DecimalField(max_digits=12, decimal_places=2)
    price_type = models.CharField(max_length=20, choices=[('som', "so'm"), ('negotiable', 'Kelishiladi')], default='som')

    address = models.TextField(blank=True)
    latitude = models.FloatField(blank=True, null=True)
    longitude = models.FloatField(blank=True, null=True)

    tariff = models.CharField(max_length=10, choices=[('simple', 'Oddiy'), ('pro', 'Pro')], default='simple')
    status = models.CharField(max_length=10, choices=[('active', 'Faol'), ('expired', 'Muddati tugagan')], default='active')

    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    views = models.PositiveIntegerField(default=0)
    contact_phone = models.CharField(max_length=20, blank=True, null=True, verbose_name="Aloqa telefoni")
    contact_telegram = models.CharField(max_length=100, blank=True, null=True, verbose_name="Telegram username")
    contact_whatsapp = models.CharField(max_length=100, blank=True, null=True, verbose_name="WhatsApp raqam")

    def save(self, *args, **kwargs):
        if not self.expires_at and self.tariff == 'simple':
            self.expires_at = timezone.now() + timedelta(days=3)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title
    
class UserCategory(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='user_categories')
    subcategory = models.ForeignKey(SubCategory, on_delete=models.CASCADE)   # Category → SubCategory
    is_main = models.BooleanField(default=False)

    class Meta:
        unique_together = ('user', 'subcategory')


class ServiceImage(models.Model):
    service = models.ForeignKey(Service, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='services/')
    uploaded_at = models.DateTimeField(auto_now_add=True)


class PaymentReceipt(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    receipt_image = models.ImageField(upload_to='receipts/')
    status = models.CharField(max_length=20, choices=[('pending', 'Kutilmoqda'), ('approved', 'Tasdiqlangan'), ('rejected', 'Rad etilgan')], default='pending')
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    reviewed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='reviewed_payments')

    def __str__(self):
        return f"{self.user.phone} - {self.amount}"


class Order(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Kutilmoqda'), ('accepted', 'Qabul qilindi'),
        ('in_progress', 'Jarayonda'), ('completed', 'Yakunlandi'), ('cancelled', 'Bekor qilindi')
    )
    customer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='customer_orders')
    service = models.ForeignKey(Service, on_delete=models.CASCADE, related_name='orders')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    message = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


class ChatMessage(models.Model):
    service = models.ForeignKey(Service, on_delete=models.CASCADE, related_name='chat_messages')
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_chat_messages', null=True, blank=True)  # registered user bo‘lishi shart emas
    receiver = models.ForeignKey(User, on_delete=models.CASCADE, related_name='received_chat_messages')
    message = models.TextField(blank=True)
    is_location = models.BooleanField(default=False)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)
    # Mehmon ma’lumotlari (faqat sender=None bo‘lganda ishlatiladi)
    guest_name = models.CharField(max_length=100, blank=True, null=True)
    guest_phone = models.CharField(max_length=20, blank=True, null=True)

    class Meta:
        ordering = ['created_at']