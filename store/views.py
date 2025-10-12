from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib import messages
from .models import Product, Category, Cart, CartItem, Order, OrderItem, Customer
from .forms import LoginForm, ProfileForm, ReviewForm, SignupForm, CheckoutForm

# ------------------- Home -------------------
def home(request):
    products = Product.objects.filter(available=True)[:8]
    categories = Category.objects.all()
    return render(request, 'store/home.html', {'products': products, 'categories': categories})

# ------------------- Product List -------------------
def product_list(request, category_slug=None):
    products = Product.objects.filter(available=True)
    categories = Category.objects.all()
    if category_slug:
        products = products.filter(category__slug=category_slug)
    query = request.GET.get('q')
    if query:
        products = products.filter(name__icontains=query)
    return render(request, 'store/product_list.html', {'products': products, 'categories': categories})

# ------------------- Product Detail -------------------
# ------------------- Product Detail -------------------
def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug)
    reviews = product.reviews.all().order_by('-created_at')  # fetch reviews

    if request.method == 'POST':
        if request.user.is_authenticated:
            # Include request.FILES for image upload
            form = ReviewForm(request.POST, request.FILES)
            if form.is_valid():
                review = form.save(commit=False)
                review.user = request.user
                review.product = product
                review.save()
                return redirect('product_detail', slug=slug)
        else:
            return redirect('login')
    else:
        form = ReviewForm()

    return render(request, 'store/product_detail.html', {
        'product': product,
        'reviews': reviews,
        'form': form
    })


# ------------------- Cart -------------------
def cart_view(request):
    if request.user.is_authenticated:
        customer, _ = Customer.objects.get_or_create(user=request.user)
        cart, _ = Cart.objects.get_or_create(customer=customer, ordered=False)
        return render(request, 'store/cart.html', {'cart': cart})
    messages.info(request, "Please login first")
    return redirect('login')

def add_to_cart(request, product_id):
    if request.user.is_authenticated:
        customer, _ = Customer.objects.get_or_create(user=request.user)
        cart, _ = Cart.objects.get_or_create(customer=customer, ordered=False)
        product = get_object_or_404(Product, id=product_id)
        cart_item, created = CartItem.objects.get_or_create(cart=cart, product=product)
        if not created:
            cart_item.quantity += 1
            cart_item.save()
        return redirect('cart')
    messages.info(request, "Please login first")
    return redirect('login')

def remove_from_cart(request, item_id):
    if request.user.is_authenticated:
        item = get_object_or_404(CartItem, id=item_id, cart__customer__user=request.user)
        item.delete()
        return redirect('cart')
    messages.info(request, "Please login first")
    return redirect('login')

# ------------------- Checkout -------------------
def checkout(request):
    if not request.user.is_authenticated:
        messages.info(request, "Please login first")
        return redirect('login')

    customer, _ = Customer.objects.get_or_create(user=request.user)
    cart = Cart.objects.filter(customer=customer, ordered=False).first()

    if request.method == 'POST':
        form = CheckoutForm(request.POST)
        if form.is_valid():
            order = Order.objects.create(customer=customer)
            for item in cart.items.all():
                OrderItem.objects.create(
                    order=order,
                    product=item.product,
                    quantity=item.quantity,
                    price=item.product.price
                )
            cart.ordered = True
            cart.save()
            messages.success(request, "Order placed successfully")
            return redirect('my_orders')
    else:
        form = CheckoutForm()

    return render(request, 'store/checkout.html', {'cart': cart, 'form': form})

# ------------------- Signup -------------------
def signup_view(request):
    if request.method == 'POST':
        form = SignupForm(request.POST)
        if form.is_valid():
            user = form.save()
            Customer.objects.create(user=user)
            login(request, user)
            return redirect('home')
    else:
        form = SignupForm()
    
    return render(request, 'store/signup.html', {'form': form})

# ------------------- Login -------------------
def login_view(request):
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('home')
        else:
            messages.error(request, "Invalid credentials")
    else:
        form = LoginForm()
    
    return render(request, 'store/login.html', {'form': form})

# ------------------- Logout -------------------
def logout_view(request):
    logout(request)
    return redirect('home')

# ------------------- Orders -------------------
def my_orders(request):
    if request.user.is_authenticated:
        customer, _ = Customer.objects.get_or_create(user=request.user)
        orders = Order.objects.filter(customer=customer)
        return render(request, 'store/my_orders.html', {'orders': orders})
    messages.info(request, "Please login first")
    return redirect('login')

# ------------------- Profile -------------------
def profile_view(request):
    if not request.user.is_authenticated:
        messages.info(request, "Please login first")
        return redirect('login')

    user = request.user
    if request.method == 'POST':
        form = ProfileForm(request.POST, instance=user)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated successfully")
            return redirect('profile')
    else:
        form = ProfileForm(instance=user)

    return render(request, 'store/profile.html', {'form': form})

# ------------------- Order Detail -------------------
def order_detail(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    return render(request, 'store/order_detail.html', {'order': order})

def about(request):
    return render(request, 'store/about.html')
