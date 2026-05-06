# accounts/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib import messages
from django.core.cache import cache
from django.contrib.auth.decorators import login_required
import random
from .models import PortfolioImage, User, OTP, SpecialistProfile
from .forms import PhoneAuthForm, OTPVerifyForm, CompleteRegistrationForm, SpecialistProfileForm
from .sms import send_otp_sms   # pastda yozaman


def phone_login(request):
    if request.user.is_authenticated:
        return redirect('home')

    form = PhoneAuthForm()
    if request.method == 'POST':
        form = PhoneAuthForm(request.POST)
        if form.is_valid():
            phone = form.cleaned_data['phone']
            
            # Eski OTP larni tozalash
            OTP.objects.filter(phone=phone, is_used=False).delete()
            
            otp_code = random.randint(100000, 999999)
            OTP.objects.create(phone=phone, code=str(otp_code))
            
            send_otp_sms(phone, otp_code)
            
            request.session['temp_phone'] = str(phone)
            messages.info(request, "SMS orqali tasdiqlash kodi yuborildi (2 daqiqa)")
            return redirect('verify_otp')

    return render(request, 'accounts/phone_login.html', {'form': form})

def verify_otp(request):
    phone = request.session.get('temp_phone')
    if not phone:
        messages.error(request, "Qaytadan raqam kiriting")
        return redirect('phone_login')

    form = OTPVerifyForm()
    
    if request.method == 'POST':
        form = OTPVerifyForm(request.POST)
        if form.is_valid():
            code = form.cleaned_data['code']
            
            # Eng yangi OTP ni olish
            otp_obj = OTP.objects.filter(
                phone=phone, 
                code=code, 
                is_used=False
            ).order_by('-created_at').first()
            
            if otp_obj and otp_obj.is_valid():
                otp_obj.is_used = True
                otp_obj.save()
                
                user, created = User.objects.get_or_create(phone=phone)
                
                if created:
                    request.session['temp_user_id'] = user.id
                    return redirect('complete_registration')
                else:
                    login(request, user)
                    messages.success(request, "Muvaffaqiyatli kirdingiz!")
                    return redirect('home')
            else:
                # Xato sababini aniqroq ko‘rsatish
                if otp_obj:
                    messages.error(request, "Kodning muddati tugagan. Yangi kod so‘rang.")
                else:
                    messages.error(request, "Kod noto‘g‘ri")

    return render(request, 'accounts/verify_otp.html', {
        'form': form, 
        'phone': phone
    })

# accounts/views.py
from app.models import Category, Service,UserCategory

def complete_registration(request):
    user_id = request.session.get('temp_user_id')
    if not user_id:
        return redirect('phone_login')
    
    user = get_object_or_404(User, id=user_id)
    form = CompleteRegistrationForm(instance=user)
    specialist_form = SpecialistProfileForm()   # oldingi versiyada bor edi

    if request.method == 'POST':
        form = CompleteRegistrationForm(request.POST, instance=user)
        if form.is_valid():
            user = form.save(commit=False)
            user.is_verified = True
            user.save()

            # Tanlangan kategoriyalarni saqlash
            selected_categories = form.cleaned_data.get('categories')  # bu SubCategory queryset
            if selected_categories:
                UserCategory.objects.filter(user=user).delete()
                for subcat in selected_categories:
                    UserCategory.objects.create(
                        user=user, 
                        subcategory=subcat,   # 'category' o‘rniga 'subcategory'
                        is_main=(subcat == selected_categories.first())
                    )

            # Mutaxassis profili
            is_specialist = request.POST.get('is_specialist') == 'on'
            if is_specialist:
                specialist_form = SpecialistProfileForm(request.POST)
                if specialist_form.is_valid():
                    profile = specialist_form.save(commit=False)
                    profile.user = user
                    profile.save()

            login(request, user)
            del request.session['temp_user_id']
            
            messages.success(request, "Ro‘yxatdan o‘tish muvaffaqiyatli yakunlandi!")
            return redirect('portfolio_edit')   # yoki dashboard

    return render(request, 'accounts/complete_registration.html', {
        'form': form,
        'specialist_form': specialist_form,
    })

# accounts/views.py
@login_required
def portfolio_edit(request):
    profile, created = SpecialistProfile.objects.get_or_create(user=request.user)
    
    # Foydalanuvchining hozirgi subkategoriyalari (endilikda subcategory_id)
    user_cats = UserCategory.objects.filter(user=request.user).values_list('subcategory_id', flat=True)
    
    form = SpecialistProfileForm(instance=profile)
    form.fields['categories'].initial = user_cats  # tanlangan subkategoriyalar idlari
    
    if request.method == 'POST':
        form = SpecialistProfileForm(request.POST, instance=profile)
        if form.is_valid():
            profile = form.save(commit=False)
            profile.save()
            
            # Kategoriyalarni yangilash (endi subcategory)
            selected_subs = form.cleaned_data.get('categories')
            if selected_subs is not None:
                UserCategory.objects.filter(user=request.user).delete()
                for subcat in selected_subs:
                    UserCategory.objects.create(
                        user=request.user, 
                        subcategory=subcat   # 'category' -> 'subcategory'
                    )
            messages.success(request, "Portfolio muvaffaqiyatli yangilandi!")
            return redirect('portfolio_edit')
    
    # Foydalanuvchining joylagan xizmatlari
    my_services = Service.objects.filter(user=request.user).order_by('-created_at')
    
    context = {
        'form': form,
        'profile': profile,
        'images': request.user.portfolio_images.all(),
        'my_services': my_services,
    }
    return render(request, 'accounts/portfolio_edit.html', context)

@login_required
def logout_view(request):
    logout(request)
    messages.info(request, "Tizimdan chiqdingiz")
    return redirect('phone_login')

@login_required
def upload_portfolio_image(request):
    if request.method == 'POST' and request.FILES.get('image'):
        image = request.FILES['image']
        caption = request.POST.get('caption', '')
        PortfolioImage.objects.create(user=request.user, image=image, caption=caption)
        messages.success(request, "Rasm muvaffaqiyatli yuklandi!")
    return redirect('portfolio_edit')

@login_required
def delete_portfolio_image(request, image_id):
    image = get_object_or_404(PortfolioImage, id=image_id, user=request.user)
    image.delete()
    messages.success(request, "Rasm muvaffaqiyatli o‘chirildi!")
    return redirect('portfolio_edit')