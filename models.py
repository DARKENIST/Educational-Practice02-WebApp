from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()

class Role(db.Model):
    __tablename__ = 'role'
    idrole = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)

class User(UserMixin, db.Model):
    __tablename__ = 'User'
    iduser = db.Column(db.Integer, primary_key=True)
    firstname = db.Column(db.String(50), nullable=False)
    lastname = db.Column(db.String(50), nullable=False)
    patronymic = db.Column(db.String(50))
    email = db.Column(db.String(80))
    telephone = db.Column(db.String(22), nullable=False)
    login = db.Column(db.String(50), unique=True)
    password = db.Column(db.String(255))
    idrole = db.Column(db.Integer, db.ForeignKey('role.idrole'))
    address = db.Column(db.String(200))
    role = db.relationship('Role')

    def set_password(self, password):
        self.password = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password, password)
    
    def get_id(self):
        return str(self.iduser)
    
    @property
    def role_name(self):
        return self.role.title if self.role else None

class Category(db.Model):
    __tablename__ = 'category'
    idcategory = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(500))

class MenuItem(db.Model):
    __tablename__ = 'menuitem'
    idmenuitem = db.Column(db.Integer, primary_key=True)
    idcategory = db.Column(db.Integer, db.ForeignKey('category.idcategory'), nullable=False)
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(500))
    cost = db.Column(db.Numeric(10,2), nullable=False)
    isavailable = db.Column(db.Boolean, nullable=False, default=True)
    category = db.relationship('Category')

class Supplier(db.Model):
    __tablename__ = 'supplier'
    idsupplier = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    contactperson = db.Column(db.String(200))
    telephone = db.Column(db.String(22), nullable=False)
    email = db.Column(db.String(200))
    address = db.Column(db.String(200))

class Ingredient(db.Model):
    __tablename__ = 'ingredient'
    idingredient = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    unit = db.Column(db.String(20), nullable=False)
    stockquantity = db.Column(db.Numeric(10,3), nullable=False)
    minstock = db.Column(db.Numeric(10,3), nullable=False)
    idsupplier = db.Column(db.Integer, db.ForeignKey('supplier.idsupplier'), nullable=False)
    supplier = db.relationship('Supplier')

class Recipe(db.Model):
    __tablename__ = 'recipe'
    idrecipe = db.Column(db.Integer, primary_key=True)
    idmenuitem = db.Column(db.Integer, db.ForeignKey('menuitem.idmenuitem'), nullable=False)
    quantity = db.Column(db.Numeric(10,3), nullable=False)
    idingredient = db.Column(db.Integer, db.ForeignKey('ingredient.idingredient'), nullable=False)
    menu_item = db.relationship('MenuItem')
    ingredient = db.relationship('Ingredient')

class OrderStatus(db.Model):
    __tablename__ = 'orderstatus'
    idorderstatus = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(50), nullable=False)

class PaymentMethod(db.Model):
    __tablename__ = 'paymentmethod'
    idpaymentmethod = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(50), nullable=False)
    isonline = db.Column(db.Boolean, nullable=False)

class PickupPoint(db.Model):
    __tablename__ = 'pickuppoint'
    idpickuppoint = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    address = db.Column(db.String(200), nullable=False)
    telephone = db.Column(db.String(22))
    workinghours = db.Column(db.String(100))

class Order(db.Model):
    __tablename__ = 'Order'
    idorder = db.Column(db.Integer, primary_key=True)
    iduser = db.Column(db.Integer, db.ForeignKey('User.iduser'))
    idorderstatus = db.Column(db.Integer, db.ForeignKey('orderstatus.idorderstatus'), nullable=False)
    idpaymentmethod = db.Column(db.Integer, db.ForeignKey('paymentmethod.idpaymentmethod'), nullable=False)
    idpickuppoint = db.Column(db.Integer, db.ForeignKey('pickuppoint.idpickuppoint'))
    deliveryaddress = db.Column(db.String(500))
    clientname = db.Column(db.String(100))
    clienttelephone = db.Column(db.String(22))
    orderdate = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    deliverytime = db.Column(db.DateTime)
    totalamount = db.Column(db.Numeric(10,2), nullable=False)
    idcourier = db.Column(db.Integer, db.ForeignKey('User.iduser'))
    idoperator = db.Column(db.Integer, db.ForeignKey('User.iduser'))
    ordernumber = db.Column(db.String(20), unique=True, nullable=False)
    user = db.relationship('User', foreign_keys=[iduser])
    status = db.relationship('OrderStatus', foreign_keys=[idorderstatus])
    items = db.relationship('OrderItem', back_populates='order')
    payment = db.relationship('PaymentMethod')
    pickup = db.relationship('PickupPoint')
    courier = db.relationship('User', foreign_keys=[idcourier])
    operator = db.relationship('User', foreign_keys=[idoperator])

class OrderItem(db.Model):
    __tablename__ = 'orderitem'
    idorderitem = db.Column(db.Integer, primary_key=True)
    idorder = db.Column(db.Integer, db.ForeignKey('Order.idorder'), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    idmenuitem = db.Column(db.Integer, db.ForeignKey('menuitem.idmenuitem'), nullable=False)
    priceatorder = db.Column(db.Numeric(10,2), nullable=False)
    order = db.relationship('Order', back_populates='items')
    menu_item = db.relationship('MenuItem', foreign_keys=[idmenuitem])