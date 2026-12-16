from django.conf import settings
from django.shortcuts import render, redirect
from item.cart import Cart
from item.forms import SHIPPING_COMPANIES
from item.models import Category, Item, City
from .forms import SignupForm

ORDER_STEPS = (
    {'icon': 'search', 'title': 'اختر المنتج', 'text': 'تصفّح المتجر أو التصنيفات وافتح صفحة القطعة التي أعجبتك.'},
    {'icon': 'swatch', 'title': 'حدّد اللون والمقاس', 'text': 'اختر اللون، والمقاس إن كانت القطعة من الألبسة.'},
    {'icon': 'cart', 'title': 'أضفها إلى السلة', 'text': 'اضغط "أضف إلى السلة" لتجمع أكثر من قطعة، أو "اطلب عبر واتساب" لطلب القطعة مباشرة.'},
    {'icon': 'user', 'title': 'أدخل معلوماتك', 'text': 'من السلة انتقل إلى إتمام الطلب وأدخل اسمك ورقمك ومنطقة التوصيل.'},
    {'icon': 'whatsapp', 'title': 'أكّد عبر واتساب', 'text': 'تُفتح محادثة واتساب برسالة جاهزة فيها طلبك، أرسلها وسنتواصل معك للتأكيد.'},
)


def index(request):
    items = Item.objects.filter(is_sold=False).order_by('-created_at')[0:9]
    categories = Category.objects.all()

    return render(request, 'base/index.html', {
        'categories': categories,
        'items': items,
        'hero_items': [item for item in items if item.image_url][:6],
        'order_steps': ORDER_STEPS,
    })

def signup(request):
    if request.method == 'POST':
        form = SignupForm(request.POST)

        if form.is_valid():
            form.save()

            return redirect('/login/')
    else:
        form = SignupForm()

    return render(request, 'base/signup.html', {
        'form': form
    })


def checkout(request):
    cart = Cart(request)
    cart_has_sold = any(getattr(line, 'is_sold', False) for line in cart)
    return render(request, 'base/checkout.html', {
        'whatsapp_order_number': getattr(settings, 'WHATSAPP_ORDER_NUMBER', '963937341881'),
        'cart_has_sold': cart_has_sold,
        'cities': City.objects.prefetch_related('places').all(),
        'shipping_companies': SHIPPING_COMPANIES,
    })

