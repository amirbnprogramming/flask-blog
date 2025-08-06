import os

class Config:
    
     SECRET_KEY   = b'custom long string'
     SQLALCHEMY_DATABASE_URI   = 'sqlite:///' + os.path.join(os.path.abspath(os.path.dirname(__file__)), 'website.db')
     SQLALCHEMY_TRACK_MODIFICATIONS   = False
     MAIL_SERVER   = 'smtp.googlemail.com'
     MAIL_PORT   = 587
     MAIL_USE_TLS   = True
     MAIL_USERNAME   = ''
     MAIL_PASSWORD   = ''
