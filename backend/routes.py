from . import app
import os
import json
from flask import jsonify, request, make_response, abort, url_for  # noqa; F401

SITE_ROOT = os.path.realpath(os.path.dirname(__file__))
json_url = os.path.join(SITE_ROOT, "data", "pictures.json")
data: list = json.load(open(json_url))

######################################################################
# RETURN HEALTH OF THE APP
######################################################################

@app.route("/health")
def health():
    return jsonify(dict(status="OK")), 200

######################################################################
# COUNT THE NUMBER OF PICTURES
######################################################################

@app.route("/count")
def count():
    """return length of data"""
    if data:
        return jsonify(length=len(data)), 200

    return {"message": "Internal server error"}, 500

######################################################################
# GET ALL PICTURES
######################################################################

@app.route('/picture', methods=['GET'])
def get_pictures():
    """GET /picture - Return all pictures"""
    return jsonify(data)

######################################################################
# GET A PICTURE
######################################################################

@app.route('/picture/<int:id>', methods=['GET'])
def get_picture_by_id(id):
    """GET /picture/<id> - Return specific picture by ID"""
    picture = next((item for item in data if item['id'] == id), None)
    
    if picture:
        return jsonify(picture)
    else:
        return jsonify({"message": "picture not found"}), 404

######################################################################
# CREATE A PICTURE
######################################################################

@app.route('/picture', methods=['POST'])
def create_picture():
    """POST /picture - Create a new picture"""
    picture_data = request.get_json()
    
    # Check if all required fields are present
    if not picture_data or 'id' not in picture_data:
        return jsonify({"error": "Missing required fields"}), 400
    
    # Check if picture with same ID already exists
    existing_picture = next((item for item in data if item['id'] == picture_data['id']), None)
    if existing_picture:
        return jsonify({"Message": f"picture with id {picture_data['id']} already present"}), 302
    
    # Add the new picture to data list
    data.append(picture_data)
    
    # Return the created picture with 201 status
    return jsonify(picture_data), 201

######################################################################
# UPDATE A PICTURE
######################################################################

@app.route('/picture/<int:id>', methods=['PUT'])
def update_picture(id):
    """PUT /picture/<id> - Update an existing picture"""
    picture_data = request.get_json()
    
    if not picture_data:
        return jsonify({"error": "No data provided"}), 400
    
    # Find the picture with the given ID
    picture_index = None
    for i, item in enumerate(data):
        if item['id'] == id:
            picture_index = i
            break
    
    if picture_index is None:
        return jsonify({"message": "picture not found"}), 404
    
    # Update the picture with new data
    # Keep the original ID and update other fields
    updated_picture = data[picture_index].copy()
    updated_picture.update(picture_data)
    updated_picture['id'] = id  # Ensure ID doesn't change
    
    data[picture_index] = updated_picture
    
    return jsonify(updated_picture), 200

######################################################################
# DELETE A PICTURE
######################################################################

@app.route("/picture/<int:id>", methods=["DELETE"])
def delete_picture(id):
    """DELETE /picture/<id> - Delete a picture by ID"""
    global data  # Ensure we're modifying the global data list
    
    # Find the picture with the given ID
    picture_index = None
    for i, item in enumerate(data):
        if item['id'] == id:
            picture_index = i
            break
    
    if picture_index is None:
        return jsonify({"message": "picture not found"}), 404
    
    # Remove the picture from the data list
    data.pop(picture_index)
    
    # Return empty body with 204 status - IMPORTANT: No jsonify, just empty string
    return "", 204