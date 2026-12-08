from datetime import timedelta
from decimal import Decimal

from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.db.models.deletion import ProtectedError
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import (CoSo, Phong, NguoiThue, HopDong, DienNuoc,
                     ThanhToan, TaiKhoan, ThongBao, ThongBaoAdmin)
from .tenant_auth import TENANT_COOKIE_NAME
from .views import tao_canh_bao_hop_dong_admin


class QuanLyTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.today = timezone.localdate()
        cls.quan_ly = User.objects.create_superuser(username='test_admin', password='TestAdmin!123')
        cls.co_so = CoSo.objects.create(ten_co_so='Co so kiem thu', nguoi_quan_ly=cls.quan_ly)
        cls.phong = Phong.objects.create(co_so=cls.co_so, ten_phong='TEST101',
                                        gia_phong=2000000, dien_tich=20)
        cls.user = User.objects.create_user(username='test_tenant', password='TestPass!123')
        cls.tk = TaiKhoan.objects.create(user=cls.user, vai_tro='nguoi_thue')
        cls.nt = NguoiThue.objects.create(tai_khoan=cls.tk, ho_ten='Nguoi thue mau',
                                         so_cccd='000000000001', so_dien_thoai='0900000001')

    def hop_dong(self, **kwargs):
        data = dict(phong=self.phong, nguoi_thue=self.nt, ngay_bat_dau=self.today,
                    ngay_ket_thuc=self.today + timedelta(days=5), tien_coc=1000000)
        data.update(kwargs)
        return HopDong.objects.create(**data)

    def login_tenant(self, password='TestPass!123'):
        return self.client.post(reverse('login'), {'username': self.user.username, 'password': password})

    def test_tc01_dang_nhap_dung(self):
        response = self.login_tenant()
        self.assertRedirects(response, reverse('dashboard'), fetch_redirect_response=False)
        self.assertIn(TENANT_COOKIE_NAME, response.cookies)

    def test_tc02_dang_nhap_sai(self):
        response = self.login_tenant('wrong')
        self.assertEqual(response.status_code, 200)
        self.assertNotIn(TENANT_COOKIE_NAME, response.cookies)
        self.assertTrue(response.context['error'])

    def test_tc03_them_co_so(self):
        obj = CoSo.objects.create(ten_co_so='Co so mau 2', dia_chi='Dia chi mau', nguoi_quan_ly=self.quan_ly)
        self.assertTrue(CoSo.objects.filter(pk=obj.pk, dia_chi='Dia chi mau').exists())

    def test_tc04_them_phong(self):
        obj = Phong.objects.create(co_so=self.co_so, ten_phong='TEST102', gia_phong=1500000, dien_tich=18)
        obj.refresh_from_db()
        self.assertEqual(obj.trang_thai, 'trong')
        self.assertEqual(obj.co_so_id, self.co_so.pk)

    def test_tc05_phong_co_hop_dong_khong_duoc_de_trong(self):
        self.hop_dong()
        self.phong.refresh_from_db()
        self.phong.trang_thai = 'trong'
        with self.assertRaises(ValidationError):
            self.phong.save()
        self.phong.refresh_from_db()
        self.assertEqual(self.phong.trang_thai, 'dang_thue')

    def test_tc06_cccd_trung(self):
        obj = NguoiThue(ho_ten='Mau', so_cccd=self.nt.so_cccd, so_dien_thoai='0900000002')
        with self.assertRaises(ValidationError) as error:
            obj.full_clean()
        self.assertIn('so_cccd', error.exception.message_dict)

    def test_tc07_hop_dong_sai_ngay(self):
        with self.assertRaises(ValidationError):
            self.hop_dong(ngay_ket_thuc=self.today - timedelta(days=1))

    def test_tc08_dong_bo_trang_thai_phong(self):
        hd = self.hop_dong()
        self.phong.refresh_from_db()
        self.assertEqual(self.phong.trang_thai, 'dang_thue')
        hd.trang_thai = 'het_han'
        hd.save()
        self.phong.refresh_from_db()
        self.assertEqual(self.phong.trang_thai, 'trong')

    def test_tc09_tinh_tien_dien(self):
        dn = DienNuoc(phong=self.phong, thang=self.today, chi_so_dien_cu=100,
                      chi_so_dien_moi=150, don_gia_dien=Decimal('3500'))
        self.assertEqual(dn.tien_dien(), Decimal('175000'))

    def test_tc10_tinh_tien_nuoc(self):
        dn = DienNuoc(phong=self.phong, thang=self.today, chi_so_nuoc_cu=20,
                      chi_so_nuoc_moi=30, don_gia_nuoc=Decimal('15000'))
        self.assertEqual(dn.tien_nuoc(), Decimal('150000'))

    def test_tc11_tong_tien_thanh_toan(self):
        tt = ThanhToan.objects.create(phong=self.phong, thang=self.today,
            tien_phong=2000000, tien_dien=175000, tien_nuoc=150000, tien_khac=50000)
        tt.refresh_from_db()
        self.assertEqual(tt.tong_tien, Decimal('2375000'))

    def test_tc12_canh_bao_hop_dong_khong_trung(self):
        hd = self.hop_dong()
        tao_canh_bao_hop_dong_admin()
        tao_canh_bao_hop_dong_admin()
        self.assertEqual(ThongBaoAdmin.objects.filter(hop_dong=hd).count(), 1)

    def test_tc13_tai_khoan_bi_khoa(self):
        self.user.is_active = False
        self.user.save(update_fields=['is_active'])
        response = self.login_tenant()
        self.assertEqual(response.status_code, 200)
        self.assertNotIn(TENANT_COOKIE_NAME, response.cookies)

    def test_tc14_danh_dau_thong_bao_da_doc(self):
        tb = ThongBao.objects.create(nguoi_thue=self.nt, tieu_de='Mau', noi_dung='Kiem thu')
        self.login_tenant()
        response = self.client.post(reverse('danh_dau_thong_bao_da_doc', args=[tb.pk]))
        self.assertEqual(response.status_code, 302)
        tb.refresh_from_db()
        self.assertTrue(tb.da_doc)

    def test_tc15_nguoi_thue_khong_duoc_vao_admin(self):
        self.login_tenant()
        response = self.client.get(reverse('admin_dashboard'))
        self.assertEqual(response.status_code, 302)
        self.assertTrue(response.url.startswith(reverse('admin:login')))

    def test_tc16_mot_quan_ly_nhieu_co_so(self):
        co_so_2 = CoSo.objects.create(ten_co_so='Co so thu hai', nguoi_quan_ly=self.quan_ly)
        self.assertEqual(co_so_2.nguoi_quan_ly_id, self.co_so.nguoi_quan_ly_id)
        self.assertEqual(CoSo.objects.filter(nguoi_quan_ly=self.quan_ly).count(), 2)

    def test_tc17_admin_tu_dong_gan_quan_ly(self):
        self.client.force_login(self.quan_ly)
        response = self.client.post(reverse('admin:quanly_coso_add'), {
            'ten_co_so': 'Co so tu dong', 'dia_chi': 'Dia chi test', '_save': '1',
        })
        self.assertEqual(response.status_code, 302)
        obj = CoSo.objects.get(ten_co_so='Co so tu dong')
        self.assertEqual(obj.nguoi_quan_ly_id, self.quan_ly.pk)

    def test_tc18_co_so_bat_buoc_co_quan_ly(self):
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                CoSo.objects.create(ten_co_so='Co so thieu quan ly', nguoi_quan_ly=None)

    def test_tc19_bao_ve_tai_khoan_quan_ly(self):
        with self.assertRaises(ProtectedError):
            self.quan_ly.delete()
        self.assertTrue(User.objects.filter(pk=self.quan_ly.pk).exists())

    def test_tc20_sua_co_so_giu_nguyen_quan_ly(self):
        self.client.force_login(self.quan_ly)
        response = self.client.post(reverse('admin:quanly_coso_change', args=[self.co_so.pk]), {
            'ten_co_so': 'Co so da sua', 'dia_chi': 'Dia chi moi', '_save': '1',
        })
        self.assertEqual(response.status_code, 302)
        self.co_so.refresh_from_db()
        self.assertEqual(self.co_so.ten_co_so, 'Co so da sua')
        self.assertEqual(self.co_so.nguoi_quan_ly_id, self.quan_ly.pk)

    def test_tc21_mot_co_so_nhieu_phong(self):
        Phong.objects.create(co_so=self.co_so, ten_phong='TEST103',
                             gia_phong=1500000, dien_tich=18)
        self.assertEqual(Phong.objects.filter(co_so=self.co_so).count(), 2)
        self.assertEqual(Phong.objects.filter(co_so__nguoi_quan_ly=self.quan_ly).count(), 2)
