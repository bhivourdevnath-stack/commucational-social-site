from flask import render_template
from flask_mail import Message
from app import app, mail  
from threading import Thread


def send_password_reset_email(user):
    if not app.config.get('MAIL_PASSWORD'):
        app.logger.error(
            'Cannot send password reset email: MAIL_PASSWORD is not configured. '
            'Use a Gmail app password, not the normal account password.'
        )
        return
    token = user.get_reset_password_token()
    send_email('[Microblog] Reset Your Password',
               sender=app.config['MAIL_USERNAME'],
               recipients=[user.email],
               text_body=render_template('email/reset_password.txt', user=user, token=token),
               html_body=render_template('email/reset_password.html', user=user, token=token))

def send_async_email(app, msg):
    with app.app_context():
        try:
            mail.send(msg)
        except Exception:
            app.logger.exception(
                'Could not send password reset email through %s:%s',
                app.config['MAIL_SERVER'], app.config['MAIL_PORT']
            )


def send_email(subject, sender, recipients, text_body, html_body):
    msg = Message(subject, sender=sender, recipients=recipients)
    msg.body = text_body
    msg.html = html_body
    Thread(target=send_async_email, args=(app, msg)).start()


