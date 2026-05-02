from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator


class Producer(models.Model):
    """
    Represents a farm / producer behind a product.
    Maps to: product.producer.name / product.producer.quote
    """
    name = models.CharField(max_length=200)
    quote = models.TextField()

    def __str__(self):
        return self.name

    class Meta:
        ordering = ['name']


class Product(models.Model):
    """
    Core product model. Mirrors the shape expected by the Next.js frontend
    (ProductCard.jsx + ProductDetailClient.jsx).

    Image strategy
    ──────────────
    • image_url  → primary image URL (Unsplash / CDN / S3 public URL)
    • image      → optional uploaded file (takes precedence when present)
    The serializer returns a single `image` key that uses the upload if
    available, else falls back to image_url.
    """

    CATEGORY_CHOICES = [
        ('Fruits',       'Fruits'),
        ('Vegetables',   'Vegetables'),
        ('Herbs',        'Herbs'),
        ('Grocery',      'Grocery'),
        ('Drinks',       'Drinks'),
        ('Fresh Cheese', 'Fresh Cheese'),
    ]

    # ── Core info ─────────────────────────────────────────────────────────────
    name        = models.CharField(max_length=200)
    category    = models.CharField(max_length=100, choices=CATEGORY_CHOICES)
    badge       = models.CharField(max_length=100, blank=True, null=True,
                                   help_text="e.g. 'VEGETABLES'  (shown as pill on card)")
    badge_color = models.CharField(max_length=200, blank=True, null=True,
                                   help_text="Tailwind classes, e.g. 'bg-emerald-600 text-white'")
    origin      = models.CharField(max_length=100, blank=True, null=True)
    unit        = models.CharField(max_length=200,
                                   help_text="e.g. '1kg bag (approx. 4-5 pcs)'")

    # ── Pricing ───────────────────────────────────────────────────────────────
    price     = models.DecimalField(max_digits=10, decimal_places=2,
                                    validators=[MinValueValidator(0)])
    old_price = models.DecimalField(max_digits=10, decimal_places=2,
                                    null=True, blank=True,
                                    validators=[MinValueValidator(0)],
                                    help_text="Original price before discount (optional)")
    on_sale   = models.BooleanField(default=False)

    # ── Availability ──────────────────────────────────────────────────────────
    in_stock = models.BooleanField(default=True)

    # ── Social proof ──────────────────────────────────────────────────────────
    rating  = models.DecimalField(max_digits=3, decimal_places=1, default=5.0,
                                  validators=[MinValueValidator(0), MaxValueValidator(5)])
    reviews = models.PositiveIntegerField(default=0)

    # ── Primary image ─────────────────────────────────────────────────────────
    image     = models.ImageField(upload_to='products/main/', blank=True, null=True,
                                  help_text="Upload file (takes priority over image_url)")
    image_url = models.URLField(blank=True,
                                help_text="External URL fallback (Unsplash / CDN)")

    # ── Text content ──────────────────────────────────────────────────────────
    description = models.TextField(blank=True, null=True)
    short_desc  = models.TextField(help_text="Short editorial teaser shown on mobile detail card",blank=True, null=True)
    notes       = models.CharField(max_length=200,
                                   help_text="Flavour notes, e.g. 'Earthy, Sweet, Umami'",blank=True, null=True)
    texture     = models.CharField(max_length=200,
                                   help_text="Texture descriptor, e.g. 'Juicy, Fleshy'",blank=True, null=True)

    # ── Structured lists (stored as JSON arrays) ──────────────────────────────
    key_features  = models.JSONField(default=list,
                                     help_text='["Feature 1", "Feature 2"]',blank=True, null=True)
    best_used_for = models.JSONField(default=list,
                                     help_text='["Use 1", "Use 2"]',blank=True, null=True)

    # ── Relations ─────────────────────────────────────────────────────────────
    producer         = models.ForeignKey(Producer, on_delete=models.SET_NULL,
                                         null=True, blank=True,
                                         related_name='products')
    related_products = models.ManyToManyField('self', blank=True,
                                              symmetrical=False,
                                              related_name='related_to',
                                              help_text="Products shown in 'You might also enjoy'")

    # ── Timestamps ────────────────────────────────────────────────────────────
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

    class Meta:
        ordering = ['name']

    # ── Helpers ───────────────────────────────────────────────────────────────
    @property
    def primary_image(self):
        """Returns the resolved image URL (upload file preferred over URL)."""
        if self.image:
            return self.image.url
        return self.image_url or ''

    @property
    def all_images(self):
        """
        Returns ordered image list: [primary, ...gallery].
        Matches the `images` array the frontend expects.
        """
        urls = [self.primary_image] if self.primary_image else []
        for img in self.gallery_images.all():
            urls.append(img.resolved_url)
        return urls


class ProductImage(models.Model):
    """
    Additional gallery images for a product.
    Maps to: product.images[1], product.images[2], …
    The primary image (product.images[0]) comes from Product.image / image_url.
    """
    product   = models.ForeignKey(Product, on_delete=models.CASCADE,
                                  related_name='gallery_images')
    image     = models.ImageField(upload_to='products/gallery/', blank=True, null=True,
                                  help_text="Upload file (takes priority over image_url)")
    image_url = models.URLField(blank=True,
                                help_text="External URL fallback")
    order     = models.PositiveSmallIntegerField(default=0,
                                                  help_text="Display order (ascending)")

    def __str__(self):
        return f"{self.product.name} — image {self.order}"

    @property
    def resolved_url(self):
        if self.image:
            return self.image.url
        return self.image_url or ''

    class Meta:
        ordering = ['order']