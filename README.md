# Limpieza de Datos Titanic

Proyecto de la materia de Inteligencia Artificial: limpieza, análisis exploratorio, feature engineering y modelado del dataset del Titanic, con una app web en Flask para comparar modelos y hacer predicciones.

## Objetivo

Predecir si un pasajero del Titanic **sobrevivió** (`Survived`: 0 = no, 1 = sí) a partir de sus datos (clase, sexo, edad, familiares a bordo, tarifa y puerto de embarque), usando el dataset clásico del Titanic.

## Tecnologías

- Python 3.11.9
- pandas, numpy
- scikit-learn, joblib
- Flask
- gunicorn (producción)
- Jupyter, matplotlib, seaborn (notebooks)
- Render (deploy)

## Estructura del proyecto

```
├── data/
│   ├── titanic.csv                 # Dataset crudo
│   ├── titanic_clean.csv           # Dataset limpio (lo usan train.py y app.py)
│   └── titanic_clean_encoded.csv   # Dataset limpio y codificado
├── clean.ipynb                     # 1. Limpieza de datos
├── EDA.ipynb                       # 2. Análisis exploratorio
├── feature_engineering.ipynb       # 3. Feature engineering
├── train.ipynb                     # 4. Entrenamiento (versión notebook)
├── train.py                        # Entrenamiento por script: genera los .joblib
├── model_rf.joblib                 # Pipeline Random Forest
├── model_lr.joblib                 # Pipeline Regresión Logística
├── app.py                          # App Flask
├── templates/index.html            # Dashboard
├── static/                         # app.js y style.css
├── requirements.txt                # Dependencias de la app
├── runtime.txt                     # Versión de Python para el deploy
├── Procfile                        # Comando de arranque con gunicorn
└── render.yaml                     # Configuración de Render
```

**Orden de ejecución de los notebooks:**

1. `clean.ipynb` → limpia `titanic.csv`
2. `EDA.ipynb` → explora los datos limpios
3. `feature_engineering.ipynb` → prepara las variables
4. `train.ipynb` (o `python train.py`) → entrena y guarda los modelos

## Instalación

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Uso

Si no existen los archivos `.joblib`, entrénalos primero:

```powershell
python train.py
```

Levanta la app:

```powershell
python app.py
```

Abre <http://localhost:5000>. El puerto se puede cambiar con la variable de entorno `PORT`, y `FLASK_DEBUG=1` activa el modo debug.

**Endpoints:**

| Método | Ruta       | Descripción                                             |
|--------|------------|---------------------------------------------------------|
| GET    | `/`        | Dashboard con métricas de ambos modelos                 |
| POST   | `/predict` | Predicción y probabilidad de supervivencia (JSON o form) |
| GET    | `/health`  | Estado de la app y modelos cargados                     |

Ejemplo de `/predict`:

```powershell
curl.exe -X POST http://localhost:5000/predict -H "Content-Type: application/json" -d '{\"Pclass\":1,\"Sex\":\"female\",\"Age\":29,\"SibSp\":0,\"Parch\":0,\"Fare\":100,\"Embarked\":\"C\"}'
```

### Deploy en Render

`render.yaml` instala dependencias, ejecuta `train.py` durante el build y arranca la app con:

```
gunicorn app:app --bind 0.0.0.0:$PORT
```

## Modelos

Ambos son pipelines de scikit-learn (preprocesamiento + clasificador) entrenados con un split 80/20 estratificado (`random_state=42`).

| Modelo              | Archivo           | Configuración                              |
|---------------------|-------------------|--------------------------------------------|
| Random Forest       | `model_rf.joblib` | `n_estimators=100`, `max_depth=6`          |
| Regresión Logística | `model_lr.joblib` | `max_iter=1000`                            |

**Features:** `Pclass`, `Sex`, `Age`, `SibSp`, `Parch`, `Fare`, `Embarked`

**Preprocesamiento:**
- Numéricas (`Pclass`, `Age`, `SibSp`, `Parch`, `Fare`) → `StandardScaler`
- Categóricas (`Sex`, `Embarked`) → `OneHotEncoder`

El dashboard muestra accuracy, precision, recall y matriz de confusión de cada modelo sobre el conjunto de prueba.
