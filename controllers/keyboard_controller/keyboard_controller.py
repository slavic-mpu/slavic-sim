from controller import Robot, Keyboard, Motor

# --- Инициализация ---
robot = Robot()
timestep = int(robot.getBasicTimeStep())
keyboard = Keyboard()
keyboard.enable(timestep)

# --- Инициализация моторов колес ---
# Используется механум-привод для движения вбок
# fl - front left, br - back right, etc.
fl_motor = robot.getDevice('fl_motor')
fr_motor = robot.getDevice('fr_motor')
bl_motor = robot.getDevice('bl_motor')
br_motor = robot.getDevice('br_motor')

motors = [fl_motor, fr_motor, bl_motor, br_motor]
for motor in motors:
    motor.setPosition(float('inf'))
    motor.setVelocity(0.0)

# --- Инициализация моторов манипулятора ---
lift_motor = robot.getDevice('lift_motor')
turntable_motor = robot.getDevice('turntable_motor')
extension_motor = robot.getDevice('extension_motor')

# Начальные позиции и пределы
lift_position = 0.1
LIFT_MIN, LIFT_MAX = -0.05, 1.6
turntable_position = 0.0
extension_position = 0.0
EXT_MIN, EXT_MAX = -0.8, 0.8

lift_motor.setPosition(lift_position)
turntable_motor.setPosition(turntable_position)
extension_motor.setPosition(extension_position)

# --- Инициализация сенсоров ---
front_camera = robot.getDevice('front_camera')
rear_camera = robot.getDevice('rear_camera')
manipulator_camera = robot.getDevice('manipulator_camera')

# Включаем камеры. Это ОБЯЗАТЕЛЬНО, чтобы они начали передавать данные.
front_camera.enable(timestep)
rear_camera.enable(timestep)
manipulator_camera.enable(timestep)

# --- Параметры управления ---
MAX_SPEED = 5.0
LIFT_STEP = 0.05
TURN_STEP = 0.1
EXT_STEP = 0.02

# --- Инструкция по управлению ---
print("--- Управление роботом ---")
print("Движение:")
print("- Стрелки Вверх/Вниз: Вперед/Назад")
print("- Стрелки Влево/Вправо: Поворот на месте")
print("- 'A'/'D': Движение боком (стрейф) Влево/Вправо")
print("Манипулятор:")
print("- 'W'/'S': Поднять/Опустить")
print("- 'Q'/'E': Повернуть платформу")
print("- 'R'/'F': Выдвинуть/Задвинуть захват")
print("-------------------------")

# --- Основной цикл ---
while robot.step(timestep) != -1:
    key = keyboard.getKey()

    # Сброс скоростей
    forward_speed = 0
    strafe_speed = 0 # для движения боком
    rotation_speed = 0

    # --- Обработка нажатий ---
    if key == Keyboard.UP:
        forward_speed = 1
    elif key == Keyboard.DOWN:
        forward_speed = -1
    elif key == Keyboard.LEFT:
        rotation_speed = -1
    elif key == Keyboard.RIGHT:
        rotation_speed = 1
    elif key == ord('A'):
        strafe_speed = -1
    elif key == ord('D'):
        strafe_speed = 1
    
    # --- Управление манипулятором ---
    if key == ord('W'):
        lift_position += LIFT_STEP
    elif key == ord('S'):
        lift_position -= LIFT_STEP
    elif key == ord('Q'):
        turntable_position += TURN_STEP
    elif key == ord('E'):
        turntable_position -= TURN_STEP
    elif key == ord('R'):
        extension_position += EXT_STEP
    elif key == ord('F'):
        extension_position -= EXT_STEP

    # Применение ограничений для манипулятора
    lift_position = max(LIFT_MIN, min(LIFT_MAX, lift_position))
    extension_position = max(EXT_MIN, min(EXT_MAX, extension_position))

    # Установка новых позиций для моторов манипулятора
    lift_motor.setPosition(lift_position)
    turntable_motor.setPosition(turntable_position)
    extension_motor.setPosition(extension_position)

    # --- Расчет скоростей для механум-колес ---
    # Это позволяет двигаться вперед/назад, вбок и поворачивать одновременно
    v_fl = (forward_speed - strafe_speed + rotation_speed) * MAX_SPEED
    v_fr = (forward_speed + strafe_speed + rotation_speed) * MAX_SPEED
    v_bl = (forward_speed + strafe_speed - rotation_speed) * MAX_SPEED
    v_br = (forward_speed - strafe_speed - rotation_speed) * MAX_SPEED
    
    fl_motor.setVelocity(v_fl)
    fr_motor.setVelocity(v_fr)
    bl_motor.setVelocity(v_bl)
    br_motor.setVelocity(v_br)