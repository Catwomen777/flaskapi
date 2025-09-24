from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_marshmallow import Marshmallow
from sqlalchemy.orm import DeclarativeBase, relationship, mapped_column, Mapped
from typing import List
from sqlalchemy import Integer, String, Float, Date, ForeignKey, Table
from marshmallow import ValidationError, EXCLUDE
from flask_marshmallow import Marshmallow
from sqlalchemy import select
from marshmallow_sqlalchemy import SQLAlchemyAutoSchema, auto_field

app = Flask(__name__)

app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:Cats7@localhost/ecommerce_api'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

class Base(DeclarativeBase):
    pass


db = SQLAlchemy(app, model_class=Base)
ma = Marshmallow(app)





class Customer(Base):
    __tablename__ = 'customers'
    
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(db.String(225), nullable=False)
    email: Mapped[str] = mapped_column(db.String(225))
    address: Mapped[str] = mapped_column(db.String(225))
    
    orders: Mapped[List['Orders']] = db.relationship(back_populates='customer')
    
order_products = db.Table(
    'order_products',
    Base.metadata,
    db.Column('order_id', db.ForeignKey('orders.id'), primary_key=True),
    db.Column('product_id', db.ForeignKey('products.id'), primary_key=True)
)
    
    
class Orders(Base):
    __tablename__ = 'orders'
    
    id: Mapped[int] = mapped_column(primary_key=True)
    order_date: Mapped[Date] = mapped_column(db.Date, nullable=False, default=db.func.current_date())
    customer_id: Mapped[int] = mapped_column( db.ForeignKey('customers.id'))
    customer: Mapped['Customer'] = db.relationship(back_populates='orders')
    products: Mapped[List['Product']] = db.relationship(secondary=order_products, back_populates='orders')
    
class Product(Base):
    __tablename__ = 'products'
    
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(db.String(225), nullable=False,)
    price: Mapped[float] = mapped_column(db.Float, nullable=False)
    orders: Mapped[List['Orders']] = db.relationship(secondary=order_products, back_populates='products')
    
with app.app_context():
    db.create_all()
    
class CustomerSchema(ma.SQLAlchemySchema):
    class Meta:
        model = Customer
        load_instance = True 
        unknown = EXCLUDE
    id      = auto_field(dump_only=True)
    name    = auto_field(required=True)
    email   = auto_field(required=True)
    address = auto_field(required=True)
        
class ProductSchema(ma.SQLAlchemySchema):
    class Meta:
        model = Product
        load_instance = True
        unknown = EXCLUDE
    id = auto_field(dump_only=True)
    name = auto_field(required=True)
    price = auto_field(required=True)
        
class OrdersSchema(ma.SQLAlchemySchema):
    class Meta:
        model = Orders
        load_instance = True
        include_fk = True
        unknown = EXCLUDE
    id = auto_field(dump_only=True)
    
    order_date = auto_field(required=True)
    customer_id = auto_field(required=True)
    
    include_fk = True
        
customer_schema = CustomerSchema()
customers_schema = CustomerSchema(many=True)

product_schema = ProductSchema()
products_schema = ProductSchema(many=True)

orders_schema = OrdersSchema(many=True)
order_schema = OrdersSchema()

@app.route('/')
def home():
    return "Home"



@app.route('/customers', methods=['POST'])
def add_customer():
    try:
        customer_data = customer_schema.load(request.json)
    except ValidationError as err:
        return jsonify(err.messages), 400
    
    new_customer = Customer(name=customer_data['name'], email=customer_data['email'], address=customer_data['address'])
   
    db.session.add(new_customer)
    db.session.commit()
    
    return jsonify({"Message": " New Customer added successfully",
                    "customer": customer_schema.dump(new_customer)}), 201


@app.route('/customers', methods=['GET'])
def get_customers():
    query = select(Customer)
    result = db.session.execute(query).scalars().all()
    customers = result.all()
    return customers_schema.jsonify(customers)

