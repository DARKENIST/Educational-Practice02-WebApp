from flask import Flask, render_template, redirect, url_for, flash, request, abort
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from flask import session 
from config import Config
from models import db, User, Role, MenuItem, Ingredient, Order, OrderStatus, PaymentMethod, PickupPoint, Supplier, Category, OrderItem
from forms import LoginForm, RegistrationForm, MenuItemForm, IngredientForm, OrderForm
from functools import wraps
from datetime import datetime
import random
import string

app = Flask(__name__)
app.config.from_object(Config)
db.init_app(app)

login_manager = LoginManager(app)
login_manager.login_view = 'login'

def role_required(*roles):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not current_user.is_authenticated or current_user.role_name not in roles:
                abort(403)
            return f(*args, **kwargs)
        return decorated_function
    return decorator

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# ---------- Аутентификация ----------
@app.route('/login', methods=['GET', 'POST'])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(login=form.username.data).first()
        if user and user.check_password(form.password.data):
            login_user(user, remember=form.remember.data)
            flash('Вы успешно вошли в систему.', 'success')
            # Перенаправление в зависимости от роли
            if user.role_name == 'Администратор':
                return redirect(url_for('admin_dashboard'))
            elif user.role_name == 'Оператор-менеджер':
                return redirect(url_for('operator_dashboard'))
            elif user.role_name == 'Повар':
                return redirect(url_for('cook_dashboard'))
            elif user.role_name == 'Курьер':
                return redirect(url_for('courier_dashboard'))
            elif user.role_name == 'Клиент':
                return redirect(url_for('client_dashboard'))
        flash('Неверный логин или пароль', 'danger')
    return render_template('auth/login.html', form=form)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))

# ---------- Ролевые дашборды ----------
@app.route('/admin/dashboard')
@login_required
@role_required('Администратор')
def admin_dashboard():
    return render_template('dashboard.html')

@app.route('/operator/dashboard')
@login_required
@role_required('Оператор-менеджер')
def operator_dashboard():
    orders = Order.query.order_by(Order.orderdate.desc()).limit(5).all()
    return render_template('dashboard.html', orders=orders)

@app.route('/cook/dashboard')
@login_required
@role_required('Повар')
def cook_dashboard():
    orders = Order.query.filter(Order.idorderstatus.in_([1,2])).order_by(Order.orderdate).all()
    return render_template('dashboard.html', orders=orders)

@app.route('/courier/dashboard')
@login_required
@role_required('Курьер')
def courier_dashboard():
    orders = Order.query.filter(
        Order.idcourier == current_user.iduser,
        Order.idorderstatus.in_([3,4])
    ).order_by(Order.orderdate).all()
    return render_template('dashboard.html', orders=orders)


@app.route('/client/dashboard')
@login_required
@role_required('Клиент')
def client_dashboard():
    orders = Order.query.filter_by(iduser=current_user.iduser).order_by(Order.orderdate.desc()).all()
    return render_template('dashboard.html', orders=orders)

# ---------- CRUD для Меню (только администратор) ----------
@app.route('/admin/menu')
@login_required
@role_required('Администратор')
def admin_menu():
    items = MenuItem.query.all()
    return render_template('admin/menu.html', items=items)

@app.route('/admin/menu/new', methods=['GET', 'POST'])
@login_required
@role_required('Администратор')
def admin_menu_new():
    form = MenuItemForm()
    if form.validate_on_submit():
        item = MenuItem(
            idcategory=form.category.data,
            title=form.title.data,
            description=form.description.data,
            cost=form.cost.data,
            isavailable=form.is_available.data
        )
        db.session.add(item)
        db.session.commit()
        flash('Блюдо добавлено', 'success')
        return redirect(url_for('admin_menu'))
    return render_template('admin/menu_form.html', form=form, title='Новое блюдо')

@app.route('/admin/menu/<int:id>/edit', methods=['GET', 'POST'])
@login_required
@role_required('Администратор')
def admin_menu_edit(id):
    item = MenuItem.query.get_or_404(id)
    form = MenuItemForm(obj=item)
    if form.validate_on_submit():
        item.idcategory = form.category.data
        item.title = form.title.data
        item.description = form.description.data
        item.cost = form.cost.data
        item.isavailable = form.is_available.data
        db.session.commit()
        flash('Изменения сохранены', 'success')
        return redirect(url_for('admin_menu'))
    form.category.data = item.idcategory
    return render_template('admin/menu_form.html', form=form, title='Редактирование')

