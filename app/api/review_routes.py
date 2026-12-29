from flask import Blueprint, request, jsonify
from app.models import Anime, Review, db
from app.forms import ReviewForm, UpdateReviewForm
from flask_login import login_required, current_user
from app.anilist import AniListError
from app.anime_store import save_anime
from app.api.anime_routes import anime_error

review_routes = Blueprint('review', __name__)

def validation_errors_to_error_messages(validation_errors):
    """
    Simple function that turns the WTForms validation errors into a simple list
    """
    errorMessages = []
    for field in validation_errors:
        for error in validation_errors[field]:
            errorMessages.append(error)
    return errorMessages

# Find all reviews of an anime based on animeId
@review_routes.route('/anime/<int:animeId>')
def anime_reviews(animeId):
    reviews = Review.query.filter_by(animeId=animeId).all();
    return {'reviews': [review.to_dict() for review in reviews]}



# Delete review based on review's ID
@review_routes.route('<int:reviewId>/anime/<int:animeId>', methods=["DELETE"])
@login_required
def anime_review(reviewId, animeId):
    review = Review.query.filter_by(id=reviewId).first()
    if not review:
        return {"errors": ["Review not found."]}, 404
    if review.userId != current_user.id:
        return {"errors": ["You can only delete your own reviews."]}, 403

    db.session.delete(review);
    db.session.commit();
    return {}


# Create a review    
@review_routes.route('/anime/<int:animeId>', methods=["POST"])
@login_required
def create_review(animeId):
    form = ReviewForm()
    form["csrf_token"].data = request.cookies["csrf_token"]
    if form.validate_on_submit():
        try:
            save_anime(animeId)
        except AniListError as error:
            return anime_error(error)
        review = Review(userId=current_user.id, animeId=animeId, content=form.data["content"], rating=form.data["rating"])
        db.session.add(review)
        db.session.commit()
        return {"review": review.to_dict()}
    return {"errors": validation_errors_to_error_messages(form.errors)}, 401

# Update a review
@review_routes.route('<int:reviewId>/anime/<int:animeId>', methods=["PATCH"])
@login_required
def update_review(reviewId, animeId):
    review = Review.query.filter_by(id=reviewId).first()
    if not review:
        return {"errors": ["Review not found."]}, 404
    if review.userId != current_user.id:
        return {"errors": ["You can only edit your own reviews."]}, 403

    form = UpdateReviewForm()
    form["csrf_token"].data = request.cookies["csrf_token"]
    if form.validate_on_submit():
        review.content = form.data["content"]
        review.rating = form.data["rating"]

        db.session.commit()

        return {'review': review.to_dict()}
    return {"errors": validation_errors_to_error_messages(form.errors)}, 401


# @review_routes.route('<int:reviewId>/anime/<int:animeId>/', methods=["PUT"])
# def anime_review(reviewId, animeId):
#     review = Review.query.filter_by(id=reviewId).first();



