from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_restful import Resource, Api, reqparse, fields, marshal_with, abort

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
db = SQLAlchemy(app)
api = Api(app)

class CardModel(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    card_name = db.Column(db.String(255), nullable=False)
    flavor_text = db.Column(db.String(255), nullable=False)

    def __repr__(self):
        return f"Card(name = {self.card_name}, flavor = {self.flavor_text})"

card_args = reqparse.RequestParser()
card_args.add_argument('card_name', type=str, required=True, help="Card name cannot be empty")
card_args.add_argument('flavor_text', type=str, required=True, help="Flavor text cannot be empty")

cardFields = {
    'id':fields.Integer,
    'card_name':fields.String,
    'flavor_text':fields.String
}

class Cards(Resource):
    @marshal_with(cardFields)
    def get(self):
        cards = CardModel.query.all()
        return cards
    
    @marshal_with(cardFields)
    def post(self):
        args = card_args.parse_args()
        card = CardModel(card_name=args["card_name"], flavor_text=args["flavor_text"])
        db.session.add(card)
        db.session.commit()
        cards = CardModel.query.all()
        return cards, 201
    
class Card(Resource):
    @marshal_with(cardFields)
    def get(self, id):
        card = CardModel.query.filter_by(id=id).first()
        if not card:
            abort(404, "Card not found")
        return card
    
    @marshal_with(cardFields)
    def patch(self, id):
        args = card_args.parse_args()
        card = CardModel.query.filter_by(id=id).first()
        if not card:
            abort(404, "Card not found")
        card.card_name = args["card_name"]
        card.flavor_text = args["flavor_text"]
        db.session.commit()
        return card
    
    @marshal_with(cardFields)
    def delete(self, id):
        card = CardModel.query.filter_by(id=id).first()
        if not card:
            abort(404, "Card not found")
        db.session.delete(card)
        db.session.commit()
        cards = CardModel.query.all()
        return cards, 200
    
api.add_resource(Cards, '/api/cards/')
api.add_resource(Card, '/api/cards/<int:id>')

@app.route('/')
def home():
    return '<h1>Card API made by Evan Daniel Simbajon</h1>'

if __name__ == '__main__':
    app.run(debug=True)