@app.route('/admin/menu/<int:id>/delete', methods=['POST'])
@login_required
@role_required('Администратор')
def admin_menu_delete(id):
    item = MenuItem.query.get_or_404(id)
    item.isavailable = False
    db.session.commit()
    flash('Блюдо удалено (скрыто из меню)', 'success')
    return redirect(url_for('admin_menu'))

# ---------- CRUD для Ингредиентов (администратор) ----------
@app.route('/admin/ingredients')
@login_required
@role_required('Администратор')
def admin_ingredients():
    ingredients = Ingredient.query.all()
    return render_template('admin/ingredients.html', ingredients=ingredients)

@app.route('/admin/ingredients/new', methods=['GET', 'POST'])
@login_required
@role_required('Администратор')
def admin_ingredient_new():
    form = IngredientForm()
    if form.validate_on_submit():
        ing = Ingredient(
            title=form.title.data,
            unit=form.unit.data,
            stockquantity=form.stock_quantity.data,
            minstock=form.min_stock.data,
            idsupplier=form.supplier.data
        )
        db.session.add(ing)
        db.session.commit()
        flash('Ингредиент добавлен', 'success')
        return redirect(url_for('admin_ingredients'))
    return render_template('admin/ingredient_form.html', form=form, title='Новый ингредиент')

@app.route('/admin/ingredients/<int:id>/edit', methods=['GET', 'POST'])
@login_required
@role_required('Администратор')
def admin_ingredient_edit(id):
    ing = Ingredient.query.get_or_404(id)
    form = IngredientForm(obj=ing)
    if form.validate_on_submit():
        ing.title = form.title.data
        ing.unit = form.unit.data
        ing.stockquantity = form.stock_quantity.data
        ing.minstock = form.min_stock.data
        ing.idsupplier = form.supplier.data
        db.session.commit()
        flash('Изменения сохранены', 'success')
        return redirect(url_for('admin_ingredients'))
    return render_template('admin/ingredient_form.html', form=form, title='Редактирование')

@app.route('/admin/ingredients/<int:id>/delete', methods=['POST'])
@login_required
@role_required('Администратор')
def admin_ingredient_delete(id):
    ing = Ingredient.query.get_or_404(id)
    db.session.delete(ing)
    db.session.commit()
    flash('Ингредиент удалён', 'success')
    return redirect(url_for('admin_ingredients'))

# ---------- CRUD для Заказов (оператор + администратор) ----------
@app.route('/operator/orders')
@login_required
@role_required('Оператор-менеджер', 'Администратор')
def operator_orders():
    orders = Order.query.order_by(Order.orderdate.desc()).all()
    return render_template('operator/orders.html', orders=orders)

@app.route('/operator/orders/new', methods=['GET', 'POST'])
@login_required
@role_required('Оператор-менеджер', 'Администратор')
def operator_order_new():
    form = OrderForm()
    form.id_payment_method.choices = [(p.idpaymentmethod, p.title) for p in PaymentMethod.query.all()]
    form.id_order_status.choices = [(s.idorderstatus, s.title) for s in OrderStatus.query.all()]
    form.id_pickup_point.choices = [(0, '-- Не выбрано --')] + [(p.idpickuppoint, p.title) for p in PickupPoint.query.all()]
    couriers = User.query.join(Role).filter(Role.title == 'Курьер').all()
    form.id_courier.choices = [(0, '-- Не назначен --')] + [(c.iduser, c.lastname + ' ' + c.firstname) for c in couriers]

    if form.validate_on_submit():
        # Генерация уникального номера заказа
        import random, string
        order_number = 'ORD-' + ''.join(random.choices(string.digits, k=6))

        order = Order(
            iduser=None,
            idorderstatus=form.id_order_status.data,
            idpaymentmethod=form.id_payment_method.data,
            idpickuppoint=form.id_pickup_point.data if form.id_pickup_point.data != 0 else None,
            deliveryaddress=form.delivery_address.data,
            clientname=form.client_name.data,
            clienttelephone=form.client_phone.data,
            orderdate=datetime.utcnow(),
            totalamount=0, 
            idcourier=form.id_courier.data if form.id_courier.data != 0 else None,
            idoperator=current_user.iduser,
            ordernumber=order_number
        )
        db.session.add(order)
        db.session.flush() 

        # Обработка позиций из формы
        menu_item_ids = request.form.getlist('menu_item_id[]')
        quantities = request.form.getlist('quantity[]')
        total = 0
        for mid, qty in zip(menu_item_ids, quantities):
            if mid and qty:
                menu_item = MenuItem.query.get(int(mid))
                if menu_item:
                    item = OrderItem(
                        idorder=order.idorder,
                        idmenuitem=int(mid),
                        quantity=int(qty),
                        priceatorder=menu_item.cost
                    )
                    db.session.add(item)
                    total += menu_item.cost * int(qty)

        order.totalamount = total
        db.session.commit()
        flash('Заказ успешно создан', 'success')
        return redirect(url_for('operator_orders'))

    menu_items = MenuItem.query.filter_by(isavailable=True).all()
    return render_template('operator/order_form.html', form=form, title='Новый заказ', menu_items=menu_items, items=[])

