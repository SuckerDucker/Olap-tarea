<h1>OLAP Multidimensional con Streamlit</h1>

<p>
Este proyecto es una aplicación web creada con <strong>Streamlit</strong> que permite realizar análisis OLAP 
(Slice, Dice, Roll-up, Drill-down y Pivot) sobre un dataset de ventas. 
</p>

<h2>🛠️ Requisitos</h2>
<pre>
Python 3.9 o superior
streamlit==1.36.0
pandas==2.2.2
openpyxl==3.1.2
</pre>

<h2>📥 Instalación</h2>
<pre>
# Clonar repositorio
git clone https://github.com/SoyRonyVargas/olap-streamlit.git
cd olap-streamlit

# Crear entorno virtual (opcional)
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows

# Instalar dependencias
pip install -r requirements.txt
</pre>

<h2>🚀 Ejecución</h2>
<pre>
streamlit run app.py
</pre>
<p>Abre el enlace que muestra la consola, normalmente <code>http://localhost:8501</code>.</p>

<h2>📊 Uso</h2>
<ol>
  <li>Selecciona cargandl el archivo CSV ventas.csv.</li>
  <li>Aplica filtros para realizar <strong>Slice</strong> o <strong>Dice</strong>.</li>
  <li>Cambia el nivel de agregación para <strong>Roll-up</strong> o <strong>Drill-down</strong>.</li>
  <li>Consulta la tabla dinámica (<strong>Pivot</strong>) y las métricas clave.</li>
  <li>Descarga el archivo Excel generado y cárgalo en Power BI para análisis visual.</li>
</ol>

<h2>📷 Ejemplo de Interfaz</h2>
<p>
<img src="https://via.placeholder.com/800x400?text=Vista+de+la+App+OLAP+Streamlit" alt="Captura de la app">
</p>

<h2>📄 Licencia</h2>
<p>Este proyecto se distribuye bajo la licencia MIT.</p>
