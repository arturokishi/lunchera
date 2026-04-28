# 🍱 Lunch-Era

Rescata comida, alimenta el futuro - Plataforma para reducir el desperdicio de alimentos en México

## 🌟 Características

- 🏪 Restaurantes pueden listar paquetes sorpresa a precio reducido
- 👥 Clientes pueden descubrir y reservar comida cerca de ellos
- 🗺️ Mapa interactivo para encontrar restaurantes
- 📱 PWA (Progressive Web App) - Instalable en dispositivos móviles
- 💚 Diseño moderno con colores magenta y verde

## 🛠️ Tecnologías

- Django 6.0
- SQLite (desarrollo) / PostgreSQL (producción)
- Tailwind CSS
- Leaflet (mapas)
- PWA Service Workers

## 📦 Instalación

```bash
# Clonar repositorio
git clone https://github.com/arturokishi/lunchera.git
cd lunchera

# Crear entorno virtual
python -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate

# Instalar dependencias
pip install -r requirements.txt

# Migrar base de datos
python manage.py migrate

# Crear superusuario
python manage.py createsuperuser

# Ejecutar servidor
python manage.py runserver

# lunchera
