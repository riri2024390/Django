from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("login/", views.login_view, name="login"),
    path("signup/", views.signup_view, name="signup"),
    path("logout/", views.logout_view, name="logout"),
    path("dashboard/", views.dashboard_redirect, name="dashboard"),
    path("admin-dashboard/", views.admin_dashboard, name="admin_dashboard"),
    path("admin-dashboard/product/create/", views.product_create, name="product_create"),
    path("admin-dashboard/product/<int:product_id>/edit/", views.product_edit, name="product_edit"),
    path("admin-dashboard/product/<int:product_id>/delete/", views.product_delete, name="product_delete"),
    path("products/", views.product_list, name="product_list"),
    path("products/<int:product_id>/order/", views.place_order, name="place_order"),
    path("my-orders/", views.my_orders, name="my_orders"),
    path("my-orders/<int:order_id>/delete/", views.order_delete, name="order_delete"),
]
