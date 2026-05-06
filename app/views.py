# services/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Service, Category, SubCategory, PaymentReceipt
from .forms import ServiceCreateForm, PaymentReceiptForm


# ====================== ASOSIY SAHIFALAR ======================
def home(request):
    featured_services = Service.objects.filter(status='active').order_by('-created_at')[:8]
    main_categories = Category.objects.filter(is_active=True).order_by('order')
    
    context = {
        'featured_services': featured_services,
        'main_categories': main_categories,
    }
    return render(request, 'home.html', context)


def service_list(request):
    services = Service.objects.filter(status='active').order_by('-created_at')
    
    category_id = request.GET.get('category')
    subcategory_id = request.GET.get('subcategory')
    
    if category_id:
        services = services.filter(category_id=category_id)
    if subcategory_id:
        services = services.filter(subcategory_id=subcategory_id)
    
    context = {
        'services': services,
        'main_categories': Category.objects.filter(is_active=True).order_by('order'),
    }
    return render(request, 'services/service_list.html', context)


def category_list(request):
    """Barcha kategoriyalar va subkategoriyalar sahifasi"""
    main_categories = Category.objects.filter(is_active=True).prefetch_related('subcategories').order_by('order')
    context = {
        'main_categories': main_categories,
    }
    return render(request, 'services/category_list.html', context)


# ====================== XIZMATLAR ======================
@login_required
def service_create(request):
    if request.method == 'POST':
        form = ServiceCreateForm(request.POST)
        if form.is_valid():
            service = form.save(commit=False)
            service.user = request.user
            service.save()
            messages.success(request, "Xizmat muvaffaqiyatli joylandi!")
            return redirect('my_services')
    else:
        form = ServiceCreateForm()

    context = {
        'form': form,
        'main_categories': Category.objects.filter(is_active=True).order_by('order'),
    }
    return render(request, 'services/service_create.html', context)


@login_required
def my_services(request):
    services = Service.objects.filter(user=request.user).order_by('-created_at')
    context = {'services': services}
    return render(request, 'services/my_services.html', context)


@login_required
def service_edit(request, pk):
    service = get_object_or_404(Service, pk=pk, user=request.user)
    if request.method == 'POST':
        form = ServiceCreateForm(request.POST, instance=service)
        if form.is_valid():
            form.save()
            messages.success(request, "Xizmat yangilandi!")
            return redirect('my_services')
    else:
        form = ServiceCreateForm(instance=service)

    context = {'form': form, 'service': service}
    return render(request, 'services/service_edit.html', context)


@login_required
def service_delete(request, pk):
    service = get_object_or_404(Service, pk=pk, user=request.user)
    if request.method == 'POST':
        service.delete()
        messages.success(request, "Xizmat o‘chirildi!")
        return redirect('my_services')
    return render(request, 'services/service_confirm_delete.html', {'service': service})


# ====================== PRO TARIF VA TO‘LOV ======================
@login_required
def activate_pro(request, pk):
    """Oddiy tarifdagi xizmatni Pro ga o‘tkazish uchun to‘lov sahifasiga yo‘naltirish"""
    service = get_object_or_404(Service, pk=pk, user=request.user)
    return redirect('payment_receipt')


@login_required
def payment_receipt(request):
    """Pro tarif uchun chek yuborish"""
    if request.method == 'POST':
        form = PaymentReceiptForm(request.POST, request.FILES)
        if form.is_valid():
            receipt = form.save(commit=False)
            receipt.user = request.user
            receipt.save()
            messages.success(request, "To‘lov cheki muvaffaqiyatli yuborildi. Admin tasdiqlagandan keyin Pro tarifga o‘tasiz.")
            return redirect('my_services')
    else:
        form = PaymentReceiptForm()

    context = {
        'form': form,
    }
    return render(request, 'services/payment_receipt.html', context)


# ====================== CHIQISH ======================
@login_required
def logout_view(request):
    from django.contrib.auth import logout
    logout(request)
    messages.info(request, "Tizimdan chiqdingiz.")
    return redirect('home')

from django.http import JsonResponse
from .models import SubCategory

def load_subcategories(request):
    category_id = request.GET.get('category_id')
    if category_id:
        subcategories = SubCategory.objects.filter(category_id=category_id, is_active=True).values('id', 'name')
        return JsonResponse(list(subcategories), safe=False)
    return JsonResponse([], safe=False)

