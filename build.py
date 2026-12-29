import base64
import gzip
import zipfile
from pathlib import Path

name = '13913_Consumptionmeter'
outputs = ['Hour','Day','Week','Month','Year']
outputs += ["Previous " + period.lower() for period in outputs]
labels = '|'.join('"A%d %s (kWh)"' % (i, title) for i,title in enumerate(outputs,1))
lines = ['5000|"Charlez\\Consumptionmeter"|1|1|"E1 Total (Wh)"|10|'+labels+'|"1.1"|0|0',
         '5001|1|10|1|16|1|0|"HSL3.main.consumptionmeter"', '5002|1|-1|0']
for i in range(1,17):
    lines.append('5003|%d|%d|1' % (i,-1 if i==1 else 0))
for i in range(1,11):
    lines.append('5004|%d|0|0|1|0' % i)

def call(expr):
    lines.append('5012|0|""|"HSL3.'+expr+'"|""|0|0|0|0')

for kind,count in [('input',1),('output',10),('store',16),('timer',1)]:
    for i in range(1,count+1):
        call("set_%s_name(%d, '%s_%d')" % (kind,i,kind,i))
payload = gzip.compress(Path('consumptionmeter.py').read_bytes(),mtime=0)
call("load('hsl3_13913_consumptionmeter', '%s')" % base64.b64encode(payload).decode())
helptext = """<!doctype html><meta charset="utf-8"><title>Consumptionmeter</title>
<style>body{font:16px/1.5 sans-serif;max-width:680px;margin:2em}</style>
<h1>Charlez · Consumptionmeter 13913</h1>
<h2>Nederlands</h2><p>E1 is de cumulatieve meterstand in Wh. Alle uitgangen geven kWh. A1 huidig uur, A2 dag, A3 week vanaf maandag, A4 maand en A5 jaar. A6 vorig uur, A7 gisteren, A8 vorige week, A9 vorige maand en A10 vorig jaar. Bij een periodewissel wordt het afgesloten totaal bewaard. Een ontbrekende periode geeft 0.</p>
<p>De eerste stand vormt de basis. Van 100 naar 350 Wh telt 0,250 kWh bij elke lopende periode. Een daling vervangt de basis. Vermijd tijdelijke nulstanden. Het volledige verschil telt bij ontvangst. Elke minuut controleert de interne timer de periodegrenzen.</p>
<p>Behoud de 16 remanente waarden bij een projectoverdracht. Na herstart wordt de volgende meting met de bewaarde stand vergeleken.</p>
<h2>English</h2><p>E1 cumulative Wh. Outputs in kWh for the current hour, day, week starting Monday, month and year (A1 to A5). A6 through A10 retain the previous hour, day, week, month and year respectively. Missing periods show zero. The first reading sets the baseline. Lower values reset it. Avoid temporary zeros. Each increase counts at reception. Preserve remanent data across transfers.</p>"""
with zipfile.ZipFile(name+'_v1.1.hslz','w') as archive:
    def add(filename,data):
        archive.writestr(zipfile.ZipInfo(filename),data,compress_type=zipfile.ZIP_DEFLATED)
    add(name+'.hsl','\r\n'.join(lines)+'\r\n')
    for lang in ('NL','EN','DE'):
        add(lang+'-log13913.html',helptext)
