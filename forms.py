from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, DecimalField, BooleanField, SelectField, IntegerField, PasswordField, SubmitField
from wtforms.validators import DataRequired, Length, NumberRange, Optional, ValidationError, Email, EqualTo
from models import Category, Supplier, User

class MenuItemForm(FlaskForm):
    category = SelectField('Категория', coerce=int, validators=[DataRequired()])
    title = StringField('Название', validators=[DataRequired(), Length(max=100)])
    description = TextAreaField('Описание', validators=[Optional(), Length(max=500)])
    cost = DecimalField('Цена', validators=[DataRequired(), NumberRange(min=0.01)])
    is_available = BooleanField('Доступно для заказа')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.category.choices = [(c.idcategory, c.title) for c in Category.query.all()]

class IngredientForm(FlaskForm):
    title = StringField('Название', validators=[DataRequired(), Length(max=100)])
    unit = SelectField('Единица измерения', choices=[('кг', 'кг'), ('л', 'л'), ('шт', 'шт')])
    stock_quantity = DecimalField('Текущий остаток', validators=[DataRequired(), NumberRange(min=0)])
    min_stock = DecimalField('Минимальный запас', validators=[DataRequired(), NumberRange(min=0)])
    supplier = SelectField('Поставщик', coerce=int, validators=[DataRequired()])

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.supplier.choices = [(s.idsupplier, s.name) for s in Supplier.query.all()]

class OrderForm(FlaskForm):
    client_name = StringField('Имя клиента', validators=[Optional(), Length(max=100)])
    client_phone = StringField('Телефон', validators=[Optional(), Length(max=22)])
    delivery_address = StringField('Адрес доставки', validators=[Optional(), Length(max=500)])
    id_pickup_point = SelectField('Пункт самовывоза', coerce=int, validators=[Optional()])
    id_payment_method = SelectField('Способ оплаты', coerce=int, validators=[DataRequired()])
    id_order_status = SelectField('Статус', coerce=int, validators=[DataRequired()])
    id_courier = SelectField('Курьер', coerce=int, validators=[Optional()])

class LoginForm(FlaskForm):
    username = StringField('Логин', validators=[DataRequired()])
    password = PasswordField('Пароль', validators=[DataRequired()])
    remember = BooleanField('Запомнить меня')
    submit = SubmitField('Войти')

class RegistrationForm(FlaskForm):
    username = StringField('Логин', validators=[DataRequired()])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Пароль', validators=[DataRequired()])
    password2 = PasswordField('Повторите пароль', validators=[DataRequired(), EqualTo('password')])
    firstname = StringField('Имя', validators=[DataRequired()])
    lastname = StringField('Фамилия', validators=[DataRequired()])
    patronymic = StringField('Отчество', validators=[DataRequired()])
    phone = StringField('Телефон', validators=[DataRequired()])
    submit = SubmitField('Зарегистрироваться')

    def validate_username(self, username):
        user = User.query.filter_by(login=username.data).first()
        if user is not None:
            raise ValidationError('Этот логин уже занят.')