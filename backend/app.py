"""VAANI API and local application. The public portfolio is static-only."""
from datetime import date, datetime
from functools import wraps
from pathlib import Path
import hmac
import secrets
import os

from flask import Flask, Blueprint, request, jsonify, session, send_from_directory, render_template, redirect
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from werkzeug.security import generate_password_hash, check_password_hash
from config import Config
from extensions import db
from models.database_models import SignDictionary, NGO, Event, NGORequest, NGOAccount
from utils.email_sender import send_approval_email, send_rejection_email

api = Blueprint('vaani', __name__)
limiter = Limiter(key_func=get_remote_address, default_limits=['200 per minute'])
PUBLIC = Path(__file__).resolve().parents[1] / 'public'


def create_app(overrides=None):
    app = Flask(__name__)
    app.config.from_object(Config)
    if overrides:
        app.config.update(overrides)
    if os.getenv('FLASK_ENV') == 'production' and len(os.getenv('SECRET_KEY', '')) < 32:
        raise RuntimeError('Production requires a private SECRET_KEY of at least 32 characters')
    Path(app.instance_path).mkdir(parents=True, exist_ok=True)
    (Path(__file__).parent / 'instance').mkdir(exist_ok=True)
    db.init_app(app)
    limiter.init_app(app)
    app.register_blueprint(api)
    with app.app_context():
        db.create_all()

    @app.after_request
    def headers(response):
        response.headers['X-Content-Type-Options'] = 'nosniff'
        response.headers['Referrer-Policy'] = 'strict-origin-when-cross-origin'
        response.headers['X-Frame-Options'] = 'DENY'
        if request.path.startswith('/api/'):
            response.headers['Cache-Control'] = 'no-store'
        return response

    @app.errorhandler(500)
    def server_error(error):
        db.session.rollback()
        return jsonify(error='An internal error occurred'), 500

    return app


def payload():
    data = request.get_json(silent=True)
    return data if isinstance(data, dict) else {}


def text(data, key, max_length=500):
    value = data.get(key)
    return value.strip() if isinstance(value, str) and len(value) <= max_length else ''


def protected(role):
    def decorate(fn):
        @wraps(fn)
        def wrapped(*args, **kwargs):
            if session.get('role') != role:
                return jsonify(error='Authentication required'), 401
            if request.method != 'GET':
                token = request.headers.get('X-CSRF-Token', '')
                if not token or not hmac.compare_digest(token, session.get('csrf', '')):
                    return jsonify(error='Invalid CSRF token'), 403
            return fn(*args, **kwargs)
        return wrapped
    return decorate


def begin_session(role, **values):
    session.clear()
    session.permanent = True
    session.update(role=role, csrf=secrets.token_urlsafe(32), **values)
    return session['csrf']


@api.get('/')
@api.get('/index.html')
def home():
    return send_from_directory(PUBLIC, 'index.html')


@api.get('/assets/<path:filename>')
def assets(filename):
    return send_from_directory(PUBLIC / 'assets', filename)


@api.get('/style.css')
@api.get('/app.js')
@api.get('/model.mjs')
def static_app():
    return send_from_directory(PUBLIC, request.path.lstrip('/'))


@api.get('/login.html')
@api.get('/admin')
def account_page():
    return render_template('account.html')


@api.get('/local')
@api.get('/dictionary.html')
@api.get('/events.html')
@api.get('/ngo-partners.html')
@api.get('/contact.html')
def local_data():
    return render_template('local.html')


@api.get('/about.html')
@api.get('/loading.html')
def legacy_link():
    return redirect('/#project')


@api.get('/api/dictionary')
def dictionary():
    search = request.args.get('search', '').strip()[:100]
    # Escape SQL LIKE wildcards so user input remains a literal search.
    escaped = search.replace('\\', '\\\\').replace('%', '\\%').replace('_', '\\_')
    query = SignDictionary.query
    if search:
        query = query.filter(SignDictionary.word.ilike(f'%{escaped}%', escape='\\'))
    signs = query.order_by(SignDictionary.word, SignDictionary.sign_id).limit(100).all()
    if search:
        signs.sort(key=lambda s: s.word.casefold() != search.casefold())
    return jsonify([s.to_dict() for s in signs])


@api.get('/api/events')
def events():
    upcoming, past = [], []
    for event in Event.query.all():
        (upcoming if event.event_date >= date.today() else past).append(event.to_dict())
    return jsonify(upcoming=sorted(upcoming, key=lambda e: e['event_date']), past=sorted(past, key=lambda e: e['event_date'], reverse=True))


@api.post('/api/ngo/post-event')
@protected('ngo')
def post_event():
    account = db.session.get(NGOAccount, session.get('account_id'))
    ngo = NGO.query.filter_by(email=account.email, is_active=True).first() if account and account.is_active else None
    if not ngo:
        return jsonify(error='Active NGO account required'), 403
    data = payload()
    # The browser never gets to choose another organization's identity.
    if 'ngo_id' in data and str(data['ngo_id']) != str(ngo.ngo_id):
        return jsonify(error='NGO identity does not match session'), 403
    title, location = text(data, 'title', 200), text(data, 'location', 200)
    try:
        event_date = date.fromisoformat(text(data, 'event_date', 10))
    except ValueError:
        return jsonify(error='Use a valid YYYY-MM-DD event date'), 400
    if not title or not location:
        return jsonify(error='Title and location are required'), 400
    event = Event(ngo_id=ngo.ngo_id, title=title, location=location, event_date=event_date, description=text(data, 'description', 5000))
    db.session.add(event)
    db.session.commit()
    return jsonify(message='Event created', event_id=event.event_id), 201


