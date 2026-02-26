from flask_socketio import join_room, leave_room
from flask_jwt_extended import decode_token
from . import socketio
from .models import User

@socketio.on('connect', namespace='/market')
def handle_connect():
    """客户端连接"""
    print('客户端已连接市场数据流')

@socketio.on('disconnect', namespace='/market')
def handle_disconnect():
    """客户端断开"""
    print('客户端已断开')

@socketio.on('authenticate', namespace='/market')
def handle_authenticate(data):
    """用户认证，加入个人房间接收订单通知"""
    try:
        token = data.get('token')
        if not token:
            return {'error': '缺少token'}
        
        # 验证token
        from flask_jwt_extended import decode_token
        decoded = decode_token(token)
        user_id = decoded['sub']
        
        # 加入个人房间
        room = f'user_{user_id}'
        join_room(room, namespace='/market')
        
        user = User.query.get(user_id)
        print(f'用户 {user.username} 已加入房间 {room}')
        
        return {'success': True, 'user': user.to_dict()}
        
    except Exception as e:
        return {'error': str(e)}

@socketio.on('subscribe_stocks', namespace='/market')
def handle_subscribe_stocks(data):
    """订阅特定股票的价格更新"""
    symbols = data.get('symbols', [])
    print(f'客户端订阅股票: {symbols}')
    # 可以在这里实现更精细的房间管理