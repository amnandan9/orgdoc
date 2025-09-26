from django.db import models
from django.conf import settings


class Ingredient(models.Model):
	name = models.CharField(max_length=200, unique=True)
	description = models.TextField(blank=True)

	def __str__(self) -> str:
		return self.name


class Herb(models.Model):
	name = models.CharField(max_length=200, unique=True)
	bio = models.TextField(blank=True)
	image = models.ImageField(upload_to="herbs/", blank=True, null=True)
	ingredients = models.ManyToManyField(Ingredient, related_name="herbs", blank=True)

	def __str__(self) -> str:
		return self.name


class HerbBatch(models.Model):
	herb = models.ForeignKey(Herb, on_delete=models.CASCADE, related_name="batches")
	batch_code = models.CharField(max_length=100)
	manufactured_at = models.DateField()
	expires_at = models.DateField(blank=True, null=True)
	stock_quantity = models.PositiveIntegerField(default=0)
	price_cents = models.PositiveIntegerField(default=0)

	class Meta:
		unique_together = ("herb", "batch_code")

	def __str__(self) -> str:
		return f"{self.herb.name} - {self.batch_code}"


class CartItem(models.Model):
	user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="cart_items")
	herb = models.ForeignKey(Herb, on_delete=models.CASCADE, related_name="in_carts")
	quantity = models.PositiveIntegerField(default=1)
	created_at = models.DateTimeField(auto_now_add=True)

	class Meta:
		unique_together = ("user", "herb")

	def __str__(self) -> str:
		return f"{self.user} - {self.herb} x{self.quantity}"


