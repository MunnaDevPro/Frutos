from django.urls import path
from . import views

urlpatterns = [
    # ── Product list ──────────────────────────────────────────────────────────
    # GET /api/products/
    # Supports: ?category=Fruits  ?search=tomato  ?in_stock=true
    path('products/', views.ProductListView.as_view(), name='product-list'),

    # ── Product detail by primary key ─────────────────────────────────────────
    # GET /api/products/1/
    path('products/<int:pk>/', views.ProductDetailView.as_view(), name='product-detail'),

    # ── Product detail by slug ────────────────────────────────────────────────
    # GET /api/products/slug/organic-heirloom-tomatoes/
    # Mirrors the Next.js route: /products/[slug]
    path('products/slug/<slug:slug>/', views.ProductDetailBySlugView.as_view(), name='product-detail-slug'),

    # ── Categories list ───────────────────────────────────────────────────────
    # GET /api/categories/
    path('categories/', views.CategoryListView.as_view(), name='category-list'),
]