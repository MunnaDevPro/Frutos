from django.contrib import admin
from django.utils.html import format_html
from .models import Producer, Product, ProductImage


# ─── Producer Admin ───────────────────────────────────────────────────────────

@admin.register(Producer)
class ProducerAdmin(admin.ModelAdmin):
    list_display  = ['name']
    search_fields = ['name', 'quote']


# ─── ProductImage Inline ──────────────────────────────────────────────────────

class ProductImageInline(admin.TabularInline):
    model          = ProductImage
    extra          = 3
    fields         = ['image', 'image_url', 'order', 'preview']
    readonly_fields = ['preview']
    ordering       = ['order']

    def preview(self, obj):
        url = obj.resolved_url
        if url:
            return format_html(
                '<img src="{}" style="height:60px;border-radius:6px;object-fit:cover;" />',
                url
            )
        return '—'
    preview.short_description = 'Preview'


# ─── Product Admin ────────────────────────────────────────────────────────────

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    # ── List view ─────────────────────────────────────────────────────────────
    list_display   = [
        'thumbnail', 'name', 'category', 'price', 'old_price',
        'on_sale', 'in_stock', 'rating', 'reviews', 'origin',
    ]
    list_display_links = ['thumbnail', 'name']
    list_filter    = ['category', 'on_sale', 'in_stock']
    search_fields  = ['name', 'origin', 'description', 'notes']
    list_editable  = ['price', 'on_sale', 'in_stock']
    list_per_page  = 25

    # ── Detail view ───────────────────────────────────────────────────────────
    fieldsets = [
        ('Core Info', {
            'fields': [
                'name', 'category', 'origin', 'unit',
                ('badge', 'badge_color'),
            ]
        }),
        ('Pricing & Availability', {
            'fields': [
                ('price', 'old_price', 'on_sale'),
                'in_stock',
            ]
        }),
        ('Images', {
            'fields': ['image', 'image_url', 'image_preview'],
            'description': (
                'The primary image appears first in the gallery. '
                'Add additional images below via the gallery section.'
            ),
        }),
        ('Content', {
            'fields': ['description', 'short_desc', 'notes', 'texture'],
        }),
        ('Structured Lists', {
            'fields': ['key_features', 'best_used_for'],
            'description': 'Enter as a JSON array: ["Item 1", "Item 2"]',
        }),
        ('Social Proof', {
            'fields': [('rating', 'reviews')],
        }),
        ('Relations', {
            'fields': ['producer', 'related_products'],
        }),
    ]

    readonly_fields = ['image_preview']
    inlines        = [ProductImageInline]
    filter_horizontal = ['related_products']
    autocomplete_fields = ['producer']

    # ── Custom display helpers ─────────────────────────────────────────────────

    def thumbnail(self, obj):
        url = obj.primary_image
        if url:
            return format_html(
                '<img src="{}" style="height:48px;width:48px;border-radius:8px;'
                'object-fit:cover;" />',
                url
            )
        return '—'
    thumbnail.short_description = ''

    def image_preview(self, obj):
        url = obj.primary_image
        if url:
            return format_html(
                '<img src="{}" style="max-height:200px;border-radius:12px;'
                'object-fit:cover;margin-top:8px;" />',
                url
            )
        return 'No image set'
    image_preview.short_description = 'Current primary image'