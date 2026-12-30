import os, time, gzip, base64, zipfile
from types import SimpleNamespace
from unittest.mock import patch

os.environ['TZ']='Europe/Brussels'
time.tzset()
with zipfile.ZipFile('13913_Consumptionmeter_v1.3.hslz') as z:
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
    clock.return_value+=30
    send(12550)
    restart()
    expect(*([.25]*5))
    out.clear()
    for x in [12550,-1,float('nan'),float('inf'),0]:
        send(x)
    assert not out
    send(12551)
    expect(*([.251]*5))
    clock.return_value=date('2024-01-01 00:00')
    module.on_timer({1:SimpleNamespace(changed=True),2:SimpleNamespace(changed=False)})
    expect(*([0]*5))
    previous(*([.251]*5))
    restart()
    previous(*([.251]*5))
    send(13551)
    clock.return_value=date('2024-01-01 01:00')
    send(13651)
    expect(.1,1.1,1.1,1.1,1.1)
    previous(1,.251,.251,.251,.251)
    clock.return_value=date('2024-01-02 00:00')
    restart()
    expect(0,0,1.1,1.1,1.1)
    previous(0,1.1,.251,.251,.251)
    clock.return_value=date('2024-01-08 00:00')
    send(13751)
    expect(.1,.1,.1,1.2,1.2)
    previous(0,0,1.1,.251,.251)
    clock.return_value=date('2024-02-01 00:00')
    send(13851)
    expect(.1,.1,.1,.1,1.3)
    previous(0,0,0,1.2,.251)
    clock.return_value=time.mktime((2026,10,25,2,30,0,0,0,1))
    send(13951)
    clock.return_value+=3600
    send(14151)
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

with zipfile.ZipFile('13913_Consumptionmeter_v1.2.hslz') as old:
    prior=old.read('13913_Consumptionmeter.hsl').decode()
    def layout(src):
        return [r for r in src.splitlines() if r.startswith(('5001|','5002|','5003|','5004|'))]
    assert layout(prior)==layout(h)
    ns={}
    exec(gzip.decompress(base64.b64decode(prior.split("'")[-2])),ns)
with patch('time.time',return_value=date('2026-12-30 12:00')) as clock:
    for i,slot in store.items():
        slot.value=-1 if i==1 else 0
    inputs={1:SimpleNamespace(value=10000,changed=True),2:SimpleNamespace(value=0)}
    oldmodule=ns['LogicModule'](Firmware())
    oldmodule.on_init(inputs,store)
    inputs[1].value=10010
    oldmodule.on_calc(inputs)
    clock.return_value+=3600
    inputs[1].value=10020
    oldmodule.on_calc(inputs)
    before=out.copy()
    restart()
    assert before==out and store[1].value==10020
    send(0);send(10030);send(10000);send(10040)
    expect(.03,.04,.04,.04,.04)
    send(5000000);send(5000000)
    assert store[1].value==10040
    send(10050)
    expect(.04,.05,.05,.05,.05)
    send(5);send(5);send(0)
    assert store[1].value==10050
    send(15)
    expect(.05,.06,.06,.06,.06)
    send(5000000);send(5000010)
    expect(.06,.07,.07,.07,.07)
    send(20);restart();send(30)
    assert store[1].value==5000010
    send(5000020)
    clock.return_value+=600
    send(5006120)
    expect(6.17,6.18,6.18,6.18,6.18)
    previous(.01,0,0,0,0)
    store[1].value=0
    restart();send(0);send(5007000)
    expect(6.17,6.18,6.18,6.18,6.18)
print('Upgrade, zero, stale, spike, reset and limit checks PASS')
