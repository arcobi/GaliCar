import os

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'GaliCar.settings')

from GaliCar.routing import application