@app.route('/operator/orders/<int:id>/edit', methods=['GET', 'POST'])
@login_required
@role_required('Оператор-менеджер', 'Администратор')
def operator_order_edit(id):
    order = Order.query.get_or_404(id)
    form = OrderForm(obj=order)

    form.id_payment_method.choices = [(p.idpaymentmethod, p.title) for p in PaymentMethod.query.all()]
    form.id_order_status.choices = [(s.idorderstatus, s.title) for s in OrderStatus.query.all()]
    form.id_pickup_point.choices = [(0, '-- Не выбрано --')] + [(p.idpickuppoint, p.title) for p in PickupPoint.query.all()]
    couriers = User.query.join(Role).filter(Role.title == 'Курьер').all()
    form.id_courier.choices = [(0, '-- Не назначен --')] + [(c.iduser, c.lastname + ' ' + c.firstname) for c in couriers]

    if form.validate_on_submit():
        order.idorderstatus = form.id_order_status.data
        order.idpaymentmethod = form.id_payment_method.data
        order.idpickuppoint = form.id_pickup_point.data if form.id_pickup_point.data != 0 else None
        order.deliveryaddress = form.delivery_address.data
        order.clientname = form.client_name.data
        order.clienttelephone = form.client_phone.data
        order.idcourier = form.id_courier.data if form.id_courier.data != 0 else None

        OrderItem.query.filter_by(idorder=order.idorder).delete()

        menu_item_ids = request.form.getlist('menu_item_id[]')
        quantities = request.form.getlist('quantity[]')
        total = 0
        for mid, qty in zip(menu_item_ids, quantities):
            if mid and qty:
                menu_item = MenuItem.query.get(int(mid))
                if menu_item:
                    item = OrderItem(
                        idorder=order.idorder,
                        idmenuitem=int(mid),
                        quantity=int(qty),
                        priceatorder=menu_item.cost
                    )
                    db.session.add(item)
                    total += menu_item.cost * int(qty)

        order.totalamount = total
        db.session.commit()
        flash('Заказ обновлён', 'success')
        return redirect(url_for('operator_orders'))

    items = OrderItem.query.filter_by(idorder=order.idorder).all()
    menu_items = MenuItem.query.filter_by(isavailable=True).all()
    return render_template('operator/order_form.html', form=form, title='Редактирование заказа', menu_items=menu_items, items=items)

@app.route('/operator/orders/<int:id>/status', methods=['POST'])
@login_required
@role_required('Оператор-менеджер', 'Администратор', 'Повар', 'Курьер')
def order_change_status(id):
    order = Order.query.get_or_404(id)
    new_status_id = request.form.get('status_id')
    if new_status_id:
        order.idorderstatus = int(new_status_id)
        if int(new_status_id) == 4: 
            order.idcourier = current_user.iduser if current_user.role_name == 'Курьер' else order.idcourier
        db.session.commit()
        flash('Статус обновлён', 'success')
    return redirect(request.referrer or url_for('index'))

@app.route('/cook/orders')
@login_required
@role_required('Повар')
def cook_orders():
    orders = Order.query.filter(Order.idorderstatus.in_([1,2])).order_by(Order.orderdate).all()
    return render_template('cook/orders.html', orders=orders)

