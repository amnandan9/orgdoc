from django.conf import settings
from django.http import FileResponse, Http404, JsonResponse, HttpResponse
from django.views.decorators.csrf import ensure_csrf_cookie
from pathlib import Path
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.contrib.auth.forms import UserCreationForm



@ensure_csrf_cookie
def home(request):
	index_path = Path(settings.BASE_DIR) / "index.html"
	if not index_path.exists():
		raise Http404("index.html not found")
	return HttpResponse(index_path.read_text(encoding="utf-8"))


def _get_cart(session):
	cart = session.get("cart", {})
	if not isinstance(cart, dict):
		cart = {}
	return cart


@login_required
def cart_add(request):
	if request.method != "POST":
		return JsonResponse({"error": "POST required"}, status=405)
	# Support new naming (herb_id) while staying backward-compatible with product_id
	product_id = request.POST.get("herb_id") or request.POST.get("product_id") or "unknown"
	qty = request.POST.get("quantity") or "1"
	try:
		qty_int = max(1, int(qty))
	except Exception:
		qty_int = 1
	from .models import Herb, CartItem
	# Resolve herb either by numeric id or by name; create if name not found
	herb = None
	if str(product_id).isdigit():
		try:
			herb = Herb.objects.get(pk=int(product_id))
		except Herb.DoesNotExist:
			return JsonResponse({"error": "Invalid herb id"}, status=400)
	else:
		herb_name = (request.POST.get("herb_name") or str(product_id)).strip()
		if not herb_name:
			return JsonResponse({"error": "Missing herb name"}, status=400)
		# Try case-insensitive match first to avoid unique conflicts, otherwise create
		herb = Herb.objects.filter(name__iexact=herb_name).first()
		if herb is None:
			herb = Herb.objects.create(name=herb_name)
	cart_item, _ = CartItem.objects.get_or_create(user=request.user, herb=herb)
	cart_item.quantity = cart_item.quantity + qty_int
	cart_item.save()
	total = sum(i.quantity for i in request.user.cart_items.all())
	return JsonResponse({"ok": True, "count": total})


def cart_count(request):
	# Anonymous users see 0; authenticated users get their saved cart count
	if not request.user.is_authenticated:
		return JsonResponse({"count": 0})
	try:
		total = sum(i.quantity for i in request.user.cart_items.all())
	except Exception:
		total = 0
	return JsonResponse({"count": total})


@login_required
def cart_clear(request):
	try:
		request.user.cart_items.all().delete()
	except Exception:
		pass
	return JsonResponse({"ok": True, "count": 0})


def signup(request):
	if request.method == "POST":
		form = UserCreationForm(request.POST)
		if form.is_valid():
			form.save()
			return redirect("login")
	else:
		form = UserCreationForm()
	return render(request, "organic_theme/signup.html", {"form": form})

