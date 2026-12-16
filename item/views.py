from .cart import Cart
from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from urllib.parse import quote

from .forms import NewItemForm, EditItemForm, ItemRequestForm
from .models import Category, Item, Place, ItemColor, City


def _safe_image_url(file_field) -> str:
    if not file_field or not getattr(file_field, 'name', ''):
        return ''
    try:
        return file_field.url
    except Exception:
        return ''


def add_to_cart(request, item_id):
    if request.method != 'POST':
        return redirect(request.META.get('HTTP_REFERER', '/'))

    cart = Cart(request)
    item = get_object_or_404(Item, id=item_id)
    if item.is_sold:
        messages.error(request, 'هذا المنتج غير متوفر حالياً ولا يمكن إضافته إلى السلة.')
        return redirect(request.POST.get('next') or request.META.get('HTTP_REFERER', '/'))

    color_id = request.POST.get('color_id')
    if not color_id:
        messages.error(request, 'يرجى اختيار اللون قبل إضافة المنتج إلى السلة.')
        return redirect(request.POST.get('next') or request.META.get('HTTP_REFERER', '/'))

    color = ItemColor.objects.filter(pk=color_id, item=item, is_sold_out=False).first()
    if not color:
        messages.error(request, 'اللون المختار غير متوفر.')
        return redirect(request.POST.get('next') or request.META.get('HTTP_REFERER', '/'))

    size = (request.POST.get('size') or '').strip().upper()
    available_sizes = getattr(item, 'available_sizes', None) or []
    if available_sizes:
        if not size:
            messages.error(request, 'يرجى اختيار المقاس قبل إضافة المنتج إلى السلة.')
            return redirect(request.POST.get('next') or request.META.get('HTTP_REFERER', '/'))
        if size not in available_sizes:
            messages.error(request, 'المقاس المختار غير متوفر لهذا المنتج.')
            return redirect(request.POST.get('next') or request.META.get('HTTP_REFERER', '/'))
    else:
        size = None

    cart.add(item=item, color=color, size=size)
    messages.success(request, 'تمت إضافة المنتج إلى السلة.', extra_tags='cart-added')
    return redirect(request.POST.get('next') or request.META.get('HTTP_REFERER', '/'))


def update_cart_item(request, line_id):
    if request.method != 'POST':
        return redirect(request.META.get('HTTP_REFERER', '/'))

    qty = request.POST.get('qty', '1')
    try:
        qty_int = int(qty)
    except (TypeError, ValueError):
        qty_int = 1

    cart = Cart(request)
    cart.update(line_id=line_id, qty=qty_int)
    return redirect(request.POST.get('next') or request.META.get('HTTP_REFERER', '/'))


def remove_from_cart(request, line_id):
    if request.method != 'POST':
        return redirect(request.META.get('HTTP_REFERER', '/'))

    cart = Cart(request)
    cart.remove(line_id=line_id)
    return redirect(request.POST.get('next') or request.META.get('HTTP_REFERER', '/'))


def clear_cart(request):
    if request.method != 'POST':
        return redirect(request.META.get('HTTP_REFERER', '/'))

    cart = Cart(request)
    cart.clear()
    return redirect(request.POST.get('next') or request.META.get('HTTP_REFERER', '/'))

def cart_summary(request):
    cart = Cart(request)
    return render(request, 'item/cart_summary.html', {'cart': cart})


def category(request, pk ):
    category = Category.objects.get(pk=pk)
    items = Item.objects.filter(category=category)[0:9]

    return render(request, 'item/CategoryPage.html', {
        'items': items,
        'category': category,
    })


SUGGESTIONS_LIMIT = 4


def _suggested_items(item, limit=SUGGESTIONS_LIMIT):
    """Available items from the same category first, topped up from other categories."""
    available = Item.objects.filter(is_sold=False).exclude(pk=item.pk)
    suggestions = list(available.filter(category=item.category).order_by('?')[:limit])
    if len(suggestions) < limit:
        suggestions += list(
            available.exclude(category=item.category).order_by('?')[:limit - len(suggestions)]
        )
    return suggestions


