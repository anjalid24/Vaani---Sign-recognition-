"""All data here is synthetic. No repository DB, SMTP, webcam or model is opened."""
import sys
from pathlib import Path
from datetime import date
import pytest
from werkzeug.security import generate_password_hash
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'backend'))
from app import create_app
from extensions import db
from models.database_models import NGO, NGOAccount, NGORequest, SignDictionary

@pytest.fixture
def app():
    app = create_app(dict(TESTING=True, SQLALCHEMY_DATABASE_URI='sqlite:///:memory:', SECRET_KEY='test-only-session-key-not-a-real-secret', ADMIN_TOKEN='test-admin-token-only-1234567890123456', RATELIMIT_ENABLED=False))
    with app.app_context():
        yield app
        db.session.remove()
        db.drop_all()

@pytest.fixture
def client(app):
    return app.test_client()


def seed_ngo():
    req = NGORequest(org_name='Test group', contact_person='Example', email='test@example.invalid', phone='000', city='Test city', purpose='Test', description='Synthetic test', status='APPROVED')
    db.session.add(req); db.session.flush()
    ngo = NGO(ngo_name=req.org_name, email=req.email, is_active=True)
    account = NGOAccount(request_id=req.request_id, email=req.email, password_hash=generate_password_hash('test-only-password'), is_active=True)
    db.session.add_all([ngo, account]);db.session.commit()
    return ngo, account


def admin(client):
    r=client.post('/api/admin/login', json={'token':'test-admin-token-only-1234567890123456'})
    assert r.status_code==200
    return {'X-CSRF-Token':r.json['csrf_token']}


def test_public_no_admin_access(client):
    assert client.get('/api/admin/ngo-requests').status_code==401
    assert client.post('/api/admin/ngo-request/action',json={'request_id':1,'action':'APPROVED'}).status_code==401


def test_admin_invalid_and_unconfigured(client,app):
    assert client.post('/api/admin/login',json={'token':'wrong'}).status_code==401
    app.config['ADMIN_TOKEN']=''
    assert client.post('/api/admin/login',json={'token':'wrong'}).status_code==503


def test_admin_requires_csrf(client):
    admin(client)
    assert client.post('/api/admin/ngo-request/action',json={}).status_code==403
    assert client.get('/api/admin/ngo-requests').json==[]


def test_ngo_cannot_read_admin(client):
    seed_ngo();client.post('/api/login',json={'email':'test@example.invalid','password':'test-only-password'})
    assert client.get('/api/admin/ngo-requests').status_code==401


def test_event_requires_authenticated_ngo(client):
    assert client.post('/api/ngo/post-event',json={'ngo_id':1}).status_code==401


def test_spoofed_ngo_rejected(client):
    ngo,_=seed_ngo();r=client.post('/api/login',json={'email':'test@example.invalid','password':'test-only-password'})
    headers={'X-CSRF-Token':r.json['csrf_token']}
    assert client.post('/api/ngo/post-event',headers=headers,json={'ngo_id':ngo.ngo_id+1}).status_code==403
    assert client.post('/api/ngo/post-event',json={}).status_code==403


def test_ngo_session_event_and_date_validation(client):
    ngo,_=seed_ngo();r=client.post('/api/login',json={'email':'TEST@EXAMPLE.INVALID','password':'test-only-password'})
    assert r.status_code==200
    headers={'X-CSRF-Token':r.json['csrf_token']}
    data={'title':'Synthetic event','location':'Test','event_date':date.today().isoformat()}
    assert client.post('/api/ngo/post-event',headers=headers,json={**data,'event_date':'bad'}).status_code==400
    assert client.post('/api/ngo/post-event',headers=headers,json=data).status_code==201
    event=client.get('/api/events').json['upcoming'][0]
    assert event['ngo_id']==ngo.ngo_id


def test_disabled_account_session_revoked(client):
    _,account=seed_ngo();r=client.post('/api/login',json={'email':account.email,'password':'test-only-password'})
    account.is_active=False;db.session.commit()
    assert client.post('/api/ngo/post-event',headers={'X-CSRF-Token':r.json['csrf_token']},json={}).status_code==403


