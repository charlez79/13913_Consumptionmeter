import os, time, gzip, base64, zipfile
from types import SimpleNamespace
from unittest.mock import patch

os.environ['TZ']='Europe/Brussels'
time.tzset()
with zipfile.ZipFile('13913_Consumptionmeter_v1.2.hslz') as z:
    assert z.testzip() is None
    h=z.read('13913_Consumptionmeter.hsl').decode()
exec(gzip.decompress(base64.b64decode(h.split("'")[-2])))
assert h.count('5002|')==2 and h.count('5004|')==11
store={int(x[1]):SimpleNamespace(value=float(x[2])) for x in
       (line.split('|') for line in h.splitlines()) if x[0]=='5003' and x[3]=='1'}
assert len(store)==16
out={}
timers={}
requests=[]
class Firmware:
    def set_output(self,i,v):
        if i==11: requests.append(v)
        else: out[i]=v
    def set_store(self,i,v): store[i].value=v
    def set_timer(self,i,v): timers[i]=v

def restart():
    global module
    module=LogicModule(Firmware())
    module.on_init({1:SimpleNamespace(value=0),2:SimpleNamespace(value=0)},store)

def send(v):
    module.on_calc({1:SimpleNamespace(value=v,changed=True),2:SimpleNamespace(value=0)})

def expect(*values):
    assert [out[i] for i in range(1,6)]==list(values),out

def previous(*values):
    assert [out[i] for i in range(6,11)]==list(values),out

def date(s):
    return time.mktime(time.strptime(s,'%Y-%m-%d %H:%M'))

with patch('time.time') as clock:
    clock.return_value=date('2023-12-31 23:59')
    restart()
    previous(0,0,0,0,0)
    send(12300)
    expect(*([0]*5))
    send(12550)
    restart()
    expect(*([.25]*5))
    out.clear()
    for x in [12550,-1,float('nan'),float('inf'),0]:
        send(x)
    assert not out
    send(1)
    expect(*([.251]*5))
    clock.return_value=date('2024-01-01 00:00')
    module.on_timer({1:SimpleNamespace(changed=True),2:SimpleNamespace(changed=False)})
    expect(*([0]*5))
    previous(*([.251]*5))
    restart()
    previous(*([.251]*5))
    send(1001)
    clock.return_value=date('2024-01-01 01:00')
    send(1101)
    expect(.1,1.1,1.1,1.1,1.1)
    previous(1,.251,.251,.251,.251)
    clock.return_value=date('2024-01-02 00:00')
    restart()
    expect(0,0,1.1,1.1,1.1)
    previous(0,1.1,.251,.251,.251)
    clock.return_value=date('2024-01-08 00:00')
    send(1201)
    expect(.1,.1,.1,1.2,1.2)
    previous(0,0,1.1,.251,.251)
    clock.return_value=date('2024-02-01 00:00')
    send(1301)
    expect(.1,.1,.1,.1,1.3)
    previous(0,0,0,1.2,.251)
    clock.return_value=time.mktime((2026,10,25,2,30,0,0,0,1))
    send(1401)
    clock.return_value+=3600
    send(1601)
    expect(.2,.3,.3,.3,.3)
    previous(.1,0,0,0,0)
    restart()
    previous(.1,0,0,0,0)
print('PASS')

def configure(seconds):
    module.on_calc({1:SimpleNamespace(value=0,changed=False),2:SimpleNamespace(value=seconds)})

def tick(calendar=False):
    module.on_timer({1:SimpleNamespace(changed=calendar),2:SimpleNamespace(changed=True)})

with patch('time.time',return_value=1800000000):
    restart()
    assert not requests and not timers.get(2)
    baseline=store[1].value
    configure(60)
    assert timers.pop(2)==60
    tick()
    assert timers.pop(2)==60
    tick(True)
    assert requests==[1,1] and timers.pop(2)==60 and store[1].value==baseline
    module.on_calc({1:SimpleNamespace(value=baseline+100,changed=True),2:SimpleNamespace(value=60)})
    assert 2 not in timers and store[1].value==baseline+100
    configure(1)
    tick()
    assert timers[2]==1 and requests==[1,1,1]
    configure(0)
    tick()
    assert timers[2]==0 and len(requests)==3
    for v in [-1,0.5,86401,float('nan')]:
        configure(v)
        assert not module.interval
    module.on_init({1:SimpleNamespace(value=0),2:SimpleNamespace(value=30)},store)
    assert timers[2]==30 and len(requests)==3
print('Polling PASS')
