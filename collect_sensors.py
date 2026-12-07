import serial
import os
import time
import mysql.connector

# Параметры Arduino
arduino_port = os.getenv('ARDUINO_PORT', 'COM3')
baud_rate = int(os.getenv('ARDUINO_BAUD', '9600'))

# Подключение к базе данных MySQL
db_connection = mysql.connector.connect(
    host=os.getenv('MYSQL_HOST', '127.0.0.1'),
    user=os.environ['MYSQL_USER'],
    password=os.environ['MYSQL_PASSWORD'],
    database=os.environ['MYSQL_DATABASE']
)

# Создание курсора для выполнения запросов
cursor = db_connection.cursor()

# Подключение к Arduino
ser = serial.Serial(arduino_port, baud_rate)
time.sleep(2)  # Дадим Arduino время на инициализацию

def read_arduino_data(ser):
    data = {}
    while True:
        line = ser.readline().decode('utf-8', errors='ignore').strip()
        if line:
            key, value = line.split("=")
            data[key] = int(value)
        if len(data) == 7:
            break
    return data

# Получаем данные с Arduino
arduino_data = read_arduino_data(ser)

# Проверяем и сохраняем данные DHT11
if 'temperature1' in arduino_data and 'humidity1' in arduino_data:
    query_dht11 = "INSERT INTO dht11_data (sensor_number, humidity, temperature) VALUES (1, %s, %s)"
    cursor.execute(query_dht11, (arduino_data['humidity1'], arduino_data['temperature1']))
    db_connection.commit()

if 'temperature2' in arduino_data and 'humidity2' in arduino_data:
    query_dht11 = "INSERT INTO dht11_data (sensor_number, humidity, temperature) VALUES (2, %s, %s)"
    cursor.execute(query_dht11, (arduino_data['humidity2'], arduino_data['temperature2']))
    db_connection.commit()

# Проверяем и сохраняем данные для влажности почвы
if 'soil_moisture1' in arduino_data and 'soil_moisture2' in arduino_data and 'soil_moisture3' in arduino_data:
    query_soil_moisture = "INSERT INTO soil_moisture (sensor1, sensor2, sensor3) VALUES (%s, %s, %s)"
    cursor.execute(query_soil_moisture, (arduino_data['soil_moisture1'], arduino_data['soil_moisture2'], arduino_data['soil_moisture3']))
    db_connection.commit()

# Выводим значения на экран (для отладки)
print("Данные c первого датчика DHT11 - Влажность:", arduino_data.get('humidity1', 'N/A'), "%, Температура:", arduino_data.get('temperature1', 'N/A'), "°C")
print("Данные с второго датчика DHT11 - Влажность:", arduino_data.get('humidity2', 'N/A'), "%, Температура:", arduino_data.get('temperature2', 'N/A'), "°C")
print("Значение почвы №1:", arduino_data.get('soil_moisture1', 'N/A'))
print("Значение почвы №2:", arduino_data.get('soil_moisture2', 'N/A'))
print("Значение почвы №3:", arduino_data.get('soil_moisture3', 'N/A'))
