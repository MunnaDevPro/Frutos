from rest_framework import serializers
from .models import Producer, Product, ProductImage


# ─── Producer ─────────────────────────────────────────────────────────────────

class ProducerSerializer(serializers.ModelSerializer):
    class Meta:
        model  = Producer
        fields = ['name', 'quote']


# ─── Product Image ─────────────────────────────────────────────────────────────

class ProductImageSerializer(serializers.ModelSerializer):
    url = serializers.SerializerMethodField()

    class Meta:
        model  = ProductImage
        fields = ['url', 'order']

    def get_url(self, obj):
        request = self.context.get('request')
        if obj.image and request:
            return request.build_absolute_uri(obj.image.url)
        return obj.image_url or ''


# ─── Product — List (card) ────────────────────────────────────────────────────
# Only the fields ProductCard.jsx needs. Keeps the list endpoint lightweight.

class ProductListSerializer(serializers.ModelSerializer):
    """
    Serializer for the product list / shop grid.
    Produces camelCase keys that match exactly what ProductCard.jsx destructures:
      { name, badge, badgeColor, origin, unit, price, oldPrice, inStock, image, onSale }
    """

    badgeColor = serializers.CharField(source='badge_color', allow_null=True)
    oldPrice   = serializers.DecimalField(source='old_price',
                                          max_digits=10, decimal_places=2,
                                          allow_null=True)
    onSale     = serializers.BooleanField(source='on_sale')
    inStock    = serializers.BooleanField(source='in_stock')
    image      = serializers.SerializerMethodField()

    class Meta:
        model  = Product
        fields = [
            'id', 'name', 'category', 'badge', 'badgeColor',
            'origin', 'onSale', 'unit',
            'price', 'oldPrice',
            'inStock', 'rating', 'reviews', 'image',
        ]

    def get_image(self, obj):
        request = self.context.get('request')
        # if obj.image and request:
        #     return request.build_absolute_uri(obj.image.url)
        # return obj.image_url or ''
        if obj.image:        #  uploaded file আছে?
            return request.build_absolute_uri(obj.image.url)
        return obj.image_url or ''


# ─── Product — Detail ─────────────────────────────────────────────────────────
# Full shape expected by ProductDetailClient.jsx

class ProductDetailSerializer(serializers.ModelSerializer):
    """
    Full product detail serializer.
    Matches the complete object shape expected by ProductDetailClient.jsx and
    the static products.js data file.

    camelCase mapping
    ─────────────────
    DB field          → JSON key
    badge_color       → badgeColor
    on_sale           → onSale
    old_price         → oldPrice
    in_stock          → inStock
    short_desc        → shortDesc
    key_features      → keyFeatures
    best_used_for     → bestUsedFor
    related_products  → relatedIds  (list of IDs, matches frontend usage)
    """

    badgeColor   = serializers.CharField(source='badge_color', allow_null=True)
    onSale       = serializers.BooleanField(source='on_sale')
    oldPrice     = serializers.DecimalField(source='old_price',
                                            max_digits=10, decimal_places=2,
                                            allow_null=True)
    inStock      = serializers.BooleanField(source='in_stock')
    shortDesc    = serializers.CharField(source='short_desc')
    keyFeatures  = serializers.JSONField(source='key_features')
    bestUsedFor  = serializers.JSONField(source='best_used_for')

    # Nested
    producer     = ProducerSerializer(read_only=True)

    # Primary image — resolved to absolute URL
    image        = serializers.SerializerMethodField()

    # Gallery: [primary, ...additional] — matches product.images[] in frontend
    images       = serializers.SerializerMethodField()

    # Related products as a list of IDs (frontend uses relatedIds)
    relatedIds   = serializers.SerializerMethodField()

    class Meta:
        model  = Product
        fields = [
            'id', 'name', 'category', 'badge', 'badgeColor',
            'origin', 'onSale', 'unit',
            'price', 'oldPrice',
            'inStock', 'rating', 'reviews',
            'image', 'images',
            'description', 'shortDesc',
            'keyFeatures', 'bestUsedFor',
            'notes', 'texture',
            'producer', 'relatedIds',
        ]

    def get_image(self, obj):
        request = self.context.get('request')
        if obj.image:
            if request:
                return request.build_absolute_uri(obj.image.url)
            return f"http://127.0.0.1:8000{obj.image.url}"  # fallback
        return obj.image_url or ''

    def get_images(self, obj):
        request = self.context.get('request')
        urls = []

        # Primary image first
        if obj.image and request:
            urls.append(request.build_absolute_uri(obj.image.url))
        elif obj.image_url:
            urls.append(obj.image_url)

        # Gallery images in order
        for img in obj.gallery_images.all():
            if img.image and request:
                urls.append(request.build_absolute_uri(img.image.url))
            elif img.image_url:
                urls.append(img.image_url)

        return urls

    def get_relatedIds(self, obj):
        return list(obj.related_products.values_list('id', flat=True))


# ─── Related product (lightweight, used inside detail response) ───────────────

class RelatedProductSerializer(serializers.ModelSerializer):
    """
    Compact serializer used when embedding related products inside the
    product detail response (replaces the frontend's relatedIds lookup).
    """
    badgeColor = serializers.CharField(source='badge_color', allow_null=True)
    onSale     = serializers.BooleanField(source='on_sale')
    oldPrice   = serializers.DecimalField(source='old_price',
                                          max_digits=10, decimal_places=2,
                                          allow_null=True)
    inStock    = serializers.BooleanField(source='in_stock')
    image      = serializers.SerializerMethodField()

    class Meta:
        model  = Product
        fields = [
            'id', 'name', 'category', 'badge', 'badgeColor',
            'origin', 'onSale', 'unit',
            'price', 'oldPrice',
            'inStock', 'rating', 'reviews', 'image',
        ]

    def get_image(self, obj):
        request = self.context.get('request')
        if obj.image and request:
            return request.build_absolute_uri(obj.image.url)
        return obj.image_url or ''


# ─── Product Detail with embedded related products ───────────────────────────

class ProductDetailWithRelatedSerializer(ProductDetailSerializer):
    """
    Extends the detail serializer to embed full related product objects
    (not just IDs) so the frontend RelatedProducts component gets everything
    it needs in one request.
    """
    related = serializers.SerializerMethodField()

    class Meta(ProductDetailSerializer.Meta):
        fields = ProductDetailSerializer.Meta.fields + ['related']

    def get_related(self, obj):
        related_qs = obj.related_products.all()
        return RelatedProductSerializer(
            related_qs, many=True, context=self.context
        ).data