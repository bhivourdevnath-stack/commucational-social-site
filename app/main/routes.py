from datetime import datetime, timezone
import os
from uuid import uuid4
import sqlalchemy as sa
from flask import abort, current_app, flash, g, redirect, render_template, request, url_for
from flask_babel import get_locale
from flask_login import current_user, login_required, login_user, logout_user
from langdetect import detect, LangDetectException
from werkzeug.datastructures import FileStorage
from app import db
from app.models import Message, Notification, Post, User
from app.main import bp
from app.main.forms import EditProfileForm, EmptyForm, MessageForm, PostForm, SearchForm
from app.translate import translate


IMAGE_EXTENSIONS = {'.gif', '.jpeg', '.jpg', '.png', '.webp'}
VIDEO_EXTENSIONS = {'.mov', '.mp4', '.webm'}
MAX_IMAGE_SIZE = 10_000_000
MAX_VIDEO_SIZE = 30_000_000


def save_post_media(upload):
    if not upload or not upload.filename:
        return None, None

    extension = os.path.splitext(upload.filename)[1].lower()
    if extension in IMAGE_EXTENSIONS:
        media_type = 'image'
        max_size = MAX_IMAGE_SIZE
    elif extension in VIDEO_EXTENSIONS:
        media_type = 'video'
        max_size = MAX_VIDEO_SIZE
    else:
        raise ValueError('Choose a JPG, PNG, GIF, or WebP image, or an MP4, WebM, or MOV video.')

    upload.stream.seek(0, os.SEEK_END)
    size = upload.stream.tell()
    upload.stream.seek(0)
    if size > max_size:
        if media_type == 'video':
            raise ValueError('Videos must be 30 MB or smaller.')
        raise ValueError('Images must be 10 MB or smaller.')

    filename = f'{uuid4().hex}{extension}'
    os.makedirs(current_app.config['UPLOAD_FOLDER'], exist_ok=True)
    upload.save(os.path.join(current_app.config['UPLOAD_FOLDER'], filename))
    return f'uploads/{filename}', media_type


def delete_post_media(media_path):
    if not media_path:
        return
    media_file = os.path.join(current_app.static_folder, media_path)
    if os.path.isfile(media_file):
        os.remove(media_file)


def _publish_post(form, feed_endpoint):
    try:
        media_path, media_type = save_post_media(request.files.get('media'))
    except ValueError as error:
        flash(str(error))
        return redirect(url_for(feed_endpoint))
    try:
        language = detect(f'{form.title.data} {form.post.data}')
    except LangDetectException:
        language = None
    post = Post(title=form.title.data, body=form.post.data, author=current_user,
                language=language, media_path=media_path, media_type=media_type)
    db.session.add(post)
    db.session.commit()
    flash('Your post is now live!')
    return redirect(url_for(feed_endpoint))


@bp.route('/', methods=['GET', 'POST'])
@bp.route('/index', methods=['GET', 'POST'])
@bp.route('/following', methods=['GET', 'POST'], endpoint='following')
@login_required
def index():
    feed_endpoint = 'main.following' if request.endpoint == 'main.following' else 'main.index'
    form = PostForm()
    if form.validate_on_submit():
        return _publish_post(form, feed_endpoint)
    page = request.args.get('page', 1, type=int)
    query = current_user.following_posts()
    posts = db.paginate(query, page=page, per_page=current_app.config['POSTS_PER_PAGE'], error_out=False)
    next_url = url_for(feed_endpoint, page=posts.next_num) if posts.has_next else None
    prev_url = url_for(feed_endpoint, page=posts.prev_num) if posts.has_prev else None
    following_feed = feed_endpoint == 'main.following'
    return render_template(
        'index.html', title='Following' if following_feed else 'Home',
        user=current_user, form=form, form_action=url_for(feed_endpoint),
        posts=posts.items, next_url=next_url, prev_url=prev_url,
    )


