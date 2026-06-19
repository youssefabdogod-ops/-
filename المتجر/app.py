from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from flask_bcrypt import Bcrypt
import os
from werkzeug.utils import secure_filename

app = Flask(__name__)

app.config['SECRET_KEY'] = 'al_hokmdar_secret'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///store.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = 'static/uploads'

db = SQLAlchemy(app)
bcrypt = Bcrypt(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"

# ================= MODELS =================

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100))
    email = db.Column(db.String(100), unique=True)
    password = db.Column(db.String(255))


class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200))
    price = db.Column(db.Float)
    description = db.Column(db.Text)
    image = db.Column(db.String(255))
    available = db.Column(db.Boolean, default=True)


class Cart(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer)
    product_id = db.Column(db.Integer)


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# ================= HOME =================

@app.route('/')
def home():
    products = Product.query.all()
    return render_template('index.html', products=products)

# ================= REGISTER =================

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        hashed = bcrypt.generate_password_hash(request.form['password']).decode('utf-8')

        user = User(
            username=request.form['username'],
            email=request.form['email'],
            password=hashed
        )

        db.session.add(user)
        db.session.commit()

        return redirect('/login')

    return render_template('register.html')

# ================= LOGIN =================

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user = User.query.filter_by(email=request.form['email']).first()

        if user and bcrypt.check_password_hash(user.password, request.form['password']):
            login_user(user)
            return redirect('/')

        flash("خطأ في البيانات")

    return render_template('login.html')

# ================= LOGOUT =================

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect('/')

# ================= ADD PRODUCT =================

@app.route('/add-product', methods=['GET', 'POST'])
def add_product():

    if request.method == 'POST':

        file = request.files['image']
        filename = secure_filename(file.filename)

        file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))

        product = Product(
            name=request.form['name'],
            price=request.form['price'],
            description=request.form['description'],
            image=filename,
            available=True
        )

        db.session.add(product)
        db.session.commit()

        return redirect('/')

    return render_template('add_product.html')

# ================= PRODUCT PAGE =================

@app.route('/product/<int:id>')
def product_page(id):
    product = Product.query.get_or_404(id)
    return render_template('product.html', product=product)

# ================= CART =================

@app.route('/cart/add/<int:id>')
@login_required
def add_cart(id):
    item = Cart(user_id=current_user.id, product_id=id)
    db.session.add(item)
    db.session.commit()
    return redirect('/')

@app.route('/cart')
@login_required
def cart():
    items = Cart.query.filter_by(user_id=current_user.id).all()
    return render_template('cart.html', items=items)

# ================= RUN =================

if __name__ == '__main__':
    with app.app_context():
        db.create_all()

    if not os.path.exists('static/uploads'):
        os.makedirs('static/uploads')

   if __name__ == "__main__":
    app.run()