@app.route('/courier/orders')
@login_required
@role_required('Курьер')
def courier_orders():
    orders = Order.query.filter(Order.idorderstatus.in_([3,4]), Order.idcourier == current_user.iduser).all()
    return render_template('courier/orders.html', orders=orders)

# ---------- Публичные маршруты (для гостей и клиентов) ----------
@app.route('/')
def index():
    items = MenuItem.query.filter_by(isavailable=True).all()
    categories = Category.query.all()
    return render_template('index.html', items=items, categories=categories)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    form = RegistrationForm()
    if form.validate_on_submit():
        user = User(
            firstname=form.firstname.data,
            lastname=form.lastname.data,
            patronymic=form.patronymic.data,
            email=form.email.data,
            telephone=form.phone.data,
            login=form.username.data,
            idrole=5 
        )
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()
        flash('Регистрация прошла успешно! Теперь вы можете войти.', 'success')
        return redirect(url_for('login'))
    return render_template('auth/register.html', form=form)


# ---------- Корзина и заказы ----------
@app.route('/add_to_cart/<int:item_id>', methods=['POST'])
def add_to_cart(item_id):
    item = MenuItem.query.get_or_404(item_id)
    if not item.isavailable:
        flash('Товар недоступен', 'warning')
        return redirect(url_for('index'))

    cart = session.get('cart', [])
    found = False
    for cart_item in cart:
        if cart_item['id'] == item_id:
            cart_item['quantity'] += 1
            found = True
            break
    if not found:
        cart.append({
            'id': item.idmenuitem,
            'title': item.title,
            'cost': float(item.cost),
            'quantity': 1
        })
    session['cart'] = cart
    flash(f'{item.title} добавлен в корзину', 'success')
    return redirect(url_for('cart'))

@app.route('/cart')
def cart():
    cart_items = session.get('cart', [])
    total = sum(item['cost'] * item['quantity'] for item in cart_items)
    return render_template('cart.html', cart_items=cart_items, total=total)

@app.route('/cart/update/<int:item_id>', methods=['POST'])
def cart_update(item_id):
    quantity = request.form.get('quantity', type=int)
    if quantity and quantity > 0:
        cart = session.get('cart', [])
        for item in cart:
            if item['id'] == item_id:
                item['quantity'] = quantity
                break
        session['cart'] = cart
    return redirect(url_for('cart'))

@app.route('/cart/remove/<int:item_id>', methods=['POST'])
def cart_remove(item_id):
    cart = session.get('cart', [])
    cart = [item for item in cart if item['id'] != item_id]
    session['cart'] = cart
    return redirect(url_for('cart'))

@app.route('/cart/checkout', methods=['POST'])
def cart_checkout():
    cart = session.get('cart', [])
    if not cart:
        flash('Корзина пуста', 'warning')
        return redirect(url_for('index'))

    client_name = request.form.get('client_name', '').strip()
    client_phone = request.form.get('client_phone', '').strip()
    delivery_address = request.form.get('delivery_address', '').strip()

    if current_user.is_authenticated:
        user_id = current_user.iduser
        if not client_name:
            client_name = f"{current_user.lastname} {current_user.firstname}"
        if not client_phone:
            client_phone = current_user.telephone
    else:
        user_id = None
        if not client_name or not client_phone:
            flash('Для оформления заказа необходимо указать имя и телефон', 'danger')
            return redirect(url_for('cart'))

    import random, string
    order_number = 'ORD-' + ''.join(random.choices(string.digits, k=6))

    order = Order(
        iduser=user_id,
        idorderstatus=1,
        idpaymentmethod=1, 
        deliveryaddress=delivery_address,
        clientname=client_name,
        clienttelephone=client_phone,
        orderdate=datetime.utcnow(),
        totalamount=sum(item['cost'] * item['quantity'] for item in cart),
        ordernumber=order_number
    )
    db.session.add(order)
    db.session.flush()

    for item in cart:
        order_item = OrderItem(
            idorder=order.idorder,
            idmenuitem=item['id'],
            quantity=item['quantity'],
            priceatorder=item['cost']
        )
        db.session.add(order_item)

    db.session.commit()

    session.pop('cart', None)

    flash(f'Заказ {order_number} успешно оформлен!', 'success')
    return redirect(url_for('index'))

# ---------- Запуск ----------
if __name__ == '__main__':
    with app.app_context():
        db.create_all() 
    app.run(debug=True)