@api.post('/api/ngo/partner')
@limiter.limit('5 per hour')
def partner():
    data = payload()
    limits = dict(org_name=200, contact_person=100, email=120, phone=15, city=100, purpose=500, description=5000)
    values = {k: text(data, k, n) for k, n in limits.items()}
    if not all(values.values()) or '@' not in values['email']:
        return jsonify(error='Complete all fields with valid values'), 400
    values['email'] = values['email'].lower()
    db.session.add(NGORequest(**values, status='PENDING'))
    db.session.commit()
    return jsonify(success=True, message='Request submitted'), 201


@api.post('/api/admin/login')
@limiter.limit('5 per minute')
def admin_login():
    from flask import current_app
    configured = current_app.config.get('ADMIN_TOKEN', '')
    supplied = text(payload(), 'token', 512)
    if len(configured) < 32:
        return jsonify(error='Admin access is not configured'), 503
    if not supplied or not hmac.compare_digest(configured, supplied):
        return jsonify(error='Invalid credentials'), 401
    return jsonify(success=True, csrf_token=begin_session('admin'))


@api.get('/api/admin/ngo-requests')
@protected('admin')
def ngo_requests():
    return jsonify([r.to_dict() for r in NGORequest.query.order_by(NGORequest.submitted_at.desc()).limit(200)])


@api.post('/api/admin/ngo-request/action')
@protected('admin')
def request_action():
    data = payload()
    action = data.get('action')
    if action not in ('APPROVED', 'REJECTED') or type(data.get('request_id')) is not int:
        return jsonify(error='Valid request ID and action required'), 400
    item = db.session.get(NGORequest, data['request_id'])
    if not item:
        return jsonify(error='Request not found'), 404
    if item.status != 'PENDING':
        return jsonify(error='Request already processed'), 409
    if action == 'APPROVED':
        if NGO.query.filter_by(email=item.email).first() or NGOAccount.query.filter_by(email=item.email).first():
            return jsonify(error='An account already exists'), 409
        password = secrets.token_urlsafe(24)
        ngo = NGO(ngo_name=item.org_name, email=item.email, phone=item.phone, city=item.city, is_active=True)
        db.session.add(ngo)
        db.session.add(NGOAccount(request_id=item.request_id, email=item.email, password_hash=generate_password_hash(password), is_active=True))
        item.status = action
        db.session.commit()
        sent = send_approval_email(item.email, item.org_name, password)
        # Never return generated passwords to a browser or log them.
        return jsonify(message='Account approved', email_sent=bool(sent), ngo_id=ngo.ngo_id)
    item.status = action
    db.session.commit()
    send_rejection_email(item.email, item.org_name)
    return jsonify(message='Request rejected')


@api.post('/api/login')
@limiter.limit('5 per minute')
def login():
    data = payload()
    email, password = text(data, 'email', 120).lower(), text(data, 'password', 512)
    account = NGOAccount.query.filter_by(email=email).first() if email and password else None
    if not account or not account.is_active or not check_password_hash(account.password_hash, password):
        return jsonify(error='Invalid email or password'), 401
    ngo = NGO.query.filter_by(email=email, is_active=True).first()
    if not ngo:
        return jsonify(error='Active NGO profile required'), 403
    account.last_login = datetime.utcnow()
    db.session.commit()
    token = begin_session('ngo', account_id=account.account_id)
    return jsonify(success=True, user_type='ngo', ngo_id=ngo.ngo_id, ngo_name=ngo.ngo_name, csrf_token=token)


@api.get('/api/session')
def session_info():
    return jsonify(role=session.get('role'), csrf_token=session.get('csrf') if session.get('role') else None)


@api.post('/api/logout')
def logout():
    token = request.headers.get('X-CSRF-Token', '')
    if not token or not hmac.compare_digest(token, session.get('csrf', '')):
        return jsonify(error='Invalid CSRF token'), 403
    session.clear()
    return jsonify(success=True)


@api.get('/api/ngos')
def ngos():
    # Public profiles do not need to publish private email/phone fields.
    return jsonify([dict(ngo_id=n.ngo_id, ngo_name=n.ngo_name, city=n.city) for n in NGO.query.filter_by(is_active=True).order_by(NGO.created_at.desc()).limit(200)])


@api.post('/api/practice/start')
def start_practice():
    # A web request must never spawn a desktop UI on the host. Run the documented
    # local command yourself; the experimental model is not a hosted API.
    return jsonify(error='Desktop recognition is local-only. See README for the explicit local command.'), 410


if __name__ == '__main__':
    create_app().run(host='127.0.0.1', port=5000, debug=False)
