from django.contrib import admin
from .models import Ingredient, Herb, HerbBatch, CartItem


@admin.register(Ingredient)
class IngredientAdmin(admin.ModelAdmin):
	list_display = ("name",)
	search_fields = ("name",)


@admin.register(Herb)
class HerbAdmin(admin.ModelAdmin):
	list_display = ("name",)
	search_fields = ("name",)
	filter_horizontal = ("ingredients",)


@admin.register(HerbBatch)
class HerbBatchAdmin(admin.ModelAdmin):
	list_display = ("herb", "batch_code", "manufactured_at", "expires_at", "stock_quantity", "price_cents")
	search_fields = ("batch_code", "herb__name")
	list_filter = ("manufactured_at", "expires_at")


@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
	list_display = ("user", "herb", "quantity", "created_at")
	search_fields = ("user__username", "herb__name")
	list_filter = ("created_at",)


