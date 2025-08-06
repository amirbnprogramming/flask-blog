from flask import render_template, url_for, flash, redirect, request

from flaskBlog import  db, bcrypt
from flaskBlog.models import User,Post
from flaskBlog.users.forms import RegistrationForm, LoginForm, UpdateAccountForm, ResetPasswordForm, ResetPasswordRequestForm

from flask_login import login_user, logout_user, current_user, login_required
from flaskBlog.users.utils import save_picture, send_reset_email


from flask import Blueprint

users = Blueprint('users',__name__)

# User Auth Routes
@users.route("/sign-up", methods=['GET','POST'])
def sign_up():
    if current_user.is_authenticated:
        return redirect(url_for('main.home'))
    
    form = RegistrationForm()

    if form.validate_on_submit():
        
        # make password hashed
        hashed_password = bcrypt.generate_password_hash(form.password.data).decode('utf-8')
        
        user = User(username=form.username.data,email = form.email.data, password=hashed_password)
        db.session.add(user)
        db.session.commit()
        
        flash(f'Account created for {form.username.data}! You can log in now.', 'success')
        return redirect(url_for('users.sign_in'))
    
    return render_template('sign_up.html',title='Sign Up',form=form)



@users.route("/sign-in", methods=['GET','POST'])
def sign_in():
    if current_user.is_authenticated:
        return redirect(url_for('main.home'))
    
    
    form = LoginForm()
    
    if form.validate_on_submit():
        
        user = User.query.filter_by(email = form.email.data).first()
        
        if user and bcrypt.check_password_hash(user.password,form.password.data):
            login_user(user, remember=form.remember.data)
            next_page = request.args.get('next')
            return redirect(next_page) if next_page else redirect (url_for('main.home'))
        
        else:
             flash('Login Unsuccessful. Check the email and password.', 'danger')
        
    return render_template('sign_in.html',title='Sign In',form=form)



@users.route('/sign-out', methods=['GET'])
def sign_out():
    if current_user.is_authenticated:
        logout_user()    

    return redirect(url_for('users.sign_in'))



# Profile Routes
@users.route("/account", methods=['GET','POST'])
@login_required
def account():
    form = UpdateAccountForm()
      
    if form.validate_on_submit():
        
        if form.picture.data:
            picture_file = save_picture(form.picture.data)
            current_user.image_file = picture_file
        
        current_user.username = form.username.data
        current_user.email = form.email.data
        db.session.commit()
        flash('Account has been updated!','success')
        return redirect(url_for('users.account'))
    elif request.method == 'GET':
        form.username.data = current_user.username
        form.email.data = current_user.email
        
    image_file = url_for('static',filename='profile_pics/' + current_user.image_file)
    return render_template('account.html', title='Account', image_file=image_file, form=form)


@users.route("/personal-posts/<string:username>")
def personal_posts(username):
    user = User.query.filter_by(username=username).first_or_404()
    page = request.args.get('page', 1, type=int)
    posts = Post.query.filter_by(author=user).order_by(Post.created_at.desc()).paginate(page=page, per_page=4)
    return render_template('user_posts.html',title=user.username + ' Posts',posts=posts, selected_user=user)


@users.route("/reset-password", methods=['GET','POST'])
def reset_request():
    if current_user.is_authenticated:
        return redirect(url_for('main.home'))
    
    form = ResetPasswordRequestForm()
    
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        send_reset_email(user)
        flash('An email has been sent to you, check it to reset your password.','info')
        return redirect(url_for('users.sign_in'))

    return render_template('reset_password_request.html', title='Password Reset', form=form)



@users.route("/reset-password/<token>", methods=['GET','POST'])
def reset_token(token):
    if current_user.is_authenticated:
        return redirect(url_for('main.home'))    
    
    user = User.verify_reset_token(token)
    if user is None:
        flash('Invalid or Expired token.','warning')
        return redirect(url_for('users.reset_request'))
    
    form = ResetPasswordForm()
    if form.validate_on_submit():
        hashed_password = bcrypt.generate_password_hash(form.password.data).decode('utf-8')
        user.password = hashed_password
        db.session.commit()
        
        flash(f'Password has been changed.', 'success')
        return redirect(url_for('users.sign_in'))
    
    return render_template('new_password.html', title='New Password', form=form)
