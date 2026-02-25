from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import json

db = SQLAlchemy()

class User(db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    balance = db.Column(db.Numeric(15, 2), default=10000.00)  # 初始资金1万
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    portfolios = db.relationship('Portfolio', backref='user', lazy=True)
    transactions = db.relationship('Transaction', backref='user', lazy=True)
    
    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'balance': float(self.balance),
            'created_at': self.created_at.isoformat()
        }

class Stock(db.Model):
    __tablename__ = 'stocks'
    
    id = db.Column(db.Integer, primary_key=True)
    symbol = db.Column(db.String(10), unique=True, nullable=False)
    name = db.Column(db.String(100), nullable=False)
    current_price = db.Column(db.Numeric(10, 2), nullable=False)
    price_change = db.Column(db.Numeric(10, 2), default=0)
    price_change_percent = db.Column(db.Numeric(5, 2), default=0)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'symbol': self.symbol,
            'name': self.name,
            'current_price': float(self.current_price),
            'price_change': float(self.price_change),
            'price_change_percent': float(self.price_change_percent),
            'updated_at': self.updated_at.isoformat()
        }

class Portfolio(db.Model):
    __tablename__ = 'portfolios'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    stock_id = db.Column(db.Integer, db.ForeignKey('stocks.id'), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    avg_cost = db.Column(db.Numeric(10, 2), nullable=False)
    
    stock = db.relationship('Stock')
    
    def to_dict(self):
        current_value = float(self.quantity) * float(self.stock.current_price)
        cost_basis = float(self.quantity) * float(self.avg_cost)
        profit_loss = current_value - cost_basis
        
        return {
            'id': self.id,
            'stock': self.stock.to_dict(),
            'quantity': self.quantity,
            'avg_cost': float(self.avg_cost),
            'current_value': round(current_value, 2),
            'profit_loss': round(profit_loss, 2),
            'profit_loss_percent': round((profit_loss / cost_basis) * 100, 2) if cost_basis > 0 else 0
        }

class Transaction(db.Model):
    __tablename__ = 'transactions'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    stock_id = db.Column(db.Integer, db.ForeignKey('stocks.id'), nullable=False)
    type = db.Column(db.Enum('BUY', 'SELL'), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    price = db.Column(db.Numeric(10, 2), nullable=False)
    total_amount = db.Column(db.Numeric(15, 2), nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    
    stock = db.relationship('Stock')
    
    def to_dict(self):
        return {
            'id': self.id,
            'type': self.type,
            'stock': self.stock.to_dict(),
            'quantity': self.quantity,
            'price': float(self.price),
            'total_amount': float(self.total_amount),
            'timestamp': self.timestamp.isoformat()
        }