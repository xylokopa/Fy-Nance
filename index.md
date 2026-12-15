---
---
<style>
  .markdown-body > h1:first-child {
    display: none;
  }
</style>
[← Zurück zur Hauptseite](/)
## 🚀 Projekt 1: Fy-Nance (Mai-Jul.26)
<div align="center">
  <img src="https://github.com/xylokopa/Fy-Nance/blob/main/figur0-3.PNG?raw=true" alt="Titelbild" width="100%">
</div>
* **[Hauptprogramm Börsen-Oszillograph](PY/BOszi_Projekt.py):** Python-Code zur Analyses von Live-Tickern.
* **[Interaktives Jupyter Notebook](IPYNB/Oszi_03n_290626.ipynb):** Einbettung als Notebook.
* **[Streamlit Web-App](fy_nance_app.streamlit.app.py):** Code der interaktiven Live-App.

## 🚀 Projekt 2: Interaktive Live-App (Direkt ausprobieren)
Regler auf der linken Seite, um Zeiträume und das Moving-Average-Fenster anzupassen:
<iframe src="https://fy-nance-app.streamlit.app?embed=true" width="100%" height="700px" style="border: 1px solid #ccc; border-radius: 8px"></iframe>
### Dokumentation & Analysen
* 📄 [Python-Script-Dokumentation (PDF)](PDF/BOszi_03.pdf)
* 📊 [PCA-Ressourcen & Theorie zur Hauptkomponentenanalyse (PDF)](PDF/PCA-Data-ressources.pdf)
Auszug der berechneten Statistiken aus dem Projekt:
![Statistische Auswertung](PNG/STATISTICS.PNG)
----------------------------------------------------------------------------------------------

## 🚀 Projekt 3: Numerik (Okt.26)
<div align="center">
  <img src="https://github.com/xylokopa/Fy-Nance/blob/main/Kepler-Runge-Kutta.PNG?raw=true" alt="Titelbild" width="100%">
</div>
* 📄 [Keplersche Fassregel und Runge-Kutta (PDF)](Kepler-Runge-Kutta.pdf)
### Python-Programme zur PDF
* **[Kepler-Runge-Kutta Demo mit Grafik](Dolia_RK4_01.py):** Python-Code von der Fass-Regel zu RK4
* **[Kepler-Runge-Kutta RK4-Fehler-Test](Dolia_RK4_02.py):** Python-Code Einfluss der Schrittweite

## 🚀 Projekt 4: der numerische Albatross (Nov.26)
<div align="center">
  <img src="https://github.com/xylokopa/Fy-Nance/blob/main/albatros-a-bec-jaune.PNG?raw=true" alt="Titelbild" width="100%">
</div>
* 📄 [From 2D Airplane ODE via IPOPT-Solver to Dynamic Soaring (PDF)](NOC_Ex.5-2_2Dglider.pdf)
### Python-Programme zur PDF
* **[2D Airplane ODE with Terminal constraints](2dim-glider_EX5-2d_terminal.py):** Airplane ODE & IPOPT optimize gliding
* **[2D Airplane ODE with Path constraints](2dim-glider_EX5-2d_path.py):** Airplane ODE & IPOPT optimize landing
* **[2D Airplane ODE with Periodicity constraints](2dim-DynaSoar_CycleN190.py):** Airplane ODE & IPOPT optimize dynasoaring

## 🚀 Projekt 5: vom 2D-Albatross zum 3D-Lilienthal (Dez.26)
<div align="center">
  <img src="https://github.com/xylokopa/Fy-Nance/blob/main/Lilienthal_in_flight.PNG?raw=true" alt="Titelbild" width="100%">
</div>
* 📄 [From 2D-Albatross to 3D-Lilienthal (PDF)](Lilienthal.pdf)
### Python-Programme zur PDF
* **[2D Glider ODE with Periodicity constraints](Lilienthal_04c_SSRK4-myglider_ode.py):** 2D my_glider_ode
* **[3D Glider ODE with Periodicity constraints](Lilienthal_3D_myglider_ode.py):** 3D my_glider_ode

----------------------------------------------------------------------------------------------
## 🚀 Projekt 6: Flugauswertung mit Leaflet (Jan.27)

### Phase 1: Flugdaten ausbauen
* **Status:** Vorbereitet (GPX-Rohdaten aus St-Auban/Hangwindsegeln Authon/Auribeau aus den Jahren 2012 und 2015).
* **Nächster Schritt:** XML-Struktur als Flugdaten-Tabelle mit Zeilenzähler.
* **Übergabeparameter:** `[Zeilennummer] -> [lon_x, lat_y, ele_z, time_t]`.

### Phase 2: Gelände einbeziehen
* **Status:** Mathematische Grundidee : Einbettung eines einfachen Geländemodells
* **Leitlinie:** Umrechnung Erdkrümmung und Längengrad-Stauchung in einen euklidischen XYZ-Koordinatenquader 
                 mittels dimensionsloser Abszissen-Anpassung: x.cos(lat)
* **Ziel:** Projektion der Flugspur in ein anschauliches, händisch skalierbares 3D-Schrägbilddiagramm ohne "Heavy Rendering".

### Phase 3: Wechselwirkung von Wind und Gelände zwischen null und abstandsabhängig
* **Paradigma:** "Melken" eines Hangwindes bzw. einer Wellenkamm-Linie unter 45°.
* **Mathematischer Ansatz:** Lineare Approximation (evtl. auch 2.ten Grades) des Gelände-Netzes ( à la Cavalieri geschichtet  ). 
* **Steuergrössen:** Bewegung in x- bzw. y-Richtung entspr. in der Realität entstandener Flugdaten 
* **Zustandsänderung:** Resultierendes Steigen in z-Richtung vor der Felswand (bzw. über der Wasseroberfläche) bei abstandsabhängig
                        gedämpftem Aufwind der sich bei Annäherung ans Geländenetz annulliert 
                     
### Phase 4: Gespeicherte reale Flugbahnen mit rechnerisch modellierten einander gegenüber stellen
* **Zeitraum:** Jan/Feb 2027.
* **Ziel:** Einsatz von Python,um bei vorgegebener xy-Flugspur mit im einfachsten Modell zumindest konstanter Gleitzahl von Ort zu Ort 
            die geschätzte nächste Flugposition mit der tatsächlich beobachteten zu vergleichen und abzugleichen.Modellverfeinerung mit
            übergang zu einer variablen Gleitzahl anhand geeignet zu definierender variabler Parameter und deren Implementierung...

### 🎮 Interaktiver Flugdaten-Auswertungstests zum Üben 
Hier kannst du die Flugdaten der darunter verlinkten videos in den Diagrammen mit der Maus abfahren. 

<iframe src="Auswertung01.html" width="100%" height="700px" style="border: 1px solid #ccc; border-radius: 8px"></iframe>

<div align="center">
  <img src="https://github.com/xylokopa/Fy-Nance/blob/main/Authon_01.PNG?raw=true" alt="Titelbild" width="100%">
</div>

<center><iframe width="900" height="675" src="https://www.youtube-nocookie.com/embed/23Xh0o5LPak" allow="autoplay"></iframe></center>

<iframe src="Auswertung02.html" width="100%" height="700px" style="border: 1px solid #ccc; border-radius: 8px"></iframe>

<center><iframe width="900" height="675" src="https://www.youtube-nocookie.com/embed/OXInR2Cl6a0" allow="autoplay"></iframe></center>

# 📈 Xylokopa's Github 
[← Zurück zur Hauptseite](/)
---index_Fy_14-12-26.md...*