@bp.route('/post/<int:post_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_post(post_id):
    post = db.get_or_404(Post, post_id)
    if post.user_id != current_user.id:
        abort(403)

    form = PostForm()
    if request.method == 'GET':
        form.title.data = post.title or ''
        form.post.data = post.body

    if form.validate_on_submit():
        uploaded_media = request.files.get('media')
        try:
            if uploaded_media and uploaded_media.filename:
                media_path, media_type = save_post_media(uploaded_media)
            elif request.form.get('remove_media'):
                media_path, media_type = None, None
            else:
                media_path, media_type = post.media_path, post.media_type
        except ValueError as error:
            flash(str(error))
            return redirect(url_for('main.edit_post', post_id=post.id))

        old_media_path = post.media_path
        post.title = form.title.data
        post.body = form.post.data
        post.media_path = media_path
        post.media_type = media_type
        try:
            post.language = detect(f'{form.title.data} {form.post.data}')
        except LangDetectException:
            post.language = None
        db.session.commit()
        if old_media_path != media_path:
            delete_post_media(old_media_path)
        flash('Your post has been updated.')
        return redirect(url_for('main.user', username=current_user.username))

    return render_template(
        'post_editor.html', title='Edit post', form=form, post=post,
        form_action=url_for('main.edit_post', post_id=post.id),
        submit_label='Save changes',
    )


@bp.app_errorhandler(413)
def request_entity_too_large(error):
    flash('The uploaded file is too large. Videos must be 30 MB or smaller.')
    return redirect(url_for('main.index'))



@bp.before_app_request
def before_request():
    if current_user.is_authenticated:
        current_user.last_seen = datetime.now(timezone.utc)
        db.session.commit()
        g.search_form = SearchForm()
    g.locale = str(get_locale())



@bp.route('/edit_profile', methods=['GET', 'POST'])
@login_required
def edit_profile():
    form = EditProfileForm(current_user.username)
    if form.validate_on_submit():
        current_user.username = form.username.data
        current_user.about_me = form.about_me.data
        db.session.commit()
        flash('Your changes have been saved.')
        return redirect(url_for('main.edit_profile'))
    elif request.method == 'GET':
        form.username.data = current_user.username
        form.about_me.data = current_user.about_me
    return render_template('edit_profile.html', title='Edit Profile', form=form)





@bp.route('/user/<username>', methods=['GET', 'POST'])
@login_required
def user(username):
    user = db.first_or_404(sa.select(User).where(User.username == username))
    page = request.args.get('page', 1, type=int)
    query = sa.select(Post).where(Post.user_id == user.id).order_by(Post.timestamp.desc())
    posts = db.paginate(query, page=page, per_page=current_app.config['POSTS_PER_PAGE'], error_out=False)
    next_url = url_for('main.user', username=user.username, page=posts.next_num) if posts.has_next else None
    prev_url = url_for('main.user', username=user.username, page=posts.prev_num) if posts.has_prev else None
    form = EmptyForm()
    return render_template('user.html', user=user, posts=posts.items, next_url=next_url, prev_url=prev_url, form=form)


@bp.route('/user/<username>/popup')
@login_required
def user_popup(username):
    user = db.first_or_404(sa.select(User).where(User.username == username))
    return render_template('user_popup.html', user=user, form=EmptyForm())


@bp.route('/send_message/<recipient>', methods=['GET', 'POST'])
@login_required
def send_message(recipient):
    user = db.first_or_404(sa.select(User).where(User.username == recipient))
    form = MessageForm()
    if form.validate_on_submit():
        message = Message(author=current_user, recipient=user,
                          body=form.message.data)
        db.session.add(message)
        user.add_notification('unread_message_count', user.unread_message_count())
        db.session.commit()
        flash(_('Your message has been sent.'))
        return redirect(url_for('main.user', username=recipient))
    return render_template('send_message.html', title=_('Send Message'),
                           form=form, recipient=recipient)


@bp.route('/messages')
@login_required
def messages():
    current_user.last_message_read_time = datetime.now(timezone.utc)
    current_user.add_notification('unread_message_count', 0)
    db.session.commit()
    conversations = db.session.scalars(
        sa.select(User).where(User.id.in_(sa.select(Message.sender_id).where(
            Message.recipient_id == current_user.id).union(
            sa.select(Message.recipient_id).where(
                Message.sender_id == current_user.id))))
    ).all()
    return render_template('messages.html', conversations=conversations)


@bp.route('/messages/<username>', methods=['GET', 'POST'])
@login_required
def conversation(username):
    recipient = db.first_or_404(sa.select(User).where(User.username == username))
    form = MessageForm()
    if form.validate_on_submit():
        message = Message(author=current_user, recipient=recipient,
                          body=form.message.data)
        db.session.add(message)
        recipient.add_notification('unread_message_count', recipient.unread_message_count() + 1)
        db.session.commit()
        return redirect(url_for('main.conversation', username=username))
    query = sa.select(Message).where(sa.or_(
        sa.and_(Message.sender_id == current_user.id, Message.recipient_id == recipient.id),
        sa.and_(Message.sender_id == recipient.id, Message.recipient_id == current_user.id)
    )).order_by(Message.timestamp.asc())
    conversation_messages = db.session.scalars(query).all()
    current_user.last_message_read_time = datetime.now(timezone.utc)
    current_user.add_notification('unread_message_count', 0)
    db.session.commit()
    return render_template('conversation.html', recipient=recipient,
                           messages=conversation_messages, form=form)


@bp.route('/notifications')
@login_required
def notifications():
    since = request.args.get('since', 0.0, type=float)
    query = current_user.notifications.select().where(
        Notification.timestamp > since).order_by(Notification.timestamp.asc())
    items = db.session.scalars(query)
    return [{'name': item.name, 'data': item.get_data(),
             'timestamp': item.timestamp} for item in items]


@bp.route('/export_posts')
@login_required
def export_posts():
    if current_user.get_task_in_progress('export_posts'):
        flash(_('An export task is currently in progress'))
    else:
        current_user.launch_task('export_posts', _('Exporting posts...'))
        db.session.commit()
    return redirect(url_for('main.user', username=current_user.username))



@bp.route('/unfollow/<username>', methods=['POST'])
@login_required
def unfollow(username):
    form = EmptyForm()
    if form.validate_on_submit():
        user = db.session.scalar(
            sa.select(User).where(User.username == username)
        )
        if user is None:
            flash(f'User {username} not found.')
            return redirect(url_for('main.index'))
        if user == current_user:
            flash('You cannot unfollow youself!')
            return redirect(url_for('main.user', username=username))
        current_user.unfollow(user)
        db.session.commit()
        flash(f"You are not following {username}.")
        return redirect(url_for('main.user', username=username))
    else:
        return redirect(url_for('main.index'))



@bp.route('/follow/<username>', methods=['POST'])
@login_required
def follow(username):
    form = EmptyForm()
    if form.validate_on_submit():
        user = db.session.scalar(
            sa.select(User).where(User.username == username)
        )
        if user is None:
            flash(f'User {username} not found.')
            return redirect(url_for('main.index'))
        if user == current_user:
            flash('You cannot follow yourself!')
            return redirect(url_for('main.user', username=username))
        current_user.follow(user)
        db.session.commit()
        flash(f'You are following {username}!')
        return redirect(url_for('main.user', username=username))
    else:
        return redirect(url_for('main.index'))




@bp.route('/explore', methods=['GET', 'POST'])
@login_required
def explore():
    form = PostForm()
    if form.validate_on_submit():
        return _publish_post(form, 'main.explore')
    page = request.args.get('page', 1, type=int)
    query = sa.select(Post).order_by(Post.timestamp.desc())
    posts = db.paginate(query, page=page, per_page=current_app.config['POSTS_PER_PAGE'], error_out=False)
    next_url = url_for('main.explore', page=posts.next_num) if posts.has_next else None
    prev_url = url_for('main.explore', page=posts.prev_num) if posts.has_prev else None
    return render_template(
        'index.html', title='Explore', user=current_user, form=form,
        form_action=url_for('main.explore'), posts=posts.items,
        next_url=next_url, prev_url=prev_url,
    )


@bp.route('/search')
@login_required
def search():
    if not g.search_form.validate():
        return redirect(url_for('main.explore'))
    page = request.args.get('page', 1, type=int)
    posts, total = Post.search(
        g.search_form.q.data, page, current_app.config['POSTS_PER_PAGE'])
    per_page = current_app.config['POSTS_PER_PAGE']
    next_url = url_for('main.search', q=g.search_form.q.data, page=page + 1) \
        if total > page * per_page else None
    prev_url = url_for('main.search', q=g.search_form.q.data, page=page - 1) \
        if page > 1 else None
    return render_template('search.html', title='Search', posts=posts,
                           next_url=next_url, prev_url=prev_url)



@bp.route('/translate', methods=['POST'])
@login_required
def translate_post():
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not isinstance(data.get('post_id'), int):
        return {'error': 'A valid post_id is required.'}, 400

    post = db.session.get(Post, data['post_id'])
    if post is None or not post.language:
        return {'error': 'This post cannot be translated.'}, 404

    source_language = post.language.split('-')[0].lower()
    dest_language = (getattr(g, 'locale', None) or 'en').split('-')[0].lower()
    if source_language == dest_language:
        return {'text': post.body}

    try:
        return {'text': translate(post.body, source_language, dest_language)}
    except RuntimeError as error:
        return {'error': str(error)}, 502


