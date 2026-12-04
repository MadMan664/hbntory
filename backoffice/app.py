from flask import Flask     
from routes.stock import stock_bp

app = Flask(__name__)
app.register_blueprint(stock_bp)

@app.route("/")
def home():
    return "اهلا في المخزون"


if __name__ =="__main__":
    app.run(debug=True)

