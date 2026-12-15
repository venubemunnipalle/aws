"""Clearly labelled demo inventory. Replace adapters with licensed supplier APIs for live fares."""
CATALOG={
 'flight':[
  {'id':'F6E204','name':'IndiGo','code':'6E 204','from':'Hyderabad','to':'Bengaluru','depart':'06:30','arrive':'07:45','duration':'1h 15m','stops':'Non-stop','price':4299,'class':'Economy','baggage':'15 kg check-in','rating':'4.4'},
  {'id':'FAI502','name':'Air India','code':'AI 502','from':'Hyderabad','to':'Bengaluru','depart':'09:15','arrive':'10:35','duration':'1h 20m','stops':'Non-stop','price':4899,'class':'Economy','baggage':'15 kg check-in','rating':'4.3'},
  {'id':'FAK811','name':'Akasa Air','code':'QP 1412','from':'Hyderabad','to':'Bengaluru','depart':'13:45','arrive':'15:00','duration':'1h 15m','stops':'Non-stop','price':3899,'class':'Economy','baggage':'15 kg check-in','rating':'4.5'}],
 'bus':[
  {'id':'BVRL1','name':'VRL Travels','type':'AC Sleeper','depart':'21:30','arrive':'06:00','duration':'8h 30m','price':1200,'amenities':'AC · Charging · Water','rating':'4.5'},
  {'id':'BOR2','name':'Orange Travels','type':'Volvo Multi-Axle','depart':'22:15','arrive':'06:45','duration':'8h 30m','price':1450,'amenities':'AC · Blanket · Wi-Fi','rating':'4.6'},
  {'id':'BSRS3','name':'SRS Travels','type':'AC Seater/Sleeper','depart':'20:45','arrive':'05:30','duration':'8h 45m','price':980,'amenities':'AC · Charging','rating':'4.2'}],
 'train':[
  {'id':'T20634','name':'Vande Bharat Express','code':'20634','depart':'06:15','arrive':'13:10','duration':'6h 55m','price':1210,'class':'CC / EC','rating':'4.8'},
  {'id':'T12702','name':'Rajdhani Express','code':'12702','depart':'17:00','arrive':'00:20','duration':'7h 20m','price':1350,'class':'3A / 2A','rating':'4.6'},
  {'id':'T12296','name':'Duronto Express','code':'12296','depart':'20:10','arrive':'04:30','duration':'8h 20m','price':1280,'class':'3A / 2A','rating':'4.4'}],
 'hotel':[
  {'id':'HTAJ1','name':'Taj Skyline','city':'Bengaluru','stars':5,'rating':'4.8','price':8999,'type':'Luxury','amenities':'Pool · Spa · Restaurant · Wi-Fi','rooms':['Deluxe Room','Premium Room','Executive Suite']},
  {'id':'HRAD2','name':'Radisson Blu','city':'Bengaluru','stars':4,'rating':'4.6','price':6499,'type':'Luxury','amenities':'Pool · Gym · Restaurant · Wi-Fi','rooms':['Superior Room','Business Class Room','Suite']},
  {'id':'HPARK3','name':'The Park Bengaluru','city':'Bengaluru','stars':4,'rating':'4.4','price':3499,'type':'Budget','amenities':'Restaurant · Gym · Wi-Fi','rooms':['Standard Room','Deluxe Room']}]}

def search(service,params):
    rows=[dict(x) for x in CATALOG[service]]
    q=(params.get('q') or params.get('to') or '').strip().lower()
    if service=='hotel' and q: rows=[x for x in rows if q in x['city'].lower() or q in x['name'].lower()] or rows
    if service=='hotel':
        tier=params.get('tier','all').lower()
        if tier in ('luxury','budget'): rows=[x for x in rows if x['type'].lower()==tier]
        try: rows=[x for x in rows if x['price']<=int(params.get('max_price',10**9))]
        except (ValueError,TypeError): pass
    return rows