def test_login_and_logout(client):
    seed_ngo()
    assert client.post('/api/login',json={'email':'test@example.invalid','password':'bad'}).status_code==401
    r=client.post('/api/login',json={'email':'test@example.invalid','password':'test-only-password'})
    assert 'HttpOnly' in r.headers['Set-Cookie'] and 'SameSite=Lax' in r.headers['Set-Cookie']
    assert client.get('/api/session').json['role']=='ngo'
    assert client.post('/api/logout',json={}).status_code==403
    assert client.post('/api/logout',headers={'X-CSRF-Token':r.json['csrf_token']},json={}).status_code==200
    assert client.get('/api/session').json['role'] is None


def test_remote_practice_never_spawns(client,monkeypatch):
    import subprocess
    monkeypatch.setattr(subprocess,'Popen',lambda *a,**k:pytest.fail('Must not spawn subprocess'))
    assert client.post('/api/practice/start').status_code==410

@pytest.mark.parametrize('value',[None,[],{},'not-json'])
def test_invalid_payloads(client,value):
    assert client.post('/api/ngo/partner',json=value).status_code==400
    assert client.post('/api/login',json=value).status_code==401


def test_public_profile_omits_private_fields(client):
    seed_ngo();row=client.get('/api/ngos').json[0]
    assert set(row)=={'ngo_id','ngo_name','city'}


def test_dictionary_literal_search_and_no_duplicates(client):
    db.session.add_all([SignDictionary(word='Hello',starting_letter='H'),SignDictionary(word='Help',starting_letter='H')]);db.session.commit()
    assert len(client.get('/api/dictionary?search=Hello').json)==1
    assert len(client.get('/api/dictionary?search=%25').json)==0
    assert len(client.get('/api/dictionary?search=H').json)==2


def test_approval_is_authenticated_and_does_not_return_password(client,monkeypatch):
    import app as module
    calls=[]
    monkeypatch.setattr(module,'send_approval_email',lambda *args:calls.append(args) or True)
    r=client.post('/api/ngo/partner',json=dict(org_name='Test',contact_person='Sample',email='new@example.invalid',phone='000',city='City',purpose='Test',description='Synthetic'))
    assert r.status_code==201
    item=NGORequest.query.one();headers=admin(client)
    r=client.post('/api/admin/ngo-request/action',headers=headers,json={'request_id':item.request_id,'action':'APPROVED'})
    assert r.status_code==200 and r.json['email_sent'] is True
    assert 'temp_password' not in r.json
    assert len(calls)==1 and len(calls[0][2])>=24
    assert client.post('/api/admin/ngo-request/action',headers=headers,json={'request_id':item.request_id,'action':'APPROVED'}).status_code==409


def test_safe_pages_and_headers(client):
    assert client.get('/').status_code==200
    assert client.get('/model.mjs').status_code==200
    assert client.get('/api/session').headers['Cache-Control']=='no-store'
    for path in ['/admin','/login.html']:
        page=client.get(path)
        assert page.status_code==200 and b'localStorage' not in page.data
    assert client.get('/assets/../../backend/config.py').status_code==404


def test_login_rate_limit():
    from app import limiter
    app=create_app(dict(TESTING=True,SQLALCHEMY_DATABASE_URI='sqlite:///:memory:',SECRET_KEY='test-only-ratelimit-secret',RATELIMIT_ENABLED=True))
    with app.app_context():
        limiter.reset()
        c=app.test_client()
        codes=[c.post('/api/login',json={}).status_code for _ in range(6)]
        assert codes==[401]*5+[429]
        db.session.remove();db.drop_all()


def test_mail_html_escapes_untrusted_fields(monkeypatch):
    from utils import email_sender
    captured=[]
    monkeypatch.setattr(email_sender,'_send',lambda *a:captured.append(a) or True)
    assert email_sender.send_approval_email('test@example.invalid','<img src=x>','test-only')
    assert '<img src=x>' not in captured[0][3]
    assert '&lt;img src=x&gt;' in captured[0][3]