def detail(request, pk):
    item = get_object_or_404(Item, pk=pk)
    related_items = _suggested_items(item)
    
    # Get all colors for this item with their images
    colors = ItemColor.objects.filter(item=item).prefetch_related('images').order_by('name')
    
    # Get selected color from request (for displaying specific color images)
    selected_color_id = request.GET.get('color', None)
    selected_color = None
    if selected_color_id:
        try:
            selected_color = ItemColor.objects.get(pk=selected_color_id, item=item)
        except (ItemColor.DoesNotExist, ValueError):
            selected_color = None

    # Pre-select the first available colour so the customer can order right away.
    if selected_color is None and not item.is_sold:
        selected_color = next((color for color in colors if not color.is_sold_out), None)

    # Collect all images based on selected color
    all_images = []
    item_image_url = _safe_image_url(item.image)

    if selected_color:
        # When color is selected: show that color's images first, then main image, then others
        selected_color_images = []
        for color_image in selected_color.images.all():
            color_url = _safe_image_url(color_image.image)
            if color_url:
                selected_color_images.append({
                    'url': color_url,
                    'type': 'color',
                    'color': selected_color,
                    'color_id': selected_color.id,
                    'alt': f"{item.name} - {selected_color.name}"
                })
        all_images.extend(selected_color_images)

        # Add main item image if no color images
        if not selected_color_images and item_image_url:
            all_images.append({
                'url': item_image_url,
                'type': 'main',
                'color': None,
                'color_id': None,
                'alt': f"{item.name} - Main Image"
            })

        # Add other colors' images
        for color in colors:
            if color != selected_color:
                for color_image in color.images.all():
                    color_url = _safe_image_url(color_image.image)
                    if color_url:
                        all_images.append({
                            'url': color_url,
                            'type': 'color',
                            'color': color,
                            'color_id': color.id,
                            'alt': f"{item.name} - {color.name}"
                        })
    else:
        # No color selected: main image first, then all color images (carousel)
        if item_image_url:
            all_images.append({
                'url': item_image_url,
                'type': 'main',
                'color': None,
                'color_id': None,
                'alt': f"{item.name} - Main Image"
            })

        # Add all color images for carousel
        for color in colors:
            for color_image in color.images.all():
                color_url = _safe_image_url(color_image.image)
                if color_url:
                    all_images.append({
                        'url': color_url,
                        'type': 'color',
                        'color': color,
                        'color_id': color.id,
                        'alt': f"{item.name} - {color.name}"
                    })

    # Allow server-side image selection via URL param
    selected_image_index = 0
    image_index_param = request.GET.get('image')
    if image_index_param is not None:
        try:
            selected_image_index = int(image_index_param)
        except (ValueError, TypeError):
            selected_image_index = 0

    if selected_image_index < 0 or selected_image_index >= len(all_images):
        selected_image_index = 0

    main_image = all_images[selected_image_index] if all_images else {
        'url': item_image_url,
        'alt': item.name,
        'type': 'main',
        'color': None,
        'color_id': None
    }

    image_count = len(all_images)
    prev_image_index = (selected_image_index - 1) % image_count if image_count else 0
    next_image_index = (selected_image_index + 1) % image_count if image_count else 0

    form = ItemRequestForm(item=item)
    show_form = False
    
    if request.method == 'POST':
        form = ItemRequestForm(request.POST, item=item)
        # Check for color in POST data or GET parameter
        color_id_from_post = form.data.get('color')
        color_id_from_get = request.GET.get('color')
        color_id_to_use = color_id_from_post or color_id_from_get
        
        # If form has a color selected (even if invalid), use it for display
        if color_id_to_use:
            try:
                color_id = int(color_id_to_use)
                selected_color = ItemColor.objects.filter(pk=color_id, item=item).first()
                # Rebuild images list with selected color first
                if selected_color:
                    all_images = []
                    selected_color_images = []
                    if selected_color:
                        for color_image in selected_color.images.all():
                            color_url = _safe_image_url(color_image.image)
                            if color_url:
                                selected_color_images.append({
                                    'url': color_url,
                                    'type': 'color',
                                    'color': selected_color,
                                    'color_id': selected_color.id,
                                    'alt': f"{item.name} - {selected_color.name}"
                                })
                    if item_image_url and not selected_color_images:
                        all_images.append({
                            'url': item_image_url,
                            'type': 'main',
                            'color': None,
                            'color_id': None,
                            'alt': f"{item.name} - Main Image"
                        })
                    all_images.extend(selected_color_images)
                    for color in colors:
                        if color != selected_color:
                            for color_image in color.images.all():
                                color_url = _safe_image_url(color_image.image)
                                if color_url:
                                    all_images.append({
                                        'url': color_url,
                                        'type': 'color',
                                        'color': color,
                                        'color_id': color.id,
                                        'alt': f"{item.name} - {color.name}"
                                    })
            except (ValueError, TypeError):
                pass
        if form.is_valid():
            # Save the request to database
            item_request = form.save(commit=False)
            item_request.item = item
            item_request.save()
            
            # Build WhatsApp message
            customer_name = form.cleaned_data['customer_name']
            customer_phone = form.cleaned_data['customer_phone']
            color = form.cleaned_data.get('color')
            city = form.cleaned_data.get('city')
            place = form.cleaned_data.get('place')
            shipping_company = form.cleaned_data['shipping_company']
            
            lines = ['طلب جديد من GHANDY', '']
            lines.append('--- معلومات العميل ---')
            lines.append(f'الاسم: {customer_name}')
            lines.append(f'الهاتف: {customer_phone}')
            lines.append('')
            lines.append('--- معلومات التوصيل ---')
            if city:
                lines.append(f'المحافظة: {city.name}')
            if place:
                lines.append(f'العنوان: {place.name}')
            lines.append(f'شركة الشحن: {shipping_company}')
            lines.append('')
            lines.append('--- تفاصيل الطلب ---')
            lines.append(f'المنتج: {item.name}')
            if color:
                lines.append(f'اللون: {color.name}')
            lines.append('الكمية: 1')
            lines.append(f'سعر القطعة: {item.price:.2f} ل.س')
            if item.description:
                lines.append(f'الوصف: {item.description}')
            whatsapp_message = '\n'.join(lines)

            # Encode message for URL
            encoded_message = quote(whatsapp_message)
            whatsapp_number = getattr(settings, 'WHATSAPP_ORDER_NUMBER', '963937341881')
            whatsapp_url = f"https://wa.me/+{whatsapp_number}?text={encoded_message}"
            
            # Redirect to WhatsApp
            return redirect(whatsapp_url)
        else:
            # Form has errors, show the form
            show_form = True
            # Preserve selected color in form initial data
            if selected_color:
                form.fields['color'].initial = selected_color.id

    return render(request, 'item/ProductDetailPage.html', {
        'item': item,
        'related_items': related_items,
        'colors': colors,
        'selected_color': selected_color,
        'all_images': all_images,
        'main_image': main_image,
        'selected_image_index': selected_image_index,
        'prev_image_index': prev_image_index,
        'next_image_index': next_image_index,
        'form': form,
        'show_form': show_form,
        'cities': City.objects.prefetch_related('places').all(),
    })

