from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, session
from flask_sqlalchemy import SQLAlchemy
from models import db, User, Product, Category
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = 'activewearx-secret-key'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///activewearx.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

login_manager = LoginManager()
login_manager.login_view = 'login'
login_manager.init_app(app)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# --- Routes ---

@app.route('/')
@login_required
def index():
    featured_products = Product.query.filter_by(is_featured=True).limit(4).all()
    categories = Category.query.all()
    return render_template('index.html', products=featured_products, categories=categories, user=current_user)

@app.route('/products')
@login_required
def products():
    category_id = request.args.get('category')
    search_query = request.args.get('search')
    
    query = Product.query
    if category_id:
        query = query.filter_by(category_id=category_id)
    if search_query:
        query = query.filter(Product.name.contains(search_query))
    
    all_products = query.all()
    categories = Category.query.all()
    return render_template('products.html', products=all_products, categories=categories)

@app.route('/product/<int:product_id>')
@login_required
def product_detail(product_id):
    product = Product.query.get_or_404(product_id)
    recommendations = Product.query.filter(Product.category_id == product.category_id, Product.id != product.id).limit(4).all()
    return render_template('product_detail.html', product=product, recommendations=recommendations)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        user = User.query.filter_by(email=email).first()
        
        if user and check_password_hash(user.password_hash, password):
            login_user(user)
            return redirect(url_for('index'))
        else:
            flash('Invalid email or password', 'error')
            
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
        
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        
        user_exists = User.query.filter_by(email=email).first()
        if user_exists:
            flash('Email already registered', 'error')
        else:
            new_user = User(
                username=username,
                email=email,
                password_hash=generate_password_hash(password)
            )
            db.session.add(new_user)
            db.session.commit()
            login_user(new_user)
            return redirect(url_for('index'))
            
    return render_template('register.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

@app.route('/cart')
@login_required
def cart():
    cart_items = session.get('cart', {})
    products = []
    total = 0
    for product_id, quantity in cart_items.items():
        product = Product.query.get(int(product_id))
        if product:
            products.append({
                'id': product.id,
                'name': product.name,
                'price': product.price,
                'image_url': product.image_url,
                'quantity': quantity,
                'subtotal': product.price * quantity
            })
            total += product.price * quantity
    return render_template('cart.html', products=products, total=total)

@app.route('/performance')
@login_required
def performance():
    training_products = Product.query.filter_by(category_id=2).limit(3).all()
    return render_template('performance.html', products=training_products)

@app.route('/sustainability')
@login_required
def sustainability():
    yoga_products = Product.query.filter_by(category_id=3).limit(3).all()
    return render_template('sustainability.html', products=yoga_products)

@app.route('/add-to-cart/<int:product_id>', methods=['POST'])
@login_required
def add_to_cart(product_id):
    if 'cart' not in session:
        session['cart'] = {}
    
    cart = session['cart']
    str_id = str(product_id)
    if str_id in cart:
        cart[str_id] += 1
    else:
        cart[str_id] = 1
    
    session['cart'] = cart
    session.modified = True
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return jsonify({'status': 'success', 'cart_count': sum(cart.values())})
    return redirect(url_for('cart'))

@app.route('/remove-from-cart/<int:product_id>')
def remove_from_cart(product_id):
    if 'cart' in session:
        cart = session['cart']
        str_id = str(product_id)
        if str_id in cart:
            del cart[str_id]
            session['cart'] = cart
            session.modified = True
    return redirect(url_for('cart'))

@app.route('/api/cart-count')
def cart_count():
    cart = session.get('cart', {})
    return jsonify({'count': sum(cart.values())})

# API for dynamic filtering
@app.route('/api/products')
def api_products():
    category_id = request.args.get('category')
    if category_id:
        products = Product.query.filter_by(category_id=category_id).all()
    else:
        products = Product.query.all()
    
    return jsonify([{
        'id': p.id,
        'name': p.name,
        'price': p.price,
        'image_url': p.image_url,
        'category': p.category.name
    } for p in products])

def seed_db():
    with app.app_context():
        db.create_all()
        
        if not Category.query.first():
            running = Category(name='Running')
            training = Category(name='Training')
            yoga = Category(name='Yoga')
            outdoor = Category(name='Outdoor')
            db.session.add_all([running, training, yoga, outdoor])
            db.session.commit()

            products = [
                Product(name='Apex Run Sneakers', description='High-performance running shoes with carbon plate technology.', price=129.99, image_url='https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=800', stock_quantity=50, category=running, is_featured=True),
                Product(name='Elite Compression Tee', description='Moisture-wicking compression shirt for peak performance.', price=45.00, image_url='https://images.unsplash.com/photo-1521572267360-ee0c2909d518?w=800', stock_quantity=100, category=training, is_featured=True),
                Product(name='Zen Flow Yoga Mat', description='Extra-thick non-slip mat for ultimate comfort during yoga.', price=65.00, image_url='https://images.unsplash.com/photo-1592432676556-28403bd92adb?w=800', stock_quantity=30, category=yoga, is_featured=True),
                Product(name='StormPeak Breathability Jacket', description='Weather-resistant jacket designed for trail runners.', price=180.00, image_url='https://images.unsplash.com/photo-1591047139829-d91aecb6caea?w=800', stock_quantity=20, category=outdoor, is_featured=True),
                Product(name='Sonic Sprint Shorts', description='Lightweight shorts with optimized airflow.', price=35.00, image_url='https://images.unsplash.com/photo-1591195853828-11db59a44f6b?w=800', stock_quantity=75, category=running),
                Product(name='Iron Grip Dumbbells', description='Adjustable weight set for home training.', price=150.00, image_url='https://images.unsplash.com/photo-1583454110551-21f2fa2afe61?w=800', stock_quantity=15, category=training),
            ]
            db.session.add_all(products)
            db.session.commit()

if __name__ == '__main__':
    seed_db()
    app.run(debug=True)
