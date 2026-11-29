from django.contrib import admin
from django.contrib.admin import AdminSite
from django.utils.html import format_html
from .models import (
    Category, SubCategory, Product, Order, 
    OrderItem, SiteSetting, Review, GalleryImage, UserProfile
)

class OwnerOnlyAdminSite(AdminSite):
    site_header = 'YOR BOTANICA Owner Console'
    site_title = 'YOR BOTANICA Admin'
    index_title = 'Store management'

    def has_permission(self, request):
        return bool(request.user.is_active and request.user.is_superuser)

owner_admin_site = OwnerOnlyAdminSite(name='owner_admin')


@admin.register(Category, site=owner_admin_site)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'category_thumb')
    prepopulated_fields = {'slug': ('name',)}
    search_fields = ('name', 'description')

    def category_thumb(self, obj):
        if obj.image:
            return format_html('<img src="{}" style="height:36px;width:36px;border-radius:50%;object-fit:cover;" />', obj.image.url)
        return "-"
    category_thumb.short_description = "Image"


@admin.register(SubCategory, site=owner_admin_site)
class SubCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'slug', 'subcat_thumb')
    list_filter = ('category',)
    search_fields = ('name', 'category__name')
    prepopulated_fields = {'slug': ('name',)}

    def subcat_thumb(self, obj):
        if obj.image:
            return format_html('<img src="{}" style="height:36px;width:36px;border-radius:50%;object-fit:cover;" />', obj.image.url)
        return "-"
    subcat_thumb.short_description = "Image"


@admin.register(Product, site=owner_admin_site)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'subcategory', 'price', 'discount_price', 'stock', 'is_featured', 'thumbnail')
    list_filter = ('category', 'subcategory', 'is_featured')
    search_fields = ('name', 'description', 'slug')
    prepopulated_fields = {'slug': ('name',)}
    list_editable = ('price', 'discount_price', 'stock', 'is_featured')
    readonly_fields = ('thumbnail',)
    fieldsets = (
        ('Product details', {'fields': ('name', 'slug', 'category', 'subcategory', 'description')}),
        ('Pricing & inventory', {'fields': ('price', 'discount_price', 'stock', 'is_featured')}),
        ('Image', {'fields': ('image', 'thumbnail')})
    )

    @admin.display(description='Image preview')
    def thumbnail(self, obj):
        if obj and obj.image:
            return format_html(
                '<img src="{}" style="height:55px;width:55px;object-fit:cover;border-radius:8px;" />',
                obj.image.url
            )
        return format_html(
            '<img src="/static/images/plant-placeholder.svg" style="height:55px;width:55px;object-fit:cover;border-radius:8px;" />'
        )


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    can_delete = False
    readonly_fields = ('product', 'product_name', 'unit_price', 'quantity', 'line_total')


@admin.register(Order, site=owner_admin_site)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'customer_name', 'phone', 'total', 'payment_method', 'status', 'created_at')
    list_filter = ('status', 'payment_method', 'created_at')
    search_fields = ('customer_name', 'email', 'phone', 'razorpay_order_id', 'razorpay_payment_id')
    inlines = [OrderItemInline]
    readonly_fields = ('created_at', 'subtotal', 'shipping', 'total', 'razorpay_order_id', 'razorpay_payment_id')


@admin.register(SiteSetting, site=owner_admin_site)
class SiteSettingAdmin(admin.ModelAdmin):
    list_display = ('site_name', 'contact_email', 'contact_phone', 'updated_at')
    fields = (
        'site_name', 'tagline', 'hero_title', 'hero_subtitle', 'logo', 'hero_image',
        'contact_email', 'contact_phone', 'whatsapp_number', 'announcement',
        'footer_text', 'updated_at'
    )
    readonly_fields = ('updated_at',)

    def has_add_permission(self, request):
        return not SiteSetting.objects.exists()


@admin.register(Review, site=owner_admin_site)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('customer_name', 'product', 'rating', 'is_approved', 'created_at')
    list_filter = ('rating', 'is_approved')
    list_editable = ('is_approved',)
    search_fields = ('customer_name', 'comment')


@admin.register(GalleryImage, site=owner_admin_site)
class GalleryImageAdmin(admin.ModelAdmin):
    list_display = ('title', 'created_at')
    search_fields = ('title', 'caption')
@admin.register(UserProfile, site=owner_admin_site)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('phone', 'full_name', 'user', 'city', 'created_at')
    search_fields = ('phone', 'full_name', 'city')
