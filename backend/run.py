from app import create_app, db
from app.models import User, Stock, Portfolio, Transaction

app = create_app()

@app.shell_context_processor
def make_shell_context():
    return {
        'db': db,
        'User': User,
        'Stock': Stock,
        'Portfolio': Portfolio,
        'Transaction': Transaction
    }

if __name__ == '__main__':
    app.run(debug=True, port=5111)