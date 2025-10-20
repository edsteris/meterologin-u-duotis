
import pandas as pd
import requests
import json
import numpy 
import matplotlib.pyplot as plt
import statistics
from datetime import date, timedelta
from datetime import date, timedelta

temperatura=[]; dregme=[]; stebejimo_data=[]; valanda=[]; diena=0; naktis=0;
vidutine_dienos=[]; vidutine_nakties=[]; klaida=0; oras=[]; savaites_diena=[];
rezoliucija_5_min=[]; savaitgalio_data=[]; lietus=0;
prognozuojama_temperatura=[];  prognozes_laikas=[]; 


dt = []; # dienos temperatura
nt= []; # nakties temperatura
dne = []; dte=[]; # eilutės masyvo pildymui


api_url="https://api.meteo.lt/v1/" #api adresas
vietove="stations/kauno-ams/"       # vietove
stebejimas="observations/"
nuo="2024-10-19" # įvesti datą nuo kada
iki="2025-10-19" # įvesti datą iki kada

prognozes_vietove="places/kaunas/"              # vietove
prognozavimas="forecasts/long-term"


def duomenu_nuskaitymas(api_url,vietove,stebejimas,nuo,iki, prognozes_vietove, prognozavimas,tipas):
   
 temperatura=[]; dregme=[]; stebejimo_data=[]; klaida=0; prognozuojama_temperatura=[];  prognozes_laikas=[]; 
     
   # 1. Sukuriame žodyną, kurio raktai bus stulpelių pavadinimai
 duomenys = {
        'Laikas': stebejimo_data,
        'Temperatura': temperatura,
        'Dregme': dregme,
        
      
    }
 
 
 # istoriniai duomenys
 data_nuo =date( int(nuo[0:4]) , int(nuo[5:7]) , int(nuo[8:10]) )
 data_iki = date( int(iki[0:4]) , int(iki[5:7]) , int(iki[8:10]) )

 # Skirtumas, atitinkantis vieną dieną
 viena_diena = timedelta(days=1)
 dabartine_data = data_nuo
 # Ciklas veiks tol, kol dabartinė data bus mažesnė arba lygi galutinei datai
 while dabartine_data <= data_iki:
    # Atlikite veiksmus su kiekviena diena
  

    nuoroda=f"{api_url}{vietove}{stebejimas}{dabartine_data}"
    r= requests.get(nuoroda)
    #print(r.status_code)


    if r.status_code==200:
     data = r.json()
     observations=data['observations']
     dydis=numpy.shape(observations)
     

     for i in range(0,dydis[0]):
    
         observations=data['observations'][i]   
         temperatura.append(observations['airTemperature'])
         dregme.append(observations['relativeHumidity'])
         stebejimo_data.append(observations['observationTimeUtc'])
         
         savaites_diena=(dabartine_data.weekday()) # nuskaityti savaitės dienos pavadinimą

         # kaupti savaitgalius užduočiai


         if(savaites_diena>4):
          
            oras.append(observations['conditionCode'])
            savaitgalio_data.append(observations['observationTimeUtc'])
    
    else:
       
         # jeigu nenuskaito
         klaida=klaida+1
         print("Klaida nuskaitant: ", dabartine_data)   
    # Inkrementavimas: Pridedame vieną dieną
    dabartine_data += viena_diena

 if(tipas=='istoriniai'):
     df = pd.DataFrame(duomenys)
     return df

    # prognozuojami duomenys
 nuoroda=f"{api_url}{prognozes_vietove}{prognozavimas}"
 r= requests.get(nuoroda)
    #print(r.status_code)


 if r.status_code==200:
    data = r.json()
    prognoze=data['forecastTimestamps']
    dydis=numpy.shape(prognoze)

    for i in range(0,dydis[0]):
       prognozuojama_temperatura.append(prognoze[i]['airTemperature'])
       prognozes_laikas.append(prognoze[i]['forecastTimeUtc'])
       

 
  
    if(tipas=='prognozuojami'):

     duomenys = {
        
        'Prognozuojama temperatura': prognozuojama_temperatura,
        'Prognozes laikas': prognozes_laikas,
      
     }
     df = pd.DataFrame(duomenys)
     return df
  
 

   

 
 #df['Laikas'] = pd.to_datetime(df['Laikas'])
 




# -----------------interpoliacija-------------------------------

def interpoliacija(temperatura: list, rezoliucija: int):

 resolution=[];
 #įvesti kintamąjį ir rezoliucija min
 for i in range(0,len(temperatura)-1):
   
   resolution.append(numpy.linspace(temperatura[i],temperatura[i+1], int(60/rezoliucija)))

 rezultatas=pd.Series(numpy.concatenate(resolution))
 
 return rezultatas


duomenys=duomenu_nuskaitymas(api_url,vietove,stebejimas,nuo,iki,prognozes_vietove,prognozavimas,'istoriniai')


# ---------------vidutinės dienos ir nakties temperatūros skaičiavimas

for i in range(0,len(duomenys['Laikas'])):
 
 valanda=int(duomenys['Laikas'][i][11:13])
 

 if 8<=valanda <=20:  # vidutinės dienos temperatūra
    
     dte.append(duomenys['Temperatura'][i])
     if valanda == 20:  # jei valanda yra 20:00 baigiama kaupti eilutė, nes diena baigėsi
       
       dt.append(statistics.mean(dte))
       dte = []
       
  
 if   valanda<8 or valanda>20 : # vidutinės nakties temperatūra
    
     
     dne.append(duomenys['Temperatura'][i] )
     if valanda == 23: # jei valanda yra 23:00 baigiama kaupti eilutė, nes naktis baigėsi
       
       nt.append(statistics.mean(dne))
       
       dne = []

      
