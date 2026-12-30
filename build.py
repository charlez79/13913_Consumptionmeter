import base64
import gzip
import zipfile
from pathlib import Path

name = '13913_Consumptionmeter'
outputs = ['Hour','Day','Week','Month','Year']
outputs += ["Previous " + period.lower() for period in outputs]
labels = '|'.join('"A%d %s (kWh)"' % (i, title) for i,title in enumerate(outputs,1))
labels += '|"A11 Read request (trigger)"'
lines = ['5000|"Charlez\\Consumptionmeter"|1|2|"E1 Total (Wh)"|"E2 Poll interval (s, 0 off)"|11|'+labels+'|"1.3"|0|0',
         '5001|2|11|2|16|1|0|"HSL3.main.consumptionmeter"', '5002|1|-1|0', '5002|2|0|0']
for i in range(1,17):
    lines.append('5003|%d|%d|1' % (i,-1 if i==1 else 0))
for i in range(1,12):
    lines.append('5004|%d|0|0|1|0' % i)

def call(expr):
    lines.append('5012|0|""|"HSL3.'+expr+'"|""|0|0|0|0')

for kind,count in [('input',2),('output',11),('store',16),('timer',2)]:
    for i in range(1,count+1):
        call("set_%s_name(%d, '%s_%d')" % (kind,i,kind,i))
payload = gzip.compress(Path('consumptionmeter.py').read_bytes(),mtime=0)
call("load('hsl3_13913_consumptionmeter', '%s')" % base64.b64encode(payload).decode())
helptext = """<!doctype html><meta charset="utf-8"><title>Consumptionmeter</title>
<style>body{font:16px/1.5 sans-serif;max-width:680px;margin:2em}</style>
<h1>Charlez · Consumptionmeter 13913</h1>
<h2>Nederlands</h2><p>E1 is de cumulatieve meterstand in Wh. A1 t/m A10 geven kWh. A1 huidig uur, A2 dag, A3 week vanaf maandag, A4 maand en A5 jaar. A6 vorig uur, A7 gisteren, A8 vorige week, A9 vorige maand en A10 vorig jaar. Bij een periodewissel wordt het afgesloten totaal bewaard. Een ontbrekende periode geeft 0.</p>
<p>De eerste positieve stand vormt de basis. Van 100 naar 350 Wh telt 0,250 kWh bij elke lopende periode. Nulstanden worden genegeerd. Een lagere stand of een te grote stijging (36 kW plus 100 Wh marge per meting) vereist een tweede, hogere afwijkende stand aan dezelfde kant van de basis. Alleen het plausibele verschil tussen beide telt mee. De eerste controle na herstart gebruikt 600 seconden. Elke minuut controleert de interne timer de periodegrenzen.</p>
<p>Behoud de 16 remanente waarden bij een projectoverdracht. Na herstart wordt de volgende meting met de bewaarde stand vergeleken.</p>
<p>E2: interval in hele seconden (1-86400). Nul of ongeldig schakelt de opvraging uit. Verbind A11 met een uitgangsbox met het commando Schalten/Abfragen &gt; Abfragen voor hetzelfde externe KNX-object als E1. Voer het commando uit bij elke 1. Schrijf A11 nooit naar de meter. De meter moet leesverzoeken beantwoorden. Eerste aanvraag na een volledig interval.</p>
<h2>English</h2><p>E1 cumulative Wh. Outputs in kWh for the current hour, day, week starting Monday, month and year (A1 to A5). A6 through A10 retain the previous hour, day, week, month and year respectively. Missing periods show zero. The first positive reading sets the baseline. Zero is ignored. A decrease or excessive rise (36 kW plus 100 Wh tolerance per reading) requires a second, higher anomalous reading on the same side of the baseline. Only the plausible difference between them counts. The first check after restart assumes 600 seconds. Preserve remanent data across transfers.</p>
<p>E2: whole seconds from 1 to 86400. Zero or invalid disables polling. Connect A11 to an output box executing Schalten/Abfragen &gt; Abfragen on the external KNX object connected to E1. Execute on every 1, including repeated values. Never write A11 to the meter. The first request follows one full interval. Check that the meter responds to reads.</p>"""
with zipfile.ZipFile(name+'_v1.3.hslz','w') as archive:
    def add(filename,data):
        archive.writestr(zipfile.ZipInfo(filename),data,compress_type=zipfile.ZIP_DEFLATED)
    add(name+'.hsl','\r\n'.join(lines)+'\r\n')
    for lang in ('NL','EN','DE'):
        add(lang+'-log13913.html',helptext)
