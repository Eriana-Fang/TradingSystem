from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from .models import db, User, Stock, Portfolio, Transaction
from .auth import hash_password, verify_password, generate_token
from decimal import Decimal

api = Blueprint('api', __name__)

# ========== 认证路由 ==========

@api.route('/auth/register', methods=['POST'])
def register():
    data = request.get_json()
    
    if User.query.filter_by(username=data['username']).first():
        return jsonify({'error': '用户名已存在'}), 400
    
    if User.query.filter_by(email=data['email']).first():
        return jsonify({'error': '邮箱已注册'}), 400
    
    user = User(
        username=data['username'],
        email=data['email'],
        password_hash=hash_password(data['password'])
    )
    
    db.session.add(user)
    db.session.commit()
    
    return jsonify({'message': '注册成功', 'user': user.to_dict()}), 201

@api.route('/auth/login', methods=['POST'])
def login():
    data = request.get_json()
    user = User.query.filter_by(username=data['username']).first()
    
    if not user or not verify_password(user.password_hash, data['password']):
        return jsonify({'error': '用户名或密码错误'}), 401
    
    token = generate_token(user.id)
    return jsonify({
        'token': token,
        'user': user.to_dict()
    })

@api.route('/auth/me', methods=['GET'])
@jwt_required()
def get_current_user():
    user_id = get_jwt_identity()
    user = User.query.get_or_404(user_id)
    return jsonify(user.to_dict())

# ========== 股票路由 ==========

@api.route('/stocks', methods=['GET'])
@jwt_required()
def get_stocks():
    stocks = Stock.query.all()
    return jsonify([s.to_dict() for s in stocks])

@api.route('/stocks/<int:stock_id>', methods=['GET'])
@jwt_required()
def get_stock(stock_id):
    stock = Stock.query.get_or_404(stock_id)
    return jsonify(stock.to_dict())

# ========== 交易路由 ==========

@api.route('/trade/buy', methods=['POST'])
@jwt_required()
def buy_stock():
    user_id = get_jwt_identity()
    data = request.get_json()
    
    stock = Stock.query.get_or_404(data['stock_id'])
    quantity = int(data['quantity'])
    
    if quantity <= 0:
        return jsonify({'error': '数量必须大于0'}), 400
    
    total_cost = Decimal(str(stock.current_price)) * quantity
    user = User.query.get(user_id)
    
    if Decimal(user.balance) < total_cost:
        return jsonify({'error': '余额不足'}), 400
    
    # 更新余额
    user.balance = Decimal(user.balance) - total_cost
    
    # 更新或创建持仓
    portfolio = Portfolio.query.filter_by(user_id=user_id, stock_id=stock.id).first()
    if portfolio:
        # 计算新的平均成本
        old_cost = Decimal(portfolio.avg_cost) * portfolio.quantity
        new_cost = total_cost
        total_quantity = portfolio.quantity + quantity
        portfolio.avg_cost = (old_cost + new_cost) / total_quantity
        portfolio.quantity = total_quantity
    else:
        portfolio = Portfolio(
            user_id=user_id,
            stock_id=stock.id,
            quantity=quantity,
            avg_cost=stock.current_price
        )
        db.session.add(portfolio)
    
    # 创建交易记录
    transaction = Transaction(
        user_id=user_id,
        stock_id=stock.id,
        type='BUY',
        quantity=quantity,
        price=stock.current_price,
        total_amount=total_cost
    )
    db.session.add(transaction)
    db.session.commit()
    
    return jsonify({
        'message': '买入成功',
        'transaction': transaction.to_dict(),
        'balance': float(user.balance)
    })

@api.route('/trade/sell', methods=['POST'])
@jwt_required()
def sell_stock():
    user_id = get_jwt_identity()
    data = request.get_json()
    
    stock = Stock.query.get_or_404(data['stock_id'])
    quantity = int(data['quantity'])
    
    if quantity <= 0:
        return jsonify({'error': '数量必须大于0'}), 400
    
    portfolio = Portfolio.query.filter_by(user_id=user_id, stock_id=stock.id).first()
    
    if not portfolio or portfolio.quantity < quantity:
        return jsonify({'error': '持仓不足'}), 400
    
    total_amount = Decimal(str(stock.current_price)) * quantity
    user = User.query.get(user_id)
    
    # 更新余额
    user.balance = Decimal(user.balance) + total_amount
    
    # 更新持仓
    portfolio.quantity -= quantity
    if portfolio.quantity == 0:
        db.session.delete(portfolio)
    
    # 创建交易记录
    transaction = Transaction(
        user_id=user_id,
        stock_id=stock.id,
        type='SELL',
        quantity=quantity,
        price=stock.current_price,
        total_amount=total_amount
    )
    db.session.add(transaction)
    db.session.commit()
    
    return jsonify({
        'message': '卖出成功',
        'transaction': transaction.to_dict(),
        'balance': float(user.balance)
    })

# ========== 投资组合路由 ==========

@api.route('/portfolio', methods=['GET'])
@jwt_required()
def get_portfolio():
    user_id = get_jwt_identity()
    portfolios = Portfolio.query.filter_by(user_id=user_id).all()
    user = User.query.get(user_id)
    
    total_value = sum(p.to_dict()['current_value'] for p in portfolios)
    
    return jsonify({
        'balance': float(user.balance),
        'positions': [p.to_dict() for p in portfolios],
        'total_value': round(total_value, 2),
        'total_assets': round(total_value + float(user.balance), 2)
    })

@api.route('/transactions', methods=['GET'])
@jwt_required()
def get_transactions():
    user_id = get_jwt_identity()
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    transactions = Transaction.query.filter_by(user_id=user_id)\
        .order_by(Transaction.timestamp.desc())\
        .paginate(page=page, per_page=per_page)
    
    return jsonify({
        'items': [t.to_dict() for t in transactions.items],
        'total': transactions.total,
        'pages': transactions.pages,
        'current_page': page
    })