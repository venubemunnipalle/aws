import os,re,secrets
from functools import wraps
from flask import Blueprint,render_template,request,jsonify,session
from werkzeug.security import generate_password_hash,check_password_hash
from .db import get_db
from .services.catalog import search as catalog_search

bp=Blueprint('main',__name__)
SERVICES={'flight','bus','train','hotel'}
def payload(): return request.get_json(silent=True) or {}
def signed_in(fn):
 @wraps(fn)
 def inner(*a,**kw):
  if not session.get('user_id'): return jsonify(error='Please sign in to continue.'),401
  return fn(*a,**kw)
 return inner
def notify(user_id,title,message):
 db=get_db(); db.execute('INSERT INTO notifications(user_id,title,message) VALUES(?,?,?)',(user_id,title,message)); db.commit()
 topic=os.getenv('SNS_TOPIC_ARN')
 if topic:
  try:
   import boto3
   boto3.client('sns',region_name=os.getenv('AWS_REGION','ap-south-1')).publish(TopicArn=topic,Subject=title[:100],Message=message)
  except Exception: pass
@bp.get('/')
def index(): return render_template('index.html')
@bp.get('/api/health')
def health(): return jsonify(status='ok',app='TravelGo',database='connected',inventory_mode='demo' if all(os.getenv(k+'_PROVIDER','demo')=='demo' for k in ['FLIGHT','BUS','TRAIN','HOTEL']) else 'configured',payment_mode=os.getenv('PAYMENT_PROVIDER','demo'))
@bp.get('/api/session')
def get_session():
 if not session.get('user_id'): return jsonify(user=None)
 row=get_db().execute('SELECT id,name,email,phone FROM users WHERE id=?',(session['user_id'],)).fetchone()
 return jsonify(user=dict(row) if row else None)
@bp.post('/api/register')
def register():
 d=payload(); name=str(d.get('name','')).strip(); email=str(d.get('email','')).strip().lower(); pw=str(d.get('password',''))
 if len(name)<2 or not re.match(r'^[^@\s]+@[^@\s]+\.[^@\s]+$',email) or len(pw)<8: return jsonify(error='Enter a valid name and email. Password must contain at least 8 characters.'),400
 db=get_db()
 try:
  cur=db.execute('INSERT INTO users(name,email,password_hash) VALUES(?,?,?)',(name,email,generate_password_hash(pw))); db.execute('INSERT INTO profiles(user_id) VALUES(?)',(cur.lastrowid,)); db.commit()
 except Exception: return jsonify(error='An account with this email may already exist.'),409
 session.clear(); session['user_id']=cur.lastrowid; session['user_name']=name
 notify(cur.lastrowid,'Welcome to TravelGo','Your account is ready. Explore flights, buses, trains and hotels in one place.')
 return jsonify(message='Account created',user={'id':cur.lastrowid,'name':name,'email':email})
@bp.post('/api/login')
def login():
 d=payload(); row=get_db().execute('SELECT * FROM users WHERE email=?',(str(d.get('email','')).strip().lower(),)).fetchone()
 if not row or not check_password_hash(row['password_hash'],str(d.get('password',''))): return jsonify(error='Email or password is incorrect.'),401
 session.clear(); session['user_id']=row['id']; session['user_name']=row['name']
 return jsonify(message='Signed in',user={'id':row['id'],'name':row['name'],'email':row['email']})
@bp.post('/api/logout')
def logout(): session.clear(); return jsonify(message='Signed out')
@bp.post('/api/change-password')
@signed_in
def change_password():
 d=payload(); row=get_db().execute('SELECT * FROM users WHERE id=?',(session['user_id'],)).fetchone()
 if not row or not check_password_hash(row['password_hash'],d.get('current_password','')): return jsonify(error='Current password is incorrect.'),400
 if len(d.get('new_password',''))<8: return jsonify(error='New password must be at least 8 characters.'),400
 get_db().execute('UPDATE users SET password_hash=? WHERE id=?',(generate_password_hash(d['new_password']),session['user_id'])); get_db().commit(); return jsonify(message='Password updated.')
@bp.get('/api/search/<service>')
def search(service):
 if service not in SERVICES: return jsonify(error='Unknown service.'),404
 return jsonify(service=service,mode='DEMO INVENTORY',results=catalog_search(service,request.args))
