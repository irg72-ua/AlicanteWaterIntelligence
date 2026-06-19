# Usa una imagen ligera de Python 3.10
FROM python:3.10-slim

# Evita que Python genere archivos .pyc y fuerza salida sin buffering a consola
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Instala dependencias del sistema necesarias
RUN apt-get update && apt-get install -y \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Establece el directorio de trabajo
WORKDIR /app

# Copia e instala requirements
COPY docker/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Fix SHAP + XGBoost 2.x: base_score como '[7.6E3]' → strip brackets antes de float()
RUN python -c "\
import shap, os; \
path = os.path.join(os.path.dirname(shap.__file__), 'explainers', '_tree.py'); \
f = open(path); code = f.read(); f.close(); \
code = code.replace(\
'float(learner_model_param[\"base_score\"])', \
'float(str(learner_model_param[\"base_score\"]).strip(\"[]\"))'); \
f = open(path, 'w'); f.write(code); f.close(); \
print('SHAP parcheado OK')"

# Copia el resto del proyecto al contenedor
COPY . .

# Comando por defecto para arrancar la orquestación
CMD ["python", "scripts/ejecutar_AWI.py"]