def items(request):
    query = request.GET.get('query', '')
    category_id = request.GET.get('category', 0)

    categories = Category.objects.all()
    items = Item.objects.all()

    if category_id:
        items = items.filter(category_id=category_id)

    if query:
        items = items.filter(Q(name__icontains=query) | Q(description__icontains=query))

    return render(request, 'item/ProductListingPage.html', {
        'items': items,
        'query': query,
        'categories': categories,
        'category_id': int(category_id)
    })


@login_required
def new(request):
    if request.method == 'POST':
        form = NewItemForm(request.POST, request.FILES)

        if form.is_valid():
            item = form.save(commit=False)
            item.created_by = request.user
            item.save()

            return redirect('item:detail', pk=item.id)
    else:
        form = NewItemForm()

    return render(request, 'item/form.html', {
        'form': form,
        'title': 'منتج جديد',
    })

@login_required
def edit(request, pk):
    item = get_object_or_404(Item, pk=pk, created_by=request.user)

    if request.method == 'POST':
        form = EditItemForm(request.POST, request.FILES, instance=item)

        if form.is_valid():
            form.save()

            return redirect('item:detail', pk=item.id)
    else:
        form = EditItemForm(instance=item)

    return render(request, 'item/form.html', {
        'form': form,
        'title': 'تعديل المنتج',
    })

@login_required
def delete(request, pk):
    item = get_object_or_404(Item, pk=pk, created_by=request.user)
    item.delete()

    return redirect('base:index')

def get_places_by_city(request, city_id):
    """API endpoint to fetch places for a given city"""
    places = Place.objects.filter(city_id=city_id).order_by('name')
    places_data = [{'id': place.id, 'name': place.name} for place in places]
    return JsonResponse({'places': places_data})
