from sqlalchemy import create_engine,Column,Integer,String,Float,Date
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import datetime
import os

# Debug message
print("Initializing database module...")

Base =declarative_base()

# Define database model

class Product(Base):
    __tablename__ = 'products'
    #__table_args__ = {"extend_existing": True}
    id = Column(Integer, primary_key=True)
    name = Column(String)
    price = Column(Float)
    category = Column(String)

class Customer(Base):
    __tablename__ = 'customers'
    #__table_args__ = {"extend_existing": True}
    id = Column(Integer, primary_key=True)
    name = Column(String)
    email = Column(String)
    address = Column(String)

# class Customer(Base):
#     __tablename__ = 'customers'
#     id = Column(Integer, primary_key=True)
#     name = Column(String)
#     email = Column(String)
#     address = Column(String)

class Order(Base):
    __tablename__ = 'orders'
    id = Column(Integer, primary_key=True)
    customer_id = Column(Integer)
    order_date = Column(Date)
    total_amount = Column(Float)

class OrderItem(Base):
    __tablename__ = 'order_items'
    id = Column(Integer, primary_key=True)
    product_id = Column(Integer)
    order_id = Column(Integer)
    quantity = Column(Integer)
    unit_price = Column(Float)


class Inventory(Base):
    __tablename__ = 'inventory'

    id = Column(Integer, primary_key=True)
    product_id = Column(Integer)
    quantity = Column(Integer)
    last_updated = Column(Date)


def init_db():
    print("Initializing database...")
    db_url = os.getenv("DATABASE_URL")
    print("DATABASE_URL =", db_url)
    engine = create_engine(db_url)
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    session = Session()

    # Add sample data if tables are empty
    if session.query(Product).count() == 0:
        print("Adding sample data...")

        # Sample Products
        products = [
            Product(name='Laptop', price=999.99, category='Electronics'),
            Product(name='Smartphone', price=499.99, category='Electronics'),
            Product(name='Headphones', price=99.99, category='Electronics'),
            Product(name='T-shirt', price=19.99, category='Clothing'),
            Product(name='Jeans', price=49.99, category='Clothing')
        ]
        session.add_all(products)

        # Sample Customers
        customers = [
            Customer(name='John Doe', email='john@example.com', address='123 Main St'),
            Customer(name='Jane Smith', email='jane@example.com', address='456 Oak Ave'),
            Customer(name='Bob Wilson', email='bob@example.com', address='789 Pine Rd')
        ]
        session.add_all(customers)

        # Sample Orders
        orders = [
            Order(customer_id=1, order_date=datetime.date(2025, 8, 1), total_amount=1099.98),
            Order(customer_id=2, order_date=datetime.date(2025, 8, 5), total_amount=599.98),
            Order(customer_id=3, order_date=datetime.date(2025, 8, 10), total_amount=69.98)
        ]
        session.add_all(orders)

        # Sample Order Items
        order_items = [
            OrderItem(order_id=1, product_id=1, quantity=1, unit_price=999.99),
            OrderItem(order_id=1, product_id=3, quantity=1, unit_price=99.99),
            OrderItem(order_id=2, product_id=2, quantity=1, unit_price=499.99),
            OrderItem(order_id=2, product_id=4, quantity=5, unit_price=19.99),
            OrderItem(order_id=3, product_id=4, quantity=2, unit_price=19.99),
            OrderItem(order_id=3, product_id=5, quantity=1, unit_price=49.99)
        ]
        session.add_all(order_items)

        # Sample Inventory
        inventory = [
            Inventory(product_id=1, quantity=10, last_updated=datetime.date.today()),
            Inventory(product_id=2, quantity=15, last_updated=datetime.date.today()),
            Inventory(product_id=3, quantity=20, last_updated=datetime.date.today()),
            Inventory(product_id=4, quantity=50, last_updated=datetime.date.today()),
            Inventory(product_id=5, quantity=30, last_updated=datetime.date.today())
        ]
        session.add_all(inventory)

        session.commit()
        print("Sample data added successfully!")

    session.close()
    print("Database initialization complete!")

if __name__ == '__main__':
    init_db()