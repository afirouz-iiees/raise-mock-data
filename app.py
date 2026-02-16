from flask import Flask, jsonify, abort
from flasgger import Swagger
from mockdata import get_all_items, get_item_by_id

app = Flask(__name__)
swagger = Swagger(app)

@app.route('/id', methods=['GET'])
def get_items():
    """
    Get all items
    ---
    responses:
      200:
        description: A list of items
        schema:
          type: array
          items:
            type: object
            properties:
              id:
                type: string
                description: The unique identifier of the item
              name:
                type: string
                description: The name of the item
              description:
                type: string
                description: The description of the item
    """
    items = get_all_items()
    return jsonify(items)

@app.route('/id/<string:item_id>', methods=['GET'])
def get_item(item_id):
    """
    Get a specific item by UUID
    ---
    parameters:
      - name: item_id
        in: path
        type: string
        required: true
        description: The UUID of the item
    responses:
      200:
        description: The item details
        schema:
          type: object
          properties:
            id:
              type: string
              description: The unique identifier of the item
            name:
              type: string
              description: The name of the item
            description:
              type: string
              description: The description of the item
      404:
        description: Item not found
    """
    item = get_item_by_id(item_id)
    if item is None:
        abort(404)
    return jsonify(item)

if __name__ == '__main__':
    app.run(debug=True, port=3000)