from django.http import JsonResponse
from .models import SubCategory

def load_subcategories(request):
    category_id = request.GET.get('category_id')
    if category_id:
        subcategories = SubCategory.objects.filter(category_id=category_id, is_active=True).values('id', 'name')
        return JsonResponse(list(subcategories), safe=False)
    return JsonResponse([], safe=False)

def service_detail(request, pk):
    service = get_object_or_404(Service, pk=pk, status='active')
    context = {'service': service}
    context['yandex_api_key'] = 'cc48e013-c145-4d97-9794-bdaa21d456e6&lang'
    return render(request, 'services/service_detail.html', context)
from django.contrib.auth import get_user_model
from django.db import models
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_http_methods
from .models import Service, ChatMessage

User = get_user_model()  # muhim: almashtirilgan User modeli uchun


def get_chat_messages(request, service_id):
    service = get_object_or_404(Service, id=service_id)
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'Unauthorized'}, status=403)
    # Faqat xizmat egasi yoki xabar yozgan foydalanuvchi ko‘rishi mumkin
    if request.user == service.user:
        messages = ChatMessage.objects.filter(service=service)
    else:
        messages = ChatMessage.objects.filter(service=service, sender=request.user) | ChatMessage.objects.filter(service=service, receiver=request.user)
    # ... qolgan qismi
    
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from .models import Service, ChatMessage

@require_POST
@csrf_exempt   # anonim foydalanuvchi uchun CSRF token talab qilmaslik (yoki token yuborish)
def send_chat_message(request, service_id):
    service = get_object_or_404(Service, id=service_id)
    receiver = service.user  # xizmat egasi

    # Anonim foydalanuvchi ma’lumotlari
    guest_name = request.POST.get('guest_name')
    guest_phone = request.POST.get('guest_phone')
    message_text = request.POST.get('message', '').strip()
    is_location = request.POST.get('is_location') == 'true'
    lat = request.POST.get('latitude')
    lon = request.POST.get('longitude')

    # Agar ro‘yxatdan o‘tgan foydalanuvchi bo‘lsa
    if request.user.is_authenticated:
        sender = request.user
        guest_name = None
        guest_phone = None
    else:
        sender = None
        if not guest_name or not guest_phone:
            return JsonResponse({'error': 'Ism, familiya va telefon raqam kiriting'}, status=400)

    if not is_location and not message_text:
        return JsonResponse({'error': 'Xabar yoki lokatsiya kerak'}, status=400)

    msg = ChatMessage.objects.create(
        service=service,
        sender=sender,
        receiver=receiver,
        message=message_text if not is_location else '',
        is_location=is_location,
        latitude=lat if is_location else None,
        longitude=lon if is_location else None,
        guest_name=guest_name,
        guest_phone=guest_phone
    )
    return JsonResponse({'status': 'ok', 'message_id': msg.id})
@login_required
def unread_chat_count(request):
    """Joriy foydalanuvchining o'qilmagan xabarlar soni"""
    count = ChatMessage.objects.filter(receiver=request.user, is_read=False).count()
    return JsonResponse({'unread_count': count})

from django.db.models import Count, Q, OuterRef, Subquery
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from .models import ChatMessage, Service
from django.utils import timezone

def chat_list(request):
    if not request.user.is_authenticated:
        return redirect('phone_login')
    user = request.user
    received_messages = ChatMessage.objects.filter(receiver=user).order_by('-created_at')
    chats = {}
    for msg in received_messages:
        if msg.sender:
            key = f"user_{msg.sender.id}"
            if key not in chats:
                # identifier hech qachon bo‘sh bo‘lmaydi
                chats[key] = {
                    'name': msg.sender.get_full_name() or str(msg.sender.phone),
                    'type': 'user',
                    'identifier': str(msg.sender.id),
                    'last_message': msg.message,
                    'last_time': msg.created_at,
                    'unread_count': ChatMessage.objects.filter(receiver=user, sender=msg.sender, is_read=False).count(),
                }
            else:
                if msg.created_at > chats[key]['last_time']:
                    chats[key]['last_message'] = msg.message
                    chats[key]['last_time'] = msg.created_at
        else:
            # Mehmon – phone maydoni bo‘sh bo‘lishi mumkin, shuning uchun tekshirish kerak
            guest_phone = msg.guest_phone
            if not guest_phone:
                continue  # telefondan mahrum xabarni o‘tkazib yuboramiz
            key = f"guest_{guest_phone}"
            if key not in chats:
                chats[key] = {
                    'name': f"{msg.guest_name} (mehmon)",
                    'type': 'guest',
                    'identifier': guest_phone,
                    'last_message': msg.message,
                    'last_time': msg.created_at,
                    'unread_count': ChatMessage.objects.filter(receiver=user, sender=None, guest_phone=guest_phone, is_read=False).count(),
                }
            else:
                if msg.created_at > chats[key]['last_time']:
                    chats[key]['last_message'] = msg.message
                    chats[key]['last_time'] = msg.created_at
    # Faqat identifier mavjud bo‘lgan chatlarni olish
    chat_list = [c for c in chats.values() if c['identifier']]
    chat_list.sort(key=lambda x: x['last_time'], reverse=True)
    return render(request, 'services/chat_list.html', {'chat_list': chat_list})

