from flask import render_template, request
from flaskBlog.models import Post
from flaskBlog import db


from flask import Blueprint

main = Blueprint('main',__name__)

# Main Routes
@main.route("/")
@main.route("/home")
def home():
    db.drop_all()
    db.session.commit()
    page = request.args.get('page', 1, type=int)
    try:
        posts = Post.query.order_by(Post.created_at.desc()).paginate(page=page, per_page=4)
    except:
        posts = []
    return render_template('home.html',title='Home',posts=posts)

@main.route("/about")
def about_us():
    return render_template('about.html',title='About Us')


