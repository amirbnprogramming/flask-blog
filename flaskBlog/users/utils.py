from PIL import Image
from flask import url_for
from flask_mail import Message
from flaskBlog import  mail
import os, secrets
from flask import current_app


def save_picture(form_picture):
    random_hex = secrets.token_bytes(8).hex()
    _, f_ext = os.path.splitext(form_picture.filename)
        
    picture_fn = random_hex + f_ext
    picture_path = os.path.join(current_app.root_path, 'static/profile_pics', picture_fn)
    
    # Resize Image 
    output_size = (125,125)
    i = Image.open(form_picture)
    i.thumbnail(output_size)
    i.save(picture_path)

    return picture_fn



def send_reset_email(user):
    token = user.get_reset_token()
    msg = Message(
            subject='Password Reset Request',
            sender='amirbn.programming@gmail.com',
            recipients=[user.email]
    )
    
    print(token)
    msg.body = f'''To reset your password, click the following link:
    {url_for('users.reset_token', token=token, _external=True)}
    If you did not make this request, please ignore this email.
    '''
    
    try:
        mail.send(msg)  # اصلاح: استفاده از mail.send به جای msg.send
        print(f"Email sent successfully to {user.email}!")
    except Exception as e:
        print(f"Error sending email: {e}")