def chat_detail(request, chat_type, identifier):
    if not request.user.is_authenticated:
        return redirect('phone_login')
    user = request.user

    if chat_type == 'user':
        # identifier -> user id
        partner = get_object_or_404(User, id=identifier)
        # IKKALA YO'NALISHDAGI XABARLAR: user -> partner VA partner -> user
        messages = ChatMessage.objects.filter(
            models.Q(sender=user, receiver=partner) | models.Q(sender=partner, receiver=user)
        ).order_by('created_at')
        # O‘qilmagan xabarlarni o‘qilgan deb belgilash
        messages.filter(receiver=user, sender=partner, is_read=False).update(is_read=True)
        context = {
            'is_guest': False,
            'partner': partner,
            'messages': messages,
        }
    else:  # guest
        guest_phone = identifier
        # Faqat shu mehmondan kelgan va shu mehmonga yuborilgan xabarlar? 
        # Mehmon hech qachon sender=None bo‘ladi, receiver esa xizmat egasi. 
        # Xizmat egasidan mehmonga javob yo‘q (chunki mehmon anonim). 
        # Shuning uchun faqat mehmondan kelgan xabarlarni ko‘rsatamiz.
        messages = ChatMessage.objects.filter(
            receiver=user, sender=None, guest_phone=guest_phone
        ).order_by('created_at')
        guest_name = messages.first().guest_name if messages.exists() else 'Mehmon'
        messages.filter(receiver=user, is_read=False).update(is_read=True)
        context = {
            'is_guest': True,
            'guest_name': guest_name,
            'guest_phone': guest_phone,
            'messages': messages,
        }

    # Birinchi xabardan service_id olish (xabar yuborish uchun kerak)
    first_msg = messages.first()
    context['service_id'] = first_msg.service.id if first_msg else None
    context['yandex_api_key'] = 'cc48e013-c145-4d97-9794-bdaa21d456e6&lang=uz_UZ'
    return render(request, 'services/chat_detail.html', context)

from django.contrib.auth import get_user_model
User = get_user_model()

def send_guest_message(request, service_id):
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    service = get_object_or_404(Service, id=service_id)
    receiver = service.user  # xizmat egasi

    # Sessiyadan mehmon ma’lumotlarini olish yoki POST dan olish
    guest_name = request.session.get(f'guest_name_{service_id}')
    guest_phone = request.session.get(f'guest_phone_{service_id}')
    if not guest_name or not guest_phone:
        guest_name = request.POST.get('guest_name')
        guest_phone = request.POST.get('guest_phone')
        if not guest_name or not guest_phone:
            return JsonResponse({'error': 'Ism, familiya va telefon raqam kerak'}, status=400)
        # Sessiyaga saqlaymiz
        request.session[f'guest_name_{service_id}'] = guest_name
        request.session[f'guest_phone_{service_id}'] = guest_phone

    message_text = request.POST.get('message')
    is_location = request.POST.get('is_location') == 'true'
    lat = request.POST.get('latitude')
    lon = request.POST.get('longitude')

    if not is_location and not message_text:
        return JsonResponse({'error': 'Xabar yoki lokatsiya kerak'}, status=400)

    ChatMessage.objects.create(
        service=service,
        sender=None,  # anonim
        receiver=receiver,
        message=message_text if not is_location else '',
        is_location=is_location,
        latitude=lat if is_location else None,
        longitude=lon if is_location else None,
        guest_name=guest_name,
        guest_phone=guest_phone
    )
    return JsonResponse({'status': 'ok'})