@bp.post('/api/bookings')
@signed_in
def create_booking():
 d=payload(); service=d.get('service'); title=str(d.get('title','')).strip(); amount=d.get('amount'); date=str(d.get('travel_date',''))
 if service not in SERVICES or not title or not isinstance(amount,(int,float)) or amount<=0 or amount>10000000: return jsonify(error='Invalid booking details.'),400
 code='TG'+secrets.token_hex(4).upper(); db=get_db()
 cur=db.execute('INSERT INTO bookings(booking_code,user_id,service,title,details,amount,travel_date) VALUES(?,?,?,?,?,?,?)',(code,session['user_id'],service,title,str(d.get('details',''))[:2000],round(float(amount),2),date)); db.commit()
 bid=cur.lastrowid; notify(session['user_id'],'Booking confirmed',f'{title} · Booking {code} · ₹{amount:,.2f}')
 return jsonify(message='Demo booking confirmed',booking={'id':bid,'booking_code':code,'service':service,'title':title,'amount':round(float(amount),2),'status':'Confirmed','travel_date':date,'created_at':'Just now','payment_mode':'DEMO — no money charged'})
@bp.get('/api/bookings')
@signed_in
def bookings():
 rows=get_db().execute('SELECT id,booking_code,service,title,details,amount,status,travel_date,created_at FROM bookings WHERE user_id=? ORDER BY id DESC',(session['user_id'],)).fetchall()
 return jsonify(bookings=[dict(r) for r in rows])
@bp.post('/api/bookings/<int:bid>/cancel')
@signed_in
def cancel_booking(bid):
 db=get_db(); row=db.execute('SELECT * FROM bookings WHERE id=? AND user_id=?',(bid,session['user_id'])).fetchone()
 if not row: return jsonify(error='Booking not found.'),404
 if row['status']=='Cancelled': return jsonify(error='This booking is already cancelled.'),409
 db.execute("UPDATE bookings SET status='Cancelled' WHERE id=? AND user_id=?",(bid,session['user_id'])); db.commit(); notify(session['user_id'],'Booking cancelled',f'{row["booking_code"]} · {row["title"]} has been cancelled.')
 return jsonify(message='Booking cancelled')
@bp.get('/api/profile')
@signed_in
def profile():
 row=get_db().execute('SELECT u.name,u.email,u.phone,p.city,p.preferences FROM users u LEFT JOIN profiles p ON p.user_id=u.id WHERE u.id=?',(session['user_id'],)).fetchone(); return jsonify(profile=dict(row))
@bp.put('/api/profile')
@signed_in
def update_profile():
 d=payload(); name=str(d.get('name','')).strip(); phone=str(d.get('phone','')).strip(); city=str(d.get('city','')).strip(); prefs=str(d.get('preferences','')).strip()
 if len(name)<2 or len(phone)>25 or len(city)>100: return jsonify(error='Please check your profile details.'),400
 db=get_db(); db.execute('UPDATE users SET name=?,phone=? WHERE id=?',(name,phone,session['user_id'])); db.execute('UPDATE profiles SET city=?,preferences=? WHERE user_id=?',(city,prefs,session['user_id'])); db.commit(); session['user_name']=name; return jsonify(message='Profile updated.')
@bp.get('/api/notifications')
@signed_in
def notifications():
 rows=get_db().execute('SELECT * FROM notifications WHERE user_id=? ORDER BY id DESC',(session['user_id'],)).fetchall(); return jsonify(notifications=[dict(x) for x in rows])
@bp.post('/api/notifications/read-all')
@signed_in
def read_notifications(): get_db().execute('UPDATE notifications SET read=1 WHERE user_id=?',(session['user_id'],)); get_db().commit(); return jsonify(message='Notifications marked as read.')
@bp.get('/api/saved')
@signed_in
def saved():
 rows=get_db().execute('SELECT * FROM saved_items WHERE user_id=? ORDER BY id DESC',(session['user_id'],)).fetchall(); return jsonify(items=[dict(x) for x in rows])
@bp.post('/api/saved')
@signed_in
def save_item():
 d=payload(); service=d.get('service'); key=str(d.get('item_key','')); title=str(d.get('title',''))
 if service not in SERVICES or not key or not title: return jsonify(error='Invalid saved item.'),400
 get_db().execute('INSERT OR IGNORE INTO saved_items(user_id,service,item_key,title) VALUES(?,?,?,?)',(session['user_id'],service,key,title)); get_db().commit(); return jsonify(message='Saved.')
@bp.delete('/api/saved/<int:item_id>')
@signed_in
def delete_saved(item_id): get_db().execute('DELETE FROM saved_items WHERE id=? AND user_id=?',(item_id,session['user_id'])); get_db().commit(); return jsonify(message='Removed.')