@app.route('/customers/<int:id>', methods=['GET'])
def get_customer(id):
    query = select(Customer).where(Customer.id == id)
    result =db.session.execute(query).scalar().first()
    
    if result is None:
        return jsonify({"Message": "Customer not found"}), 404
    
@app.route('/customers/<int:id>', methods=['PUT'])
def update_customer(id):
    user = db.session.get(User, id)

    if not user:
        return jsonify({"message": "Invalid customer id"}), 400
    
    try:
        customer_data = customer_schema.load(request.json)
    except ValidationError as e:
        return jsonify(e.messages), 400
    
    user.name = customer_data['name']
    user.email = customer_data['email']

    db.session.commit()
    return customer_schema.jsonify(customer), 200

@app.route('/customers/<int:id>', methods=['DELETE'])
def delete_customer(id):
    customer = db.session.get(Customer, id)
    
    if not customer:
        return jsonify({"Message": "Invalid customer id"}), 400
    
    db.session.delete(customer)
    db.session.commit()
    
    return jsonify({"Message": "Customer deleted successfully"}), 200

    
@app.route('/products', methods=['POST'])

def create_product():
    try:
        product_data = product_schema.load(request.json)
    except ValidationError as e:
        return jsonify(e.messages), 400
    
    new_product = Product(name=product_data['name'], price=product_data['price'])
    db.session.add(new_product)
    db.session.commit()
    
    return jsonify({"Message": "New Product added successfully",
                    "product": product_schema.dump(new_product)}), 201
    
@app.route('/products', methods=['GET'])
def get_products():
    query = select(Product)
    result = db.session.execute(query).scalars().all()
    products = result.all()
    return products_schema.jsonify(products)

@app.route('/products/<int:id>', methods=['PUT'])
def update_product(id):
    product = db.session.get(Product, id)
    
    if not product:
        return jsonify({"Message": "Invalid product id"}), 400
    
    try:
        product_data = product_schema.load(request.json)
    except ValidationError as e:
        return jsonify(e.messages), 400
    
    product.name = product_data['name']
    product.price = product_data['price']
    
    db.session.commit()
    return product_schema.jsonify(product), 200

@app.route('/products/<int:id>', methods=['DELETE'])
def delete_product(id):
    product = db.session.get(Product, id)
    
    if not product:
        return jsonify({"Message": "Invalid product id"}), 400
    
    db.session.delete(product)
    db.session.commit()
    
    return jsonify({"Message": "Product deleted successfully"}), 200

   
@app.route('/orders', methods=['POST'])
def add_order():
    try:
        order_data = order_schema.load(request.json)
    except ValidationError as err:
        return jsonify(e.messages), 400
   
    
    customer = db.session.get(Customer, order_data['customer_id'])
    
    if customer:
        new_order = Orders(order_date=order_data['order_date'], customer_id = order_data['customer_id'])
        
        db.session.add(new_order)
        db.session.commit()
        
        
        return jsonify({"Message": "New Order added successfully",
                        "order": order_schema.dump(new_order)}), 201
        
         
        return jsonify({"Message": "Invalid customer id"}), 400
     
    @app.route('/orders/<int:order_id>/add_product/<int:product_id>', methods=['PUT'])
    def add_product(order_id, product_id):
        order = db.session.get(Orders, order_id)
        product = db.session.get(Product, product_id)
        
        if order and product:
            if product not in order.products:
                order.products.append(product)
                db.session.commit()
                
                return jsonify({"Message": "Product added to order successfully",
                                "order": order_schema.dump(order)}), 200
            else:
                return jsonify({"Message": "Product already in order"}), 400
        else:
            return jsonify({"Message": "Invalid order id or product id"}), 400
    order = db.session.get(Product, id)

@app.route('/orders/<int:id>', methods=['DELETE'])
def delete_order(id):
    order = db.session.get(Orders, id)
    if not order:
        return jsonify({"Message": "Invalid order id"}), 400
    db.session.delete(order)
    db.session.commit()
    return jsonify({"Message": "Order deleted successfully"}), 200
    
if __name__ == '__main__':
    app.run(debug=True)
    