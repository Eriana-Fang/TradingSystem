from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager
from flask_cors import CORS
from flask_socketio import SocketIO
from .config import Config

jwt = JWTManager()
db = SQLAlchemy()
socketio = SocketIO(cors_allowed_origins="*", async_mode='eventlet')

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    
    # 启用CORS
    CORS(app, resources={
        r"/api/*": {
            "origins": ["http://localhost:5173", "http://127.0.0.1:5173"],
            "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
            "allow_headers": ["Authorization", "Content-Type"]
        }
    })
    
    # 初始化扩展
    db.init_app(app)
    jwt.init_app(app)
    socketio.init_app(app)
    
    # 注册蓝图
    from .routes import api
    app.register_blueprint(api, url_prefix='/api')
    
    # WebSocket 事件
    from . import socket_events
    
    with app.app_context():
        db.create_all()
        # 初始化股票数据
        from .models import Stock
        if not Stock.query.first():
            init_stocks()
        
        # 启动价格引擎
        from .price_service import price_engine
        price_engine.start()
    
    return app

# 原有 init_stocks 函数保持不变...

def init_stocks():
    from .models import Stock, db
    stocks = [
        Stock(symbol='AAPL', name='Apple Inc.', current_price=175.50),
        Stock(symbol='GOOGL', name='Alphabet Inc.', current_price=142.30),
        Stock(symbol='MSFT', name='Microsoft Corp.', current_price=380.25),
        Stock(symbol='AMZN', name='Amazon.com Inc.', current_price=178.90),
        Stock(symbol='TSLA', name='Tesla Inc.', current_price=245.60),
        Stock(symbol='NVDA', name='NVIDIA Corp.', current_price=495.80),
        Stock(symbol='META', name='Meta Platforms', current_price=505.20),
        Stock(symbol='BABA', name='Alibaba Group', current_price=85.40),
    ]
    for stock in stocks:
        db.session.add(stock)
    db.session.commit()