# ---------------Kiek lijo savaitgalių skaičiavimas
savaitgalis=0; lijo=0;


for i in range(0,len(savaitgalio_data)):
   
   valanda=int(savaitgalio_data[i][11:13])
   
   
   if valanda==0: # jei laikas 00, skaičiuojama, kaip nauja diena
     savaitgalis=savaitgalis+0.5 # savaitgalį reikia skaičiuoti šeštadienis + sekmadienis
     lietus=0

   if (oras[i] =='rain'): # jei lijo valandą, skaičiuojama kad lyjo visą diena 
     lietus=lietus+1
     if(valanda==23 and lietus>0): # jei dienos pabaigoje lyjo bent valanda skaičiuojama, kaip pusė savaitgali
       lijo=lijo+0.5
     

print("Lijo savaitgaliu = ", lijo)
print("Savaitgaliai = ", savaitgalis)

# pirmas paveiksliukas

plt.subplot(2, 1, 1)

atskaitos=numpy.linspace(0, len(duomenys['Temperatura']), num=int(len(duomenys['Temperatura'])) )
plt.plot(atskaitos, duomenys['Temperatura'],'b')
plt.plot(atskaitos,numpy.ones(len(atskaitos))*statistics.mean(duomenys['Temperatura']),'--b')
#plt.xlabel("Valandos, h")
plt.ylabel("Temperatūra (°C)", fontsize=14)
plt.title('Vidutinė temperatūra = ' +str(statistics.mean(duomenys['Temperatura']))[0:4] +"°C", fontsize=15)
plt.xlim(0, len(atskaitos))

plt.subplot(2, 1, 2)
plt.plot(atskaitos, duomenys['Dregme'],'r');
plt.plot(atskaitos,numpy.ones(len(atskaitos))*statistics.mean(duomenys['Dregme']),'--r')
plt.xlabel("Valandos, h", fontsize=14)
plt.ylabel("Santykinė dregmė (%)", fontsize=14)
plt.title(' Vidutinė drėgmė = ' +str(statistics.mean(duomenys['Dregme']))[0:5]+"%", fontsize=15)
plt.xlim(0, len(atskaitos))
plt.show()


# antras paveiklsiukas


atskaitos=numpy.linspace(0, len(dt), num=len(dt))
fig, ax1 = plt.subplots(figsize=(8, 8))

print("NT ilgis =", len(nt))
print("DT ilgis =", len(dt))

plt.plot(atskaitos, dt,'r')
plt.plot(atskaitos, nt,'b')
plt.xlabel("Paros", fontsize=15)
plt.ylabel("Temperatūra (°C)", fontsize=14)
plt.title("Vidutinė metų dienos temperatūra "+str(statistics.mean(dt))[0:5]+ "°C, Vidutinė metų nakties temperatūra "+str(statistics.mean(nt))[0:5]+"°C", fontsize=15)
plt.xlim(0, len(atskaitos))
plt.legend(["Dienos temperatūra", "Nakties temperatūra"], loc="lower right")
plt.show()

# trečias paveiksliukas

# užduotyje reikia paskutinės savaitės išmatuotą temperatūrą ir prognozuojama

nuo="2025-10-12" # įvesti datą nuo kada
iki="2025-10-19" # įvesti datą iki kada

duomenys1=duomenu_nuskaitymas(api_url,vietove,stebejimas,nuo,iki,prognozes_vietove,prognozavimas,'istoriniai')
duomenys2=duomenu_nuskaitymas(api_url,vietove,stebejimas,nuo,iki,prognozes_vietove,prognozavimas,'prognozuojami')




# ketvirtas paveiksliukas


atskaitos=numpy.linspace(0, len(duomenys1['Temperatura']), len(duomenys1['Temperatura']))
atskaitos_prognozes=numpy.linspace(0, len(duomenys2['Prognozuojama temperatura']), len(duomenys2['Prognozuojama temperatura']))

plt.plot(atskaitos, (duomenys1['Temperatura']),'r')
plt.plot(atskaitos_prognozes+atskaitos[len(atskaitos)-1], (duomenys2['Prognozuojama temperatura']),'b')
plt.xlabel("Valandos", fontsize=14)
plt.ylabel("Temperatūra (°C)", fontsize=14)
plt.legend(["Istorinė temperatūra", "Prognozuojama temperatūra"], loc="lower right")
plt.xlim(0, len(atskaitos_prognozes)+atskaitos[len(atskaitos)-1])
plt.show()


# ketvirtas paveiksliukas
plt.subplot(2, 1, 1)
atskaitos=numpy.linspace(0, len(duomenys1['Temperatura']), num=int(len(duomenys1['Temperatura'])) )
plt.plot(atskaitos, duomenys1['Temperatura'],'b')
#plt.xlabel("Valandos, h", fontsize=14)
plt.ylabel("Temperatūra (°C)", fontsize=14)
plt.title('Temperatūra valandomis', fontsize=15)
plt.xlim(0, len(atskaitos))


plt.subplot(2, 1, 2)

rezoliucija_5_min = interpoliacija(duomenys1['Temperatura'], 5)
atskaitos=numpy.linspace(0, len(rezoliucija_5_min), num=len(rezoliucija_5_min))


plt.plot(atskaitos, rezoliucija_5_min,'b')
#plt.xlabel("Minutes", fontsize=14)
plt.ylabel("Temperatūra (°C)", fontsize=14)
plt.title("Temperatūra", fontsize=15)
plt.title('Temperatūra minutėmis (interpoliuota)', fontsize=15)
plt.xlim(0, len(atskaitos))

plt.show()






