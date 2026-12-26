from django.contrib.auth.models import User
from django.test import SimpleTestCase, TestCase
from django.urls import reverse

from .forms import ItemRequestForm
from .models import Category, Item, ItemRequest
from .shipping import ALEPPO, HOME_DELIVERY, PICKUP, SHIPPING_BRANCHES


class DeliveryChoiceTests(SimpleTestCase):
    def form(self, **delivery):
        return ItemRequestForm({'customer_name': 'جنى', 'customer_phone': '0999', **delivery})

    def test_aleppo_can_be_shipped_to_a_company_branch(self):
        form = self.form(delivery_method='مسارات', governorate=ALEPPO, branch='القوتلي')
        self.assertTrue(form.is_valid())
        self.assertIn('شركة الشحن: مسارات', form.delivery_lines)

    def test_direct_handover_is_only_in_furqan(self):
        form = self.form(delivery_method=ALEPPO, branch='العزيزية')
        self.assertIn('branch', form.errors)

    def test_branch_names_are_unique_within_a_governorate(self):
        for governorates in SHIPPING_BRANCHES.values():
            for branches in governorates.values():
                names = [branch['name'] for branch in branches]
                self.assertEqual(len(names), len(set(names)))

    def test_pickup_needs_no_address(self):
        self.assertTrue(self.form(delivery_method=ALEPPO, branch=PICKUP).is_valid())

    def test_home_delivery_needs_an_address(self):
        self.assertIn('address', self.form(delivery_method=ALEPPO, branch=HOME_DELIVERY).errors)
        form = self.form(delivery_method=ALEPPO, branch=HOME_DELIVERY, address='الجميلية')
        self.assertTrue(form.is_valid())
        self.assertIn('العنوان: الجميلية', form.delivery_lines)

    def test_branch_must_belong_to_company_and_governorate(self):
        form = self.form(delivery_method='قدموس', governorate='دمشق', branch='نهر عيشة')
        self.assertIn('branch', form.errors)


class OrderFormPostTests(TestCase):
    def test_delivery_choice_is_saved_and_sent(self):
        item = Item.objects.create(
            name='حقيبة', price=10, category=Category.objects.create(name='c'),
            created_by=User.objects.create(username='u'),
        )
        url = reverse('item:detail', args=[item.pk])
        self.assertContains(self.client.get(url), 'deliveryConfig')
        response = self.client.post(url, {
            'customer_name': 'جنى', 'customer_phone': '0999',
            'delivery_method': 'مسارات', 'governorate': 'حمص', 'branch': 'الدبلان',
        })
        self.assertEqual(response.status_code, 302)
        self.assertIn('الفرع: الدبلان', ItemRequest.objects.get().message)
