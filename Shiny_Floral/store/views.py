from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from .forms import LoginForm, OrderForm, ProductForm, SignUpForm
from .models import Order, Product


def is_admin(user):
    return user.is_staff or user.is_superuser


def home(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    products = Product.objects.all().order_by("-created_at")[:6]
    return render(request, "store/home.html", {"products": products})


def login_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    form = LoginForm(request, data=request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.get_user()
        login(request, user)
        return redirect("dashboard")
    return render(request, "store/login.html", {"form": form})


def signup_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    form = SignUpForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, "Compte cree avec succes.")
        return redirect("product_list")
    return render(request, "store/signup.html", {"form": form})


def logout_view(request):
    logout(request)
    return redirect("home")


@login_required
def dashboard_redirect(request):
    if is_admin(request.user):
        return redirect("admin_dashboard")
    return redirect("product_list")


@login_required
@user_passes_test(is_admin)
def admin_dashboard(request):
    query = request.GET.get("q", "")
    products = Product.objects.all().order_by("-created_at")
    if query:
        products = products.filter(Q(name__icontains=query) | Q(price__icontains=query))
    form = ProductForm()
    return render(
        request,
        "store/admin_dashboard.html",
        {"products": products, "form": form, "query": query},
    )


@login_required
@user_passes_test(is_admin)
def product_create(request):
    if request.method != "POST":
        return redirect("admin_dashboard")
    form = ProductForm(request.POST)
    if form.is_valid():
        form.save()
        messages.success(request, "Accessoire ajoute avec succes.")
    else:
        messages.error(request, "Verification echouee. Verifiez les champs.")
    return redirect("admin_dashboard")


@login_required
@user_passes_test(is_admin)
def product_edit(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    form = ProductForm(request.POST or None, instance=product)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Produit modifie avec succes.")
        return redirect("admin_dashboard")
    return render(request, "store/product_edit.html", {"form": form, "product": product})


@login_required
@user_passes_test(is_admin)
def product_delete(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    if request.method == "POST":
        product.delete()
        messages.success(request, "Produit supprime.")
        return redirect("admin_dashboard")
    return render(request, "store/product_delete.html", {"product": product})


def product_list(request):
    query = request.GET.get("q", "")
    products = Product.objects.all().order_by("-created_at")
    if query:
        products = products.filter(Q(name__icontains=query) | Q(price__icontains=query))
    order_form = OrderForm()
    return render(
        request,
        "store/product_list.html",
        {"products": products, "query": query, "order_form": order_form},
    )


def place_order(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    if not request.user.is_authenticated:
        return redirect("login")
    if request.method != "POST":
        return redirect("product_list")
    form = OrderForm(request.POST)
    if form.is_valid():
        order = form.save(commit=False)
        order.user = request.user
        order.product = product
        order.save()
        messages.success(request, "Commande enregistree avec succes.")
    else:
        messages.error(request, "Quantite invalide.")
    return redirect("product_list")


@login_required
def my_orders(request):
    orders = Order.objects.filter(user=request.user).select_related("product").order_by("-created_at")
    total_price = sum(order.total for order in orders)
    return render(request, "store/my_orders.html", {"orders": orders, "total_price": total_price})


@login_required
def order_delete(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    if request.method == "POST":
        order.delete()
        messages.success(request, "Commande supprimee avec succes.")
    return redirect("my_orders")
