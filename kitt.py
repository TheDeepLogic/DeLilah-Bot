import globals
from machine import Pin,UART,SPI,PWM
from time import sleep, ticks_us, ticks_diff
import random
import math
import re
import micropython
import matrix as max7219
from neopixel import Neopixel
#import _thread as th

#DISPLAYING A LIGHT INDICATING BATTERY CHECK AS EARLY AS POSSIBLE
LOG_COUNT = 0
spi = SPI(0, baudrate=10000000, polarity=1, phase=0, sck=Pin(6), mosi=Pin(7))
ss = Pin(9, Pin.OUT)
DISPLAY = max7219.Matrix8x8(spi, ss, 1)
DISPLAY.brightness(10) #1-15
DISPLAY.fill(0)
for PIXEL in globals.FACE_BATTERY:
    DISPLAY.pixel(PIXEL[0],PIXEL[1],1)
DISPLAY.show()
uart = UART(0,9600)
LMOTOR_PIN1=Pin(11,Pin.OUT)
LMOTOR_PIN2=Pin(12,Pin.OUT)
RMOTOR_PIN1=Pin(13,Pin.OUT)
RMOTOR_PIN2=Pin(10,Pin.OUT)
LMOTOR_PWM=PWM(Pin(26))
RMOTOR_PWM=PWM(Pin(27))
LMOTOR_PWM.freq(1000)
RMOTOR_PWM.freq(1000)
BUZZER = PWM(Pin(28))
NECHO=Pin(4,Pin.IN)  
NTRIG=Pin(5,Pin.OUT)
NWECHO=Pin(14,Pin.IN)  
NWTRIG=Pin(15,Pin.OUT)
SECHO=Pin(18,Pin.IN)  
STRIG=Pin(19,Pin.OUT)
NEECHO=Pin(2,Pin.IN)  
NETRIG=Pin(3,Pin.OUT)
STRIP = Neopixel(38, 0, 17, "GRB")
DUTY_CYCLE_PERCENTAGE = 60
DUTY16 = int((65025/100)*DUTY_CYCLE_PERCENTAGE)
LMOTOR_PWM.duty_u16(0)
RMOTOR_PWM.duty_u16(0)
micropython.mem_info()

class KITT:
    def Bluetooth():
        if uart.any():
            COMMAND = uart.read(64)
            OUTPUT = ''
            COMMAND_VALUES = []
            try:
                for i in range(0,7):
                    COMMAND_VALUES.append(int(COMMAND[i]))
                if COMMAND_VALUES == globals.UP:
                    OUTPUT = 'You pressed up.'
                    globals.COMMAND_CHAIN.append(COMMAND_VALUES)
                    if globals.SLOW_MODE: 
                        KITT.Motors.N(globals.CHASSIS_TRAVEL_DURATION,globals.SPEED)
                        KITT.Motors.Stop()
                    else:
                        KITT.Motors.N(-1,globals.SPEED)
                elif COMMAND_VALUES == globals.DOWN:
                    OUTPUT = 'You pressed down.'
                    globals.COMMAND_CHAIN.append(COMMAND_VALUES)
                    if globals.SLOW_MODE: 
                        KITT.Motors.S(globals.CHASSIS_TRAVEL_DURATION,globals.SPEED)
                        KITT.Motors.Stop()
                    else:
                        KITT.Motors.S(-1,globals.SPEED)
                elif COMMAND_VALUES == globals.LEFT:
                    OUTPUT = 'You pressed left.'
                    globals.COMMAND_CHAIN.append(COMMAND_VALUES)
                    STEPS = 2
                    SECONDS = (globals.CHASSIS_FULL_TURN/8) * STEPS
                    if globals.SLOW_MODE:
                        KITT.Motors.RotateLeft(SECONDS)
                        KITT.Motors.Stop()
                    else:
                        KITT.Motors.RotateLeft(0.1)
                elif COMMAND_VALUES == globals.RIGHT:
                    OUTPUT = 'You pressed right.'
                    globals.COMMAND_CHAIN.append(COMMAND_VALUES)
                    STEPS = 2
                    SECONDS = (globals.CHASSIS_FULL_TURN/8) * STEPS
                    if globals.SLOW_MODE:
                        KITT.Motors.RotateRight(SECONDS)
                        KITT.Motors.Stop()
                    else:
                        KITT.Motors.RotateRight(0.1)
                elif COMMAND_VALUES == globals.SELECT:
                    OUTPUT = 'You pressed select.'
                    globals.COMMAND_CHAIN = []
                    globals.COMMAND_CHAIN.append(COMMAND_VALUES)
                    KITT.Music.Jabber()
                elif COMMAND_VALUES == globals.START:
                    OUTPUT = 'You pressed start.'
                    globals.COMMAND_CHAIN.append(COMMAND_VALUES)
                    KITT.Motors.Stop()
                    KITT.Music.Jabber()
                    if globals.DRIVE_MODE == 'MANUAL':
                        globals.DRIVE_MODE = 'FIREFLY'
                    else:
                        globals.DRIVE_MODE = 'MANUAL'
                elif COMMAND_VALUES == globals.TRIANGLE:
                    OUTPUT = 'You pressed the triangle.'
                    globals.COMMAND_CHAIN.append(COMMAND_VALUES)
                    KITT.Music.Jabber()
                elif COMMAND_VALUES == globals.CROSS:
                    OUTPUT = 'You pressed the cross.'
                    globals.COMMAND_CHAIN.append(COMMAND_VALUES)
                    KITT.Music.Jabber()
                elif COMMAND_VALUES == globals.SQUARE:
                    OUTPUT = 'You pressed the square.'
                    globals.COMMAND_CHAIN.append(COMMAND_VALUES)
                    KITT.Motors.Stop()
                    if globals.SLOW_MODE: KITT.Music.Jabber()
                elif COMMAND_VALUES == globals.CIRCLE:
                    OUTPUT = 'You pressed the circle.'
                    globals.COMMAND_CHAIN.append(COMMAND_VALUES)
                    KITT.Music.Jabber()
                try:
                    if globals.COMMAND_CHAIN == globals.SLOW_MODE_TOGGLE:
                        globals.COMMAND_CHAIN = []
                        if globals.SLOW_MODE:
                            KITT.Motors.Stop()
                            globals.MAXIMUM_SPEED = 100
                            globals.SPEED = 100
                            globals.SLOW_MODE = False
                            OUTPUT = OUTPUT + ' Careful Mode Deactivated.'
                            KITT.Music.PlaySong(globals.SONG_MVIC,globals.DELAY_MVIC)
                        else:
                            KITT.Motors.Stop()
                            globals.MAXIMUM_SPEED = 70
                            globals.SPEED = 65
                            globals.SLOW_MODE = True
                            OUTPUT = OUTPUT + ' Careful Mode Activated.'
                            KITT.Music.PlaySong(globals.SONG_MARIO,globals.DELAY_MARIO)
                    if len(globals.COMMAND_CHAIN) > 4:
                        globals.COMMAND_CHAIN = []
                except Exception as e:
                    pass
            except Exception as e:
                OUTPUT = 'Error processing Bluetooth data: ' + str(e)
                pass
            if OUTPUT != '' and OUTPUT != 'You pressed start.':
                globals.DRIVE_MODE = 'MANUAL'
            if OUTPUT != '':
                KITT.Log(OUTPUT)
    
    def Log(STATEMENT):
        global LOG_COUNT
        LOG_COUNT = LOG_COUNT + 1
        prefix = str(LOG_COUNT) + ' '*(8-len(str(LOG_COUNT)))
        output = str(str(prefix) + ' ' + str(STATEMENT))
        print(output)
        uart.write(str(output+ '\n\r').encode('utf-8'))
        
    def Sonar(trig,echo):
        try:
            trig.high()  
            sleep(0.00001)     
            trig.low()  
            while echo.value()==False:  
                st=ticks_us()  
            while echo.value()==True:  
                sto=ticks_us()  
            tt=sto-st
            dis=(0.031594*tt)/2
            dis = dis*0.393700787 #CONVERT CM TO INCHES
        except:
            dis = 0
        return dis
        
    def Face(STATEMENT):
        if 'MESSAGE:' in STATEMENT and '::::' in STATEMENT:
            KITT.Log("I'm scrolling text on my display that reads " + str(STATEMENT).replace('MESSAGE:','').split("::::")[0] + ". It will scroll for " + str(STATEMENT).split("::::")[1] + " second(s) at most.")
        if STATEMENT == '@':
            DISPLAY.fill(0)
            KITT.Face("O")
            DISPLAY.show()
            sleep(0.5)
            DISPLAY.fill(0)
            KITT.Face("(")
            DISPLAY.show()
            sleep(0.25)
        elif STATEMENT == 'p':
            KITT.FacePixelSet(globals.FACE_P)
        elif STATEMENT == 'O':
            KITT.FacePixelSet(globals.FACE_O)
        elif STATEMENT == '(':
            KITT.FacePixelSet(globals.FACE_S)
        elif STATEMENT == '\\':
            KITT.FacePixelSet(globals.FACE_L)
        elif STATEMENT == '/':
            KITT.FacePixelSet(globals.FACE_R)
        elif STATEMENT == 'EMPTY BATTERY':
            KITT.FacePixelSet(globals.FACE_BATTERY)
        elif 'MESSAGE:' in STATEMENT:
            SCROLLING_MESSAGE = str(STATEMENT).replace('MESSAGE:','').split('::::')[0]
            DURATION = int(str(STATEMENT).split('::::')[1])
            length = len(SCROLLING_MESSAGE)
            column = (length * 8)
            DISPLAY.fill(0)
            DISPLAY.show()
            START_TICK = ticks_us()
            if DURATION > 0:
                while ticks_diff(ticks_us(), START_TICK) < (DURATION * 1000000):
                    for x in range(32, -column, -1):
                        DISPLAY.fill(0)
                        DISPLAY.text(SCROLLING_MESSAGE ,x,0,1)
                        DISPLAY.show()
                        sleep(0.05)
            else:
                for x in range(32, -column, -1):
                    DISPLAY.fill(0)
                    DISPLAY.text(SCROLLING_MESSAGE ,x,0,1)
                    DISPLAY.show()
                    sleep(0.05)
        else:
            DISPLAY.fill(0)
            DISPLAY.text(STATEMENT,0,0,1)
            DISPLAY.show()

    def FacePixelSet(PIXEL_LIST):
        DISPLAY.fill(0)
        for SET in PIXEL_LIST:
            try:
                DISPLAY.pixel(SET[0],SET[1],1)
            except Exception as e:
                KITT.Log("Error setting pixels: " + str(e))
        DISPLAY.show()

    def Actions(ACTION):
        KITT.Log(globals.HEADER + "I'm " + str(ACTION) + ".")
        if ACTION == 'initializing':
            CHANCE = random.randint(1,2)
            if CHANCE == 1:
                KITT.Face("MESSAGE:/\\/\\/\\::::1")
                KITT.Face("@")
                KITT.Music.PlaySong(globals.SONG_NOKIA,globals.DELAY_NOKIA)
                STEPS = 2
                SECONDS = (globals.CHASSIS_FULL_TURN/8) * STEPS
                KITT.Lights.Firefly()
                KITT.Motors.RotateRight(SECONDS)
                KITT.Motors.Stop()
                KITT.Face("\\")
                KITT.Lights.Firefly()
                sleep(1)
                KITT.Motors.RotateLeft(SECONDS)
                KITT.Motors.Stop()
                sleep(1)
                KITT.Music.PlaySong(globals.SONG_GRUMBLE,globals.DELAY_GRUMBLE)
                KITT.Face("\\")
                KITT.Lights.Firefly()
                STEPS = 2
                SECONDS = (globals.CHASSIS_FULL_TURN/8) * STEPS
                KITT.Face("/")
                KITT.Lights.Firefly()
                KITT.Motors.RotateLeft(SECONDS)
                KITT.Motors.Stop()
                sleep(0.2)
                KITT.Motors.RotateRight(SECONDS)
                KITT.Motors.Stop()
                KITT.Lights.FullFirefly(globals.MINT)
                sleep(2.25)
                KITT.Face("@")
                sleep(0.25)
                KITT.Music.PlaySong(globals.SONG_MVIC,globals.DELAY_MVIC)
                KITT.Face("@")
                KITT.FindPath()
            elif CHANCE == 2:
                KITT.Face("MESSAGE:/\\/\\/\\::::1")
                KITT.Music.PlaySong(globals.SONG_HELLO,globals.DELAY_HELLO)
                KITT.Face("(")
                STEPS = 2
                SECONDS = (globals.CHASSIS_FULL_TURN/8) * STEPS
                KITT.Motors.RotateRight(SECONDS)
                KITT.Motors.Stop()
                sleep(0.2)
                KITT.Motors.RotateLeft(SECONDS)
                KITT.Motors.Stop()
                KITT.Lights.RealisticFirefly((255,255,255))
                sleep(1)
                KITT.Face("/")
                sleep(1)
                KITT.Music.PlaySong(globals.SONG_GRUMBLE,globals.DELAY_GRUMBLE)
                KITT.Motors.RotateLeft(SECONDS)
                KITT.Motors.Stop()
                sleep(0.2)
                KITT.Motors.RotateRight(SECONDS)
                KITT.Motors.Stop()
                COLOR = globals.COLORS_RGB_RAINBOW[random.randint(0,len(globals.COLORS_RGB_RAINBOW)-1)]
                while COLOR == globals.GREEN:
                    COLOR = globals.COLORS_RGB_RAINBOW[random.randint(0,len(globals.COLORS_RGB_RAINBOW)-1)]
                KITT.Lights.RealisticFirefly(COLOR)
                sleep(0.75)
                KITT.Face("/")
                sleep(0.75)
                KITT.Motors.RotateRight(SECONDS)
                KITT.Motors.Stop()
                sleep(0.2)
                KITT.Motors.RotateLeft(SECONDS)
                KITT.Motors.Stop()
                COLOR = globals.COLORS_RGB_RAINBOW[random.randint(0,len(globals.COLORS_RGB_RAINBOW)-1)]
                while COLOR == globals.GREEN:
                    COLOR = globals.COLORS_RGB_RAINBOW[random.randint(0,len(globals.COLORS_RGB_RAINBOW)-1)]
                KITT.Lights.RealisticFirefly(COLOR)
                sleep(0.5)
                KITT.Face("\\")
                sleep(0.5)
                KITT.Music.PlaySong(globals.SONG_GRUMBLE,globals.DELAY_GRUMBLE)
                KITT.Motors.RotateLeft(SECONDS)
                KITT.Motors.Stop()
                sleep(0.2)
                KITT.Motors.RotateRight(SECONDS)
                KITT.Motors.Stop()
                KITT.Lights.FullFirefly(globals.MINT)
                KITT.Face("@")
                sleep(1)
                KITT.Face("@")
                sleep(1)
                KITT.Lights.Wave()
                KITT.FindPath()
            globals.ACTION_TICK = ticks_us()
        elif ACTION == 'moving north':
            KITT.Face("(")
            KITT.Lights.ProgressiveWave()
        elif ACTION == 'moving northwest':
            KITT.Face("/")
            KITT.Lights.ProgressiveGradient(500)
            STRIP.rotate_right(4)
        elif ACTION == 'moving northeast':
            KITT.Face("\\")
            KITT.Lights.ProgressiveGradient(500)
            STRIP.rotate_left(4)
        elif ACTION == 'moving west':
            KITT.Face('/')
            KITT.Lights.ProgressiveWave()
            STRIP.rotate_right(1)
        elif ACTION == 'moving east':
            KITT.Face('\\')
            KITT.Lights.ProgressiveWave()
            STRIP.rotate_left(1)
        elif ACTION == 'turning around':
            #KITT.Lights.Rainbow()
            KITT.Face("p")
            KITT.Lights.ProgressiveWave()
            #KITT.Music.PlaySong(globals.SONG_GRUMBLE,globals.DELAY_GRUMBLE)
            KITT.Lights.RealisticFirefly(globals.MINT)
        elif ACTION == 'rotating left':
            KITT.Face('/')
            STRIP.rotate_left(2)
        elif ACTION == 'rotating right':
            KITT.Face('\\')
            STRIP.rotate_right(2)
        elif ACTION == 'stopping':
            KITT.Face('O')
            KITT.Lights.RealisticFirefly(globals.MINT)
        elif ACTION == 'surveying the land':
            KITT.Face("(")
            for i in range(10):
                KITT.Lights.ProgressiveGradient(1500)
            KITT.Lights.RealisticFirefly(globals.MINT)
            KITT.Music.PlaySong(globals.SONG_GRUMBLE,globals.DELAY_GRUMBLE)
            #KITT.Music.Jabber()
        elif ACTION == 'shuffling lights and music':
            KITT.Motors.Stop()
            try:
                SONGS = [globals.SONG_TETRIS,globals.SONG_MVIC,globals.SONG_TSTRUCK,globals.SONG_COP,globals.SONG_XMAS,globals.SONG_ODE,globals.SONG_LAMB,globals.SONG_TNG,globals.SONG_STARWARS,globals.SONG_NOKIA,globals.SONG_TEAPOT,globals.SONG_BELIEVIN,globals.SONG_WHISTLE,globals.SONG_BEATIT,globals.SONG_MOUNTAIN,globals.SONG_LION,globals.SONG_MARIO,globals.SONG_BEAUTY,globals.SONG_HELLO,globals.SONG_THINKING,globals.SONG_PUZZLED,globals.SONG_AUDLANG,globals.SONG_PIRATE,globals.SONG_TWINKLE,globals.SONG_UNKNOWN,globals.SONG_EASTWOOD,globals.SONG_ALADDIN,globals.SONG_ROCKYOU,globals.SONG_LETITGO]
                DELAYS = [globals.DELAY_TETRIS,globals.DELAY_MVIC,globals.DELAY_TSTRUCK,globals.DELAY_COP,globals.DELAY_XMAS,globals.DELAY_ODE,globals.DELAY_LAMB,globals.DELAY_TNG,globals.DELAY_STARWARS,globals.DELAY_NOKIA,globals.DELAY_TEAPOT,globals.DELAY_BELIEVIN,globals.DELAY_WHISTLE,globals.DELAY_BEATIT,globals.DELAY_MOUNTAIN,globals.DELAY_LION,globals.DELAY_MARIO,globals.DELAY_BEAUTY,globals.DELAY_HELLO,globals.DELAY_THINKING,globals.DELAY_PUZZLED,globals.DELAY_AUDLANG,globals.DELAY_PIRATE,globals.DELAY_TWINKLE,globals.DELAY_UNKNOWN,globals.DELAY_EASTWOOD,globals.DELAY_ALADDIN,globals.DELAY_ROCKYOU,globals.DELAY_LETITGO]
                LIGHT_PATTERNS = ['RandomColorFlashRainbow','FireflyRainbow','SmoothRainbow','Rainbow','FlashRainbow','Wave','Fill','Gradient','Firefly','RealisticFirefly']
                MOTOR_PATTERNS = ['Shake','Rattle','Roll']
                PICKED_SONG = random.randint(0,len(SONGS)-1)
                SECOND_SONG = random.randint(0,len(SONGS)-1)
                while(SECOND_SONG == PICKED_SONG):
                    SECOND_SONG = random.randint(0,len(SONGS)-1)
                PICKED_LIGHT_PATTERN = random.randint(0,len(LIGHT_PATTERNS)-1)
                PICKED_MOTOR_PATTERN = random.randint(0,len(MOTOR_PATTERNS)-1)
                PLAY_SONG = random.randint(1,2)
                SECOND_SONG_DIFFERENT = random.randint(1,2)
                TIMES_TO_PLAY_SONG = random.randint(1,2)
                PLAY_PATTERN = random.randint(1,2)
                TURN_MOTORS = random.randint(1,3)
                if sum(DELAYS[PICKED_SONG]) > 8:
                        SECOND_SONG_DIFFERENT = 1
                elif sum(DELAYS[PICKED_SONG]) < 8:
                    if TURN_MOTORS != 1:
                        TURN_MOTORS = random.randint(1,2)
                if PLAY_SONG != 1 and PLAY_PATTERN != 1 and TURN_MOTORS != 1:
                    TURN_MOTORS = 1
                    PLAY_SONG = 1
                if SONGS[PICKED_SONG] == globals.SONG_ROCKYOU:
                    if PLAY_SONG == 1:
                        TURN_MOTORS = 1
                        SECOND_SONG_DIFFERENT = 2
                        TIMES_TO_PLAY_SONG = 2
                ACTION_STRING = ""
                if PLAY_SONG == 1:
                    ACTION_STRING = ACTION_STRING + '\n               Play a song.'
                if PLAY_PATTERN == 1:
                    ACTION_STRING = ACTION_STRING + '\n               Twinkle my lights.'
                if TURN_MOTORS == 1:
                    ACTION_STRING = ACTION_STRING + '\n               Dance a bit.'
                if ACTION_STRING == "": ACTION_STRING = "Do nothing."
                KITT.Log('I\'ve decided I will:' + str(ACTION_STRING))
                KITT.Face("@")
                if TURN_MOTORS == 1:
                    MOTOR_PATTERN = MOTOR_PATTERNS[PICKED_MOTOR_PATTERN]
                    if MOTOR_PATTERN == 'Shake':
                        STEPS = 1
                        SECONDS = (globals.CHASSIS_FULL_TURN/8) * STEPS
                        KITT.Motors.RotateRight(SECONDS)
                        KITT.Motors.Stop()
                    elif MOTOR_PATTERN == 'Rattle':
                        STEPS = 2
                        SECONDS = (globals.CHASSIS_FULL_TURN/8) * STEPS
                        KITT.Motors.RotateRight(SECONDS)
                        KITT.Motors.Stop()
                    elif MOTOR_PATTERN == 'Roll':
                        STEPS = 4
                        SECONDS = (globals.CHASSIS_FULL_TURN/8) * STEPS
                        KITT.Motors.RotateRight(SECONDS)
                        KITT.Motors.Stop()
                if PLAY_SONG == 1:
                    try:
                        KITT.Music.PlaySong(SONGS[PICKED_SONG],DELAYS[PICKED_SONG])
                    except Exception as e:
                        KITT.Log("Error playing note: " + str(e))
                if TURN_MOTORS == 1:
                    MOTOR_PATTERN = MOTOR_PATTERNS[PICKED_MOTOR_PATTERN]
                    if MOTOR_PATTERN == 'Shake':
                        STEPS = 1
                        SECONDS = (globals.CHASSIS_FULL_TURN/8) * STEPS
                        KITT.Motors.RotateLeft(SECONDS)
                        KITT.Motors.Stop()
                    elif MOTOR_PATTERN == 'Rattle':
                        STEPS = 2
                        SECONDS = (globals.CHASSIS_FULL_TURN/8) * STEPS
                        KITT.Motors.RotateLeft(SECONDS)
                        KITT.Motors.Stop()
                    elif MOTOR_PATTERN == 'Roll':
                        STEPS = 4
                        SECONDS = (globals.CHASSIS_FULL_TURN/8) * STEPS
                        KITT.Motors.RotateLeft(SECONDS)
                        KITT.Motors.Stop()
                if PLAY_SONG == 1 and TIMES_TO_PLAY_SONG == 2:
                    if TURN_MOTORS != 1:
                        KITT.Face("@")
                    if SECOND_SONG_DIFFERENT == 1:
                        KITT.Music.PlaySong(SONGS[SECOND_SONG],DELAYS[SECOND_SONG])
                    else:
                        KITT.Music.PlaySong(SONGS[PICKED_SONG],DELAYS[PICKED_SONG])
                if PLAY_PATTERN == 1:
                    LIGHT_PATTERN = LIGHT_PATTERNS[PICKED_LIGHT_PATTERN]
                    TIMES_TO_PLAY_LIGHT_PATTERN = random.randint(1,2)
                    for i in range(1,TIMES_TO_PLAY_LIGHT_PATTERN):
                        if LIGHT_PATTERN == 'SmoothRainbow':
                            KITT.Lights.SmoothRainbow()
                        elif LIGHT_PATTERN == 'Rainbow':
                            KITT.Lights.Rainbow()
                        elif LIGHT_PATTERN == 'FlashRainbow':
                            KITT.Lights.FlashRainbow()
                        elif LIGHT_PATTERN == 'Wave':
                            KITT.Lights.Wave()
                        elif LIGHT_PATTERN == 'Fill':
                            KITT.Lights.Fill()
                        elif LIGHT_PATTERN == 'Gradient':
                            KITT.Lights.Gradient()
                        elif LIGHT_PATTERN == 'Firefly':
                            KITT.Lights.Firefly()
                        elif LIGHT_PATTERN == 'RealisticFirefly':
                            COLOR = globals.COLORS_RGB_RAINBOW[random.randint(0,len(globals.COLORS_RGB_RAINBOW)-1)]
                            KITT.Lights.RealisticFirefly(COLOR)
                            sleep(1)
                        elif LIGHT_PATTERN == 'FireflyFlashRainbow':
                            KITT.Lights.FireflyFlashRainbow()
                        elif LIGHT_PATTERN == 'RandomColorFlashRainbow':
                            KITT.Lights.RandomColorFlashRainbow()
            except Exception as e:
                KITT.Log("Error shuffling lights and music: " + str(e))
                KITT.Log("PICKED_MOTOR_PATTERN: " + str(PICKED_MOTOR_PATTERN) + " PICKED_SONG: " + str(PICKED_SONG) + " SECOND SONG: " + str(SECOND_SONG) + " PICKED_LIGHT_PATTERN: " + str(PICKED_LIGHT_PATTERN))
            KITT.Lights.FullFirefly(globals.MINT)

    def FindPath():
        NREADING = KITT.Sonar(NTRIG,NECHO)
        NWREADING = KITT.Sonar(NWTRIG,NWECHO)
        NEREADING = KITT.Sonar(NETRIG,NEECHO)
        TOP_NREADING = 0.0
        TOP_STEPS = 0
        STEPS = 2
        SECONDS = (globals.CHASSIS_FULL_TURN/8) * STEPS
        for i in range(1,8,1):
            KITT.Motors.RotateRight(SECONDS)
            KITT.Motors.Stop()
            KITT.Actions("rotating right")
            sleep(0.2)
            NREADING = KITT.Sonar(NTRIG,NECHO)
            if NREADING > TOP_NREADING:
                TOP_NREADING = NREADING
                TOP_STEPS = i
        STEPS = 8 - TOP_STEPS
        for i in range(1,STEPS,1):
            KITT.Motors.RotateLeft(SECONDS)
            KITT.Motors.Stop()
            KITT.Actions("rotating left")
            sleep(0.2)
        KITT.Log("I found a path! The position " + str(TOP_STEPS) + " steps from the starting point had the farthest away ultrasound reading. It was " + str(TOP_NREADING) + " inches. I've rotated to this heading and will leave navigation to the other methods in the code!")

    def Drive():
        KITT.Bluetooth()
        if globals.DRIVE_MODE == 'FIREFLY':
            FIREFLY.Drive()
        elif globals.DRIVE_MODE == 'MANUAL':
            KITT.Manual.Drive()
    
    class Manual:
        def Drive():
            NREADING = KITT.Sonar(NTRIG,NECHO)
            NWREADING = KITT.Sonar(NWTRIG,NWECHO)
            NEREADING = KITT.Sonar(NETRIG,NEECHO)
            SREADING = KITT.Sonar(STRIG,SECHO)
            if NREADING < globals.STOPPING_DISTANCE:
                KITT.Motors.S(0.5,globals.SPEED)
                KITT.Motors.Stop()
            if SREADING < globals.STOPPING_DISTANCE:
                KITT.Motors.N(0.5,globals.SPEED)
                KITT.Motors.Stop()

    class Lights:                    
        def ProgressiveGradient(STEPS):
            #Why is this code "commented out"? It informs us, but it happens a lot! We want
            #to be able to read our logs and since we know this code will usually work, we're
            #commenting it out to make things easier to read.
            #KITT.Log("I'm setting my lights to the next pattern in:\n               Pattern: Progressive Gradient")
            STRIP.brightness(globals.MAXIMUM_LED_BRIGHTNESS)
            globals.GRADIENT_HUE = globals.GRADIENT_HUE + STEPS
            if globals.GRADIENT_HUE >= 65535: globals.GRADIENT_HUE = 0
            COLOR = STRIP.colorHSV(globals.GRADIENT_HUE,255,255)
            STRIP.fill(COLOR)
            STRIP.show()
                
        def Gradient():
            KITT.Log("I'm setting my lights to:\n               Pattern: Gradient")
            STRIP.brightness(globals.MAXIMUM_LED_BRIGHTNESS)
            for HUE in range(0,65535,600):
                COLOR = STRIP.colorHSV(HUE,255,255)
                STRIP.fill(COLOR)
                STRIP.show()
                sleep(0.075)
                
        def Fill():
            KITT.Log("I'm setting my lights to:\n               Pattern: Fill")
            STRIP.brightness(globals.MAXIMUM_LED_BRIGHTNESS)
            RED = STRIP.colorHSV(0,255,255)
            GREEN = STRIP.colorHSV(21845,255,255)
            BLUE = STRIP.colorHSV(43691,255,255)
            for LED in range(globals.LED_PIXELS):
                if LED % 3 is 0:
                    STRIP.set_pixel(LED,RED)
                elif LED % 3 is 1:
                    STRIP.set_pixel(LED,GREEN)
                else:
                    STRIP.set_pixel(LED,BLUE)
                STRIP.show()
                sleep(0.1)
                
        def FullFirefly(COLOR):
            KITT.Log("I'm setting my lights to:\n               Pattern: Full Firefly\n               Green, Red, and Blue (GRB) Values: " + str(COLOR))
            STRIP.brightness(globals.MAXIMUM_LED_BRIGHTNESS)
            for i in range(0,globals.LED_PIXELS,1):
                STRIP.set_pixel(i, COLOR)
                #sleep(0.01)
            STRIP.show()
        
        def RealisticFirefly(COLOR):
            KITT.Log("I'm setting my lights to:\n               Pattern: Realistic Firefly\n               Green, Red, and Blue (GRB) Values: " + str(COLOR))
            STRIP.brightness(globals.MAXIMUM_LED_BRIGHTNESS)
            for i in range(10,globals.LED_PIXELS,1):
                STRIP.set_pixel(i, COLOR)
                sleep(0.01)
            STRIP.show()
            
        def Rainbow():
            KITT.Log("I'm setting my lights to:\n               Pattern: Rainbow")
            STRIP.brightness(globals.MAXIMUM_LED_BRIGHTNESS)
            #while True:
            for color in globals.RAINBOW_COLORS:
                for i in range(globals.LED_PIXELS):
                    STRIP.set_pixel(i, color)
                    sleep(0.01)
                    STRIP.show()
                
        def SmoothRainbow():
            KITT.Log("I'm setting my lights to:\n               Pattern: Smooth Rainbow")
            STRIP.brightness(globals.MAXIMUM_LED_BRIGHTNESS)
            HUE = 0
            #while(True):
            while(HUE < 2000):
                COLOR = STRIP.colorHSV(HUE, 255, 150)
                STRIP.fill(COLOR)
                STRIP.show()
                HUE += 150
                
        def ProgressiveWave():
            #KITT.Log("I'm setting my lights to the next pattern in:\n               Pattern: Progressive Wave")
            step = round(globals.LED_PIXELS / len(globals.RAINBOW_COLORS))
            current_pixel = 0
            STRIP.brightness(globals.MAXIMUM_LED_BRIGHTNESS)
            for color1, color2 in zip(globals.RAINBOW_COLORS, globals.RAINBOW_COLORS[1:]):
                STRIP.set_pixel_line_gradient(current_pixel, current_pixel + step, color1, color2)
                current_pixel += step
            STRIP.set_pixel_line_gradient(current_pixel, globals.LED_PIXELS - 1, globals.VIOLET, globals.RED)
            for i in range(1,globals.WAVE_PIXEL,1):
                STRIP.rotate_right(2)
                #sleep(0.042)
                STRIP.show()
            globals.WAVE_PIXEL = globals.WAVE_PIXEL + 1
            if globals.WAVE_PIXEL == 39: globals.WAVE_PIXEL = 1

        def Wave():
            KITT.Log("I'm setting my lights to:\n               Pattern: Wave")
            step = round(globals.LED_PIXELS / len(globals.RAINBOW_COLORS))
            current_pixel = 0
            STRIP.brightness(globals.MAXIMUM_LED_BRIGHTNESS)
            for color1, color2 in zip(globals.RAINBOW_COLORS, globals.RAINBOW_COLORS[1:]):
                STRIP.set_pixel_line_gradient(current_pixel, current_pixel + step, color1, color2)
                current_pixel += step
            STRIP.set_pixel_line_gradient(current_pixel, globals.LED_PIXELS - 1, globals.VIOLET, globals.RED)
            for i in range(1,globals.LED_PIXELS,1):
                STRIP.rotate_right(1)
                sleep(0.042)
                STRIP.show()

        def Firefly():
            KITT.Log("I'm setting my lights to:\n               Pattern: Firefly")
            max_len=25
            min_len = 5
            flashing = []
            num_flashes = 10
            for i in range(num_flashes):
                pix = random.randint(0, globals.LED_PIXELS - 1)
                col = random.randint(1, len(globals.FIREFLY_COLORS) - 1)
                flash_len = random.randint(min_len, max_len)
                flashing.append([pix, globals.FIREFLY_COLORS[col], flash_len, 0, 1])
            STRIP.fill((0,0,0))
            j = 0
            while(j<60):
                j = j + 1
                STRIP.show()
                for i in range(num_flashes):
                    pix = flashing[i][0]
                    brightness = (flashing[i][3]/flashing[i][2])
                    COLOR = (int(flashing[i][1][0]*brightness), 
                            int(flashing[i][1][1]*brightness), 
                            int(flashing[i][1][2]*brightness))
                    STRIP.set_pixel(pix, COLOR)
                    if flashing[i][2] == flashing[i][3]:
                        flashing[i][4] = -1
                    if flashing[i][3] == 0 and flashing[i][4] == -1:
                        pix = random.randint(0, globals.LED_PIXELS - 1)
                        col = random.randint(0, len(globals.FIREFLY_COLORS) - 1)
                        flash_len = random.randint(min_len, max_len)
                        flashing[i] = [pix, globals.FIREFLY_COLORS[col], flash_len, 0, 1]
                    flashing[i][3] = flashing[i][3] + flashing[i][4]
                    sleep(0.005)
                    
        def FireflyFlashRainbow():
            KITT.Log("I'm setting my lights to:\n               Pattern: Firefly Flash Rainbow")
            j = 0
            while(j<2):
                STRIP.brightness(globals.MAXIMUM_LED_BRIGHTNESS)
                j = j + 1
                for color in globals.FIREFLY_COLORS:
                    for i in range(globals.LED_PIXELS):
                        STRIP.set_pixel(i, color)
                        sleep(0.01)
                        STRIP.show()
                sleep(0.25)
                STRIP.brightness(0)
                
        def RandomColorFlashRainbow():
            KITT.Log("I'm setting my lights to:\n               Pattern: Random Color Flash Rainbow")
            j = 0
            while(j<1):
                RANDOM_COLORS = [(STRIP.colorHSV(random.randint(0,65535),255,255)),(STRIP.colorHSV(random.randint(0,65535),255,255)),(STRIP.colorHSV(random.randint(0,65535),255,255)),(STRIP.colorHSV(random.randint(0,65535),255,255)),(STRIP.colorHSV(random.randint(0,65535),255,255)),(STRIP.colorHSV(random.randint(0,65535),255,255)),(STRIP.colorHSV(random.randint(0,65535),255,255)),(STRIP.colorHSV(random.randint(0,65535),255,255)),(STRIP.colorHSV(random.randint(0,65535),255,255)),(STRIP.colorHSV(random.randint(0,65535),255,255)),(STRIP.colorHSV(random.randint(0,65535),255,255)),(STRIP.colorHSV(random.randint(0,65535),255,255)),(STRIP.colorHSV(random.randint(0,65535),255,255)),(STRIP.colorHSV(random.randint(0,65535),255,255)),(STRIP.colorHSV(random.randint(0,65535),255,255))]
                #COLOR = globals.COLORS_RGB_RAINBOW[random.randint(0,len(globals.COLORS_RGB_RAINBOW)-1)]
                #while COLOR == globals.GREEN:
                    #COLOR = globals.COLORS_RGB_RAINBOW[random.randint(0,len(globals.COLORS_RGB_RAINBOW)-1)]
                STRIP.brightness(globals.MAXIMUM_LED_BRIGHTNESS)
                j = j + 1
                for color in RANDOM_COLORS:
                    for i in range(globals.LED_PIXELS):
                        STRIP.set_pixel(i, color)
                        sleep(0.01)
                        STRIP.show()
                sleep(0.25)
                STRIP.brightness(0)
                
        def FlashRainbow():
            KITT.Log("I'm setting my lights to:\n               Pattern: Flash Rainbow")
            j = 0
            while(j<2):
                STRIP.brightness(globals.MAXIMUM_LED_BRIGHTNESS)
                j = j + 1
                for color in globals.RAINBOW_COLORS:
                    for i in range(globals.LED_PIXELS):
                        STRIP.set_pixel(i, color)
                        sleep(0.01)
                        STRIP.show()
                sleep(0.25)
                STRIP.brightness(0)
                
    class Music:
        def ReturnXY(KEY,SCALE):
            Y = 0
            X = SCALE - 1
            if KEY == 'A':
                Y = 0
            elif KEY == 'B':
                Y = 1
            elif KEY == 'C':
                Y = 2
            elif KEY == 'D':
                Y = 3
            elif KEY == 'E':
                Y = 4
            elif KEY == 'F':
                Y = 5
            elif KEY == 'G':
                Y = 6
            elif KEY == 'G':
                Y = 6
            else:
                Y = 7
            #Can you guess what I used this code for?
            #Y = 7 - Y
            #X = 7 - X
            if X < 0: X = 0
            if Y < 0: Y = 0
            if Y > 7: Y = 7
            if X > 7: X = 7
            return(X,Y)

        def Jabber():
            try:
                if globals.JABBER[globals.JABBER_POSITION] == 'P':
                    KITT.Music.BeQuiet()
                else:
                    KEY = str(globals.JABBER[globals.JABBER_POSITION]).replace('S','').replace('1','').replace('0','').replace('2','').replace('3','').replace('4','').replace('5','').replace('6','').replace('7','').replace('8','').replace('9','')
                    SCALE = int(str(globals.JABBER[globals.JABBER_POSITION]).replace('A','').replace('B','').replace('C','').replace('D','').replace('E','').replace('F','').replace('G','').replace('S',''))
                    LED = (19,STRIP.colorHSV(random.randint(0,65535),255,255))
                    RET = KITT.Music.ReturnXY(KEY,SCALE)
                    XY = (RET[0],RET[1])
                    KITT.Music.PlayTone(globals.TONES[globals.JABBER[globals.JABBER_POSITION]],LED,XY)
                    sleep(0.75)
                    KITT.Music.BeQuiet()
                    for j in range(globals.LED_PIXELS):
                        STRIP.set_pixel(j, STRIP.colorHSV(random.randint(0,65535),255,255)) 
                    KITT.Face("(") 
                    STRIP.brightness(100)
                    STRIP.show()
                globals.JABBER_POSITION = globals.JABBER_POSITION + 1
                if globals.JABBER_POSITION == len(globals.JABBER): globals.JABBER_POSITION = 0
            except:
                pass
            
        def PlayTone(FREQUENCY,LED,XY):
            #STRIP.brightness(XY[0] * (globals.MAXIMUM_LED_BRIGHTNESS/8))
            #STRIP.brightness(60+((40/7)*XY[0]))
            STRIP.brightness(100)
            try:
                BUZZER.duty_u16(globals.DETERMINED_BUZZER_DUTY) #15000
                BUZZER.freq(int(FREQUENCY))
            except:
                try:
                    BUZZER.freq(10)
                except:
                    pass
            PIXEL = int(LED[0])
            COLOR = LED[1]
            for j in range(globals.LED_PIXELS):
                STRIP.set_pixel(j, COLOR)
            #STRIP.set_pixel(PIXEL,globals.WHITE)
            X = XY[0]
            Y = XY[1]
            SCALE = X + 1
            try:
                A = X - 1
                B = X + 1
                if A > 7: A = 7
                if A < 0: A = 0
                if B > 7: B = 7
                if B < 0: B = 0
                if Y == 0 or Y == 1:
                    PIXEL_SET = [(X,4),(X,3),(A,4),(A,3),(B,4),(B,3)]
                    KITT.FacePixelSet(PIXEL_SET)
                elif Y == 2 or Y == 3:
                    PIXEL_SET = [(X,5),(X,4),(X,3),(X,2),(A,4),(A,3),(B,4),(B,3)]
                    KITT.FacePixelSet(PIXEL_SET)
                elif Y == 4 or Y == 5:
                    PIXEL_SET = [(X,6),(X,5),(X,4),(X,3),(X,2),(X,1),(A,5),(A,4),(A,3),(A,2),(B,5),(B,4),(B,3),(B,2)]
                    KITT.FacePixelSet(PIXEL_SET)
                elif Y == 6 or Y == 7:
                    PIXEL_SET = [(X,7),(X,6),(X,5),(X,4),(X,3),(X,2),(X,1),(X,0),(A,6),(A,5),(A,4),(A,3),(A,2),(A,1),(B,6),(B,5),(B,4),(B,3),(B,2),(B,1)]
                    KITT.FacePixelSet(PIXEL_SET)
            except Exception as e:
                KITT.Log("There was an error setting pixels: " + str(e))
            #KITT.Log("I'm setting my lights and display based on the current note! Take a look at what I'm doing: LED TO LIGHT UP " + str(PIXEL) + " | LED COLOR " + str(COLOR) + " | SCALE VARIBLE " + str(SCALE) + " | DISPLAY X LED TO LIGHT UP " + str(X) + " | DISPLAY Y LED TO LIGHT UP " + str(Y))
            STRIP.show()
            
        def BeQuiet():
            BUZZER.duty_u16(0)
            
        def PlaySong(SONG,DELAY):
            KITT.Music.BeQuiet()
            STRIP.brightness(100)
            for j in range(globals.LED_PIXELS):
                STRIP.set_pixel(j, STRIP.colorHSV(random.randint(0,65535),255,255))
            VERSION = 0
            PIXEL = 0
            NOTE_STRING = ''
            RES = re.match(r'[A-Z]', str(SONG[0]))
            if RES:
                VERSION = 1
                KITT.Log("I'm playing a song. Here are the notes:\n               " + str(SONG))
            else:
                VERSION = 2
                #In trying to find music for your firefly, I had to collect it from different sources.
                #Songs were in two different formats and I had to make a conversion method to convert
                #formats. I eventually collected the output of this and put the translation into static
                #variable references that won't need to be processed every time the program runs. This
                #code used to contain the convert, but I removed it to save space.
                #RET = KITT.Music.ListConverter(SOURCE)
                #SONG = RET[0]
                #DELAY = RET[1]
                KITT.Log("I'm playing a song. Here are the frequencies:\n               " + str(SONG))
            RANDOM_COLORS = []
            LED_INDEXES = []
            XY_INDEXES = []
            i = 0
            for NOTE in SONG:
                SCALE = 0
                UPPER = 4978
                LOWER = 0
                FREQUENCY = 0
                RANDOM_COLORS.append(STRIP.colorHSV(random.randint(0,65535),255,255))
                if VERSION == 1:
                    NOTE_STRING = NOTE
                    if NOTE == 'P':
                        FREQUENCY = 0
                    else:
                        FREQUENCY = globals.TONES[NOTE]
                elif VERSION == 2:
                    FREQUENCY = NOTE
                    #FREQUENCY = NOTE * 5
                    #if FREQUENCY > 4978: FREQUENCY = 4978
                    for TONE in globals.TONES:
                        if globals.TONES[TONE] <= FREQUENCY:
                            NOTE_STRING = TONE
                for j in range(0,8):
                    LOWER = (4978/9) * j
                    UPPER = (4978/9) + (4978/9)*j+1
                    if FREQUENCY >= LOWER and FREQUENCY < UPPER:
                        SCALE = j
                KEY = str(NOTE_STRING).replace('S','').replace('1','').replace('0','').replace('2','').replace('3','').replace('4','').replace('5','').replace('6','').replace('7','').replace('8','').replace('9','')
                try:
                    if NOTE_STRING == 'P':
                        SCALE = 0
                    else:
                        SCALE = int(str(NOTE_STRING).replace('A','').replace('B','').replace('C','').replace('D','').replace('E','').replace('F','').replace('G','').replace('S',''))
                    PIXEL = SCALE * (globals.LED_PIXELS/9)
                except Exception as e:
                    SCALE = 0
                RET = KITT.Music.ReturnXY(KEY,SCALE)
                X = RET[0]
                Y = RET[1]
                XY_INDEXES.append((X,Y))
                COLOR = RANDOM_COLORS[i]
                if FREQUENCY == 0:
                    COLOR = (0,0,0)
                LED_INDEXES.append((PIXEL,COLOR))
                i = i + 1
            for i in range(len(SONG)):
                if VERSION == 1:
                    if (SONG[i] == "P"):
                        COLOR = (0,0,0)
                        for j in range(globals.LED_PIXELS):
                            STRIP.set_pixel(j, COLOR)
                        DISPLAY.fill(0)
                        KITT.Music.BeQuiet()
                    else:
                        FREQUENCY = globals.TONES[SONG[i]]
                        KITT.Music.PlayTone(FREQUENCY,LED_INDEXES[i],XY_INDEXES[i])
                elif VERSION == 2:
                    FREQUENCY = SONG[i]
                    KITT.Music.PlayTone(FREQUENCY,LED_INDEXES[i],XY_INDEXES[i])
                sleep(DELAY[i])
            KITT.Music.BeQuiet()
            for j in range(globals.LED_PIXELS):
                STRIP.set_pixel(j, STRIP.colorHSV(random.randint(0,65535),255,255))
            KITT.Face("(")
            STRIP.brightness(100)
            STRIP.show()
            
    class Motors:
        def S(seconds,speed):
            global DUTY16
            DUTY16 = int(int((65025/100))*speed)
            #LMOTOR_PIN1.high()
            #LMOTOR_PIN2.low()      
            #RMOTOR_PIN1.high()
            #RMOTOR_PIN2.low()
            #LMOTOR_PWM.duty_u16(DUTY16)
            #RMOTOR_PWM.duty_u16(DUTY16)
            KITT.Motors.MotorHandler([1,0],[1,0],[DUTY16,DUTY16])
            #Threads allow us to run multiple processes at once. The commented out portions
            #of this code were created to spin the motors simultaneously instead of allowing
            #for a potentially slight delay that might cause a lack of traction and
            #unpredictable behavior. Unfortunately, these were introduced late in development
            #and failed occassionally during testing. Since the firefly was already largely
            #complete and running well enough due to the L298N motor drive, I decided not to
            #troubleshoot.
            #th.start_new_thread(KITT.Motors.MotorHandler, (LMOTOR_PIN1,1,DUTY16,LMOTOR_PWM))
            #th.start_new_thread(KITT.Motors.MotorHandler, (LMOTOR_PIN2,0,DUTY16,LMOTOR_PWM))
            #th.start_new_thread(KITT.Motors.MotorHandler, (RMOTOR_PIN1,1,DUTY16,RMOTOR_PWM))
            #th.start_new_thread(KITT.Motors.MotorHandler, (RMOTOR_PIN2,0,DUTY16,RMOTOR_PWM))
            sleep(seconds)

        def RotateRight(seconds):
            global DUTY16
            #LMOTOR_PIN1.low()
            #LMOTOR_PIN2.high()
            #RMOTOR_PIN1.high()
            #RMOTOR_PIN2.low()
            #LMOTOR_PWM.duty_u16(DUTY16)
            #RMOTOR_PWM.duty_u16(DUTY16)
            KITT.Motors.MotorHandler([0,1],[1,0],[DUTY16,DUTY16])
            #th.start_new_thread(KITT.Motors.MotorHandler, (LMOTOR_PIN1,0,DUTY16,LMOTOR_PWM))
            #th.start_new_thread(KITT.Motors.MotorHandler, (LMOTOR_PIN2,1,DUTY16,LMOTOR_PWM))
            #th.start_new_thread(KITT.Motors.MotorHandler, (RMOTOR_PIN1,1,DUTY16,RMOTOR_PWM))
            #th.start_new_thread(KITT.Motors.MotorHandler, (RMOTOR_PIN2,0,DUTY16,RMOTOR_PWM))
            sleep(seconds)
        
        def RotateLeft(seconds):
            global DUTY16
            #LMOTOR_PIN1.high()
            #LMOTOR_PIN2.low()
            #RMOTOR_PIN1.low()
            #RMOTOR_PIN2.high()
            #LMOTOR_PWM.duty_u16(DUTY16)
            #RMOTOR_PWM.duty_u16(DUTY16)
            KITT.Motors.MotorHandler([1,0],[0,1],[DUTY16,DUTY16])
            #th.start_new_thread(KITT.Motors.MotorHandler, (LMOTOR_PIN1,1,DUTY16,LMOTOR_PWM))
            #th.start_new_thread(KITT.Motors.MotorHandler, (LMOTOR_PIN2,0,DUTY16,LMOTOR_PWM))
            #th.start_new_thread(KITT.Motors.MotorHandler, (RMOTOR_PIN1,0,DUTY16,RMOTOR_PWM))
            #th.start_new_thread(KITT.Motors.MotorHandler, (RMOTOR_PIN2,1,DUTY16,RMOTOR_PWM))
            sleep(seconds)
            
        def N(seconds,speed):
            global DUTY16
            DUTY16 = int(int((65025/100))*speed)
            #LMOTOR_PIN1.low()
            #LMOTOR_PIN2.high() 
            #RMOTOR_PIN1.low()
            #RMOTOR_PIN2.high()
            #LMOTOR_PWM.duty_u16(DUTY16)
            #RMOTOR_PWM.duty_u16(DUTY16)
            KITT.Motors.MotorHandler([0,1],[0,1],[DUTY16,DUTY16])
            #th.start_new_thread(KITT.Motors.MotorHandler, (LMOTOR_PIN1,0,DUTY16,LMOTOR_PWM))
            #th.start_new_thread(KITT.Motors.MotorHandler, (LMOTOR_PIN2,1,DUTY16,LMOTOR_PWM))
            #th.start_new_thread(KITT.Motors.MotorHandler, (RMOTOR_PIN1,0,DUTY16,RMOTOR_PWM))
            #th.start_new_thread(KITT.Motors.MotorHandler, (RMOTOR_PIN2,1,DUTY16,RMOTOR_PWM))
            if seconds > 0: sleep(seconds)
            
        def Stop():
            #LMOTOR_PIN1.low()
            #LMOTOR_PIN2.low()
            #RMOTOR_PIN1.low()
            #RMOTOR_PIN2.low()
            #LMOTOR_PWM.duty_u16(0)
            #RMOTOR_PWM.duty_u16(0)
            KITT.Motors.MotorHandler([0,0],[0,0],[0,0])
            #th.start_new_thread(KITT.Motors.MotorHandler, (LMOTOR_PIN1,0,0,LMOTOR_PWM))
            #th.start_new_thread(KITT.Motors.MotorHandler, (LMOTOR_PIN2,0,0,LMOTOR_PWM))
            #th.start_new_thread(KITT.Motors.MotorHandler, (RMOTOR_PIN1,0,0,RMOTOR_PWM))
            #th.start_new_thread(KITT.Motors.MotorHandler, (RMOTOR_PIN2,0,0,RMOTOR_PWM))

        def MotorHandler(LEFT_VALUES,RIGHT_VALUES,DUTIES):
            LMOTOR_PIN1.value(LEFT_VALUES[0])
            LMOTOR_PIN2.value(LEFT_VALUES[1])
            RMOTOR_PIN1.value(RIGHT_VALUES[0])
            RMOTOR_PIN2.value(RIGHT_VALUES[1])
            LMOTOR_PWM.duty_u16(DUTIES[0])
            RMOTOR_PWM.duty_u16(DUTIES[1])
                
    class Testing:            
        def SonarCheck():
            try:
                NWREADING = KITT.Sonar(NWTRIG,NWECHO)
                NEREADING = KITT.Sonar(NETRIG,NEECHO)
                NREADING = KITT.Sonar(NTRIG,NECHO)
                SREADING = KITT.Sonar(STRIG,SECHO)
                KITT.Log(globals.HEADER + "| NW SONAR  " + str(NWREADING) + " "*(10-len(str(NWREADING))) + "| N  SONAR  " + str(NREADING) + " "*(10-len(str(NREADING))) + "| NE SONAR  " + str(NEREADING) + " "*(10-len(str(NEREADING))) + '|\n         |                     | S  SONAR  ' + str(SREADING) + " "*(10-len(str(SREADING))) + "|                     |" + globals.FOOTER)
                if NREADING < globals.MAX_US_RANGE and NWREADING < globals.MAX_US_RANGE and NEREADING < globals.MAX_US_RANGE:
                    return True
                else:
                    return False
            except:
                return False
            
class FIREFLY:
    #This is the code that tells our robot how to drive. It decides things like how to
    #spin the motors according to what the range finders tell us. FIREFLY is the
    #default setting, meaning that it's the code the robot runs when you turn it on.
    def SonarScan(MODE):
        #sleep(0.1)
        NREADING = KITT.Sonar(NTRIG,NECHO)
        NWREADING = KITT.Sonar(NWTRIG,NWECHO)
        NEREADING = KITT.Sonar(NETRIG,NEECHO)
        SREADING = KITT.Sonar(STRIG,SECHO)
        PROPOSED_DIRECTION = 'STOP'
        DISTANCE_ON_PROPOSED_PATH = 0.0
        if MODE == 'FOLLOW':
            if globals.SLOW_MODE: sleep(0.1)
            MODIFIER = globals.CHASSIS_LENGTH
            PICKED_A_PATH = False
            if globals.DIRECTION == 'STOP': MODIFIER = 0.0
            if globals.LAST_FOLLOW_READING_SET == False:
                globals.LAST_FOLLOW_READING_SET = True
                globals.LAST_NREADING = NREADING
                globals.LAST_NEREADING = NEREADING
                globals.LAST_NWREADING = NWREADING
                globals.LAST_SREADING = SREADING
            try:
                if NREADING > globals.LAST_NREADING + MODIFIER + globals.MARGIN_OF_ERROR:
                    PROPOSED_DIRECTION = 'N'
                    DISTANCE_ON_PROPOSED_PATH = NREADING
                    globals.LAST_NREADING = NREADING
                    PICKED_A_PATH = True
                else:
                    globals.LAST_NREADING = NREADING
                if NWREADING > globals.LAST_NWREADING + MODIFIER + globals.MARGIN_OF_ERROR and PICKED_A_PATH == False:
                    PROPOSED_DIRECTION = 'NW'
                    DISTANCE_ON_PROPOSED_PATH = NWREADING
                    globals.LAST_NWREADING = NWREADING
                    PICKED_A_PATH = True
                else:
                    globals.LAST_NWREADING = NWREADING
                if NEREADING > globals.LAST_NEREADING + MODIFIER + globals.MARGIN_OF_ERROR and PICKED_A_PATH == False:
                    PROPOSED_DIRECTION = 'NE'
                    DISTANCE_ON_PROPOSED_PATH = NEREADING
                    globals.LAST_NEREADING = NEREADING
                    PICKED_A_PATH = True
                else:
                    globals.LAST_NEREADING = NEREADING
                if SREADING > globals.LAST_SREADING + MODIFIER + globals.MARGIN_OF_ERROR and PICKED_A_PATH == False:
                    PROPOSED_DIRECTION = 'S'
                    DISTANCE_ON_PROPOSED_PATH = SREADING
                    globals.LAST_SREADING = SREADING
                    PICKED_A_PATH = True
                else:
                    globals.LAST_SREADING = SREADING
                if NWREADING < globals.STOPPING_DISTANCE:
                    PROPOSED_DIRECTION = 'STOP'
                    DISTANCE_ON_PROPOSED_PATH = 0.0
                if NEREADING < globals.STOPPING_DISTANCE:
                    PROPOSED_DIRECTION = 'STOP'
                    DISTANCE_ON_PROPOSED_PATH = 0.0
                if NREADING < globals.STOPPING_DISTANCE:
                    PROPOSED_DIRECTION = 'STOP'
                    DISTANCE_ON_PROPOSED_PATH = 0.0
                if SREADING < globals.STOPPING_DISTANCE:
                    PROPOSED_DIRECTION = 'STOP'
                    DISTANCE_ON_PROPOSED_PATH = 0.0
            except Exception as e:
                KITT.Log("I had an error while trying to follow things. It was: " + str(e))
        elif MODE == 'AVOID':
            if globals.SLOW_MODE: sleep(0.1)
            try:
                if NWREADING < globals.STOPPING_DISTANCE:
                    PROPOSED_DIRECTION = 'SE'
                    DISTANCE_ON_PROPOSED_PATH = 0.0
                if NEREADING < globals.STOPPING_DISTANCE:
                    PROPOSED_DIRECTION = 'SW'
                    DISTANCE_ON_PROPOSED_PATH = 0.0
                if SREADING < globals.STOPPING_DISTANCE:
                    PROPOSED_DIRECTION = 'N'
                    DISTANCE_ON_PROPOSED_PATH = NREADING
                if NREADING < globals.STOPPING_DISTANCE:
                    PROPOSED_DIRECTION = 'S'
                    DISTANCE_ON_PROPOSED_PATH = SREADING
                if SREADING < globals.STOPPING_DISTANCE and NREADING < globals.STOPPING_DISTANCE:
                    PROPOSED_DIRECTION = 'W'
                    DISTANCE_ON_PROPOSED_PATH = 0.0
            except Exception as e:
                KITT.Log("I had an error while trying to avoid things. It was: " + str(e))
        elif MODE == 'EXPLORE':
            if globals.SLOW_MODE: sleep(0.1)
            CHANCE = random.randint(1,20)
            if CHANCE == 1:
                KITT.Motors.Stop()
                KITT.Music.Jabber()
            if NWREADING <= globals.STOPPING_DISTANCE and NEREADING > globals.STOPPING_DISTANCE and NREADING > globals.STOPPING_DISTANCE: #and NEREADING < globals.MAX_US_RANGE:
                PROPOSED_DIRECTION = 'NE'
                DISTANCE_ON_PROPOSED_PATH = NEREADING
            elif NEREADING <= globals.STOPPING_DISTANCE and NWREADING > globals.STOPPING_DISTANCE and NREADING > globals.STOPPING_DISTANCE: #and NWREADING < globals.MAX_US_RANGE:
                PROPOSED_DIRECTION = 'NW'
                DISTANCE_ON_PROPOSED_PATH = NWREADING
            elif NEREADING <= globals.STOPPING_DISTANCE and NWREADING <= globals.STOPPING_DISTANCE:
                PROPOSED_DIRECTION = 'TA'
                DISTANCE_ON_PROPOSED_PATH = 0.0
            elif NREADING > globals.STOPPING_DISTANCE:
                if NREADING < globals.STOPPING_DISTANCE * 2:
                    if NWREADING > NREADING and NWREADING > NEREADING and NWREADING > globals.STOPPING_DISTANCE * 2: #and NWREADING < globals.MAX_US_RANGE:
                        PROPOSED_DIRECTION = 'NW'
                        DISTANCE_ON_PROPOSED_PATH = NWREADING
                    elif NEREADING > NREADING and NEREADING > NWREADING and NEREADING > globals.STOPPING_DISTANCE * 2: #and NEREADING < globals.MAX_US_RANGE:
                        PROPOSED_DIRECTION = 'NE'
                        DISTANCE_ON_PROPOSED_PATH = NEREADING
                    else:
                        PROPOSED_DIRECTION = 'N'
                        DISTANCE_ON_PROPOSED_PATH = NREADING
                else:
                    PROPOSED_DIRECTION = 'N'
                    DISTANCE_ON_PROPOSED_PATH = NREADING
            else:
                PROPOSED_DIRECTION = 'TA'
                DISTANCE_ON_PROPOSED_PATH = 0.0
            if KITT.Sonar(STRIG,SECHO) < SREADING - globals.MARGIN_OF_ERROR:
                KITT.Log("Someone, or something, is sneaking up on me!")
                if NREADING > globals.STOPPING_DISTANCE * 2:
                    SPURTSPEED = globals.MAXIMUM_SPEED + 5
                    if globals.MAXIMUM_SPEED > 97: SPURTSPEED = 100
                    KITT.Motors.N(globals.CHASSIS_TRAVEL_DURATION/2,SPURTSPEED)
                KITT.Motors.Stop()
        PROPOSED_SPEED = globals.SPEED + ((globals.MAXIMUM_SPEED-globals.SPEED) * ((DISTANCE_ON_PROPOSED_PATH / globals.MAX_US_RANGE)))
        if PROPOSED_DIRECTION == 'N' and NREADING >= globals.MAX_US_RANGE:
            PROPOSED_SPEED = globals.MINIMUM_SPEED
        if PROPOSED_SPEED < globals.MINIMUM_SPEED: PROPOSED_SPEED = globals.MINIMUM_SPEED
        if PROPOSED_SPEED > globals.MAXIMUM_SPEED: PROPOSED_SPEED = globals.MAXIMUM_SPEED
        NATURAL_LANGUAGE_PROPOSED_DIRECTION = "stop"
        if PROPOSED_DIRECTION == "TA":
            NATURAL_LANGUAGE_PROPOSED_DIRECTION = "turn around"
        elif PROPOSED_DIRECTION == "NE":
            NATURAL_LANGUAGE_PROPOSED_DIRECTION = "go northeast"
        elif PROPOSED_DIRECTION == "NW":
            NATURAL_LANGUAGE_PROPOSED_DIRECTION = "go northwest"
        elif PROPOSED_DIRECTION == "E":
            NATURAL_LANGUAGE_PROPOSED_DIRECTION = "go east"
        elif PROPOSED_DIRECTION == "W":
            NATURAL_LANGUAGE_PROPOSED_DIRECTION = "go west"
        elif PROPOSED_DIRECTION == "N":
            NATURAL_LANGUAGE_PROPOSED_DIRECTION = "go north"
        elif PROPOSED_DIRECTION == "S":
            NATURAL_LANGUAGE_PROPOSED_DIRECTION = "go south"
        KITT.Log(globals.HEADER + "| NW SONAR  " + str(NWREADING) + " "*(10-len(str(NWREADING))) + "| N  SONAR  " + str(NREADING) + " "*(10-len(str(NREADING))) + "| NE SONAR  " + str(NEREADING) + " "*(10-len(str(NEREADING))) + '|\n         |                     | S  SONAR  ' + str(SREADING) + " "*(10-len(str(SREADING))) + "|                     |" + globals.FOOTER)
        #KITT.Log("I think I should " + str(NATURAL_LANGUAGE_PROPOSED_DIRECTION) + ".")
        return [PROPOSED_DIRECTION,PROPOSED_SPEED]
            
    def Motors(PROPOSED_DIRECTION,PROPOSED_SPEED):
        globals.DIRECTION = ''
        MODIFIED_DURATION = (100/PROPOSED_SPEED) * globals.INITIAL_CHASSIS_TRAVEL_DURATION
        MODIFIED_FULL_TURN = (100/PROPOSED_SPEED) * globals.INITIAL_CHASSIS_FULL_TURN
        ORIGINAL_FULL_TURN = globals.CHASSIS_FULL_TURN
        if PROPOSED_DIRECTION == 'TA':
            KITT.Motors.Stop()
            sleep(0.4)
            KITT.Motors.S(MODIFIED_DURATION,PROPOSED_SPEED)
            KITT.Motors.Stop()
            KITT.Actions("turning around")
            CHANCE = random.randint(1,2)
            STEPS = 2
            SECONDS = (ORIGINAL_FULL_TURN/8) * STEPS
            if CHANCE == 1:
                STEPS = 3
                for i in range(1, STEPS, 1):
                    KITT.Motors.RotateRight(SECONDS)
                    KITT.Motors.Stop()
                    sleep(0.4)
                KITT.Actions("rotating right")
            else:
                STEPS = 3
                for i in range(1, STEPS, 1):
                    KITT.Motors.RotateLeft(SECONDS)
                    KITT.Motors.Stop()
                    sleep(0.4)
                KITT.Actions("rotating left")
            KITT.Actions("surveying the land")
        elif PROPOSED_DIRECTION == 'NW':
            STEPS = 1
            SECONDS = (ORIGINAL_FULL_TURN/8) * STEPS
            KITT.Actions("moving northwest")
            KITT.Motors.RotateLeft(SECONDS)
            if globals.SLOW_MODE: KITT.Motors.Stop()
        elif PROPOSED_DIRECTION == 'NE':
            STEPS = 1
            SECONDS = (ORIGINAL_FULL_TURN/8) * STEPS
            KITT.Actions("moving northeast")
            KITT.Motors.RotateRight(SECONDS)
            if globals.SLOW_MODE: KITT.Motors.Stop()
        elif PROPOSED_DIRECTION == 'N':
            globals.DIRECTION = 'N'
            KITT.Actions("moving north")
            if globals.SLOW_MODE: 
                KITT.Motors.N(MODIFIED_DURATION,PROPOSED_SPEED)
                KITT.Motors.Stop()
            else:
                KITT.Motors.N(-1,PROPOSED_SPEED)
        elif PROPOSED_DIRECTION == 'S':
            globals.DIRECTION = 'S'
            KITT.Actions("moving south")
            if globals.SLOW_MODE: 
                KITT.Motors.S(MODIFIED_DURATION,globals.SPEED)
                KITT.Motors.Stop()
            else:
                KITT.Motors.S(-1,globals.SPEED)
        elif PROPOSED_DIRECTION == 'W':
            STEPS = 2
            SECONDS = (ORIGINAL_FULL_TURN/8) * STEPS
            KITT.Actions("moving west")
            KITT.Motors.RotateLeft(SECONDS)
            if globals.SLOW_MODE: KITT.Motors.Stop()
        elif PROPOSED_DIRECTION == 'E':
            STEPS = 2
            SECONDS = (ORIGINAL_FULL_TURN/8) * STEPS
            KITT.Actions("moving east")
            KITT.Motors.RotateRight(SECONDS)
            if globals.SLOW_MODE: KITT.Motors.Stop()
        elif PROPOSED_DIRECTION == 'SW':
            SREADING = KITT.Sonar(STRIG,SECHO)
            KITT.Actions("rotating right")
            if SREADING > globals.STOPPING_DISTANCE:
                STEPS = 2
                SECONDS = (ORIGINAL_FULL_TURN/8) * STEPS
                KITT.Motors.S(MODIFIED_DURATION,globals.SPEED)
                KITT.Motors.RotateRight(SECONDS)
                if globals.SLOW_MODE: KITT.Motors.Stop()
            else:
                if SREADING > globals.CHASSIS_LENGTH:
                    STEPS = 2
                    SECONDS = (ORIGINAL_FULL_TURN/8) * STEPS
                    KITT.Motors.S(MODIFIED_DURATION/2,globals.SPEED)
                    KITT.Motors.RotateRight(SECONDS)
                    if globals.SLOW_MODE: KITT.Motors.Stop()
                else:
                    STEPS = 3
                    SECONDS = (ORIGINAL_FULL_TURN/8) * STEPS
                    KITT.Motors.RotateRight(SECONDS)
                    if globals.SLOW_MODE: KITT.Motors.Stop()
        elif PROPOSED_DIRECTION == 'SE':
            SREADING = KITT.Sonar(STRIG,SECHO)
            KITT.Actions("rotating left")
            if SREADING > globals.STOPPING_DISTANCE:
                STEPS = 2
                SECONDS = (ORIGINAL_FULL_TURN/8) * STEPS
                KITT.Motors.S(MODIFIED_DURATION,globals.SPEED)
                KITT.Motors.RotateLeft(SECONDS)
                if globals.SLOW_MODE: KITT.Motors.Stop()
            else:
                if SREADING > globals.CHASSIS_LENGTH:
                    STEPS = 2
                    SECONDS = (ORIGINAL_FULL_TURN/8) * STEPS
                    KITT.Motors.S(MODIFIED_DURATION/2,globals.SPEED)
                    KITT.Motors.RotateLeft(SECONDS)
                    if globals.SLOW_MODE: KITT.Motors.Stop()
                else:
                    STEPS = 3
                    SECONDS = (ORIGINAL_FULL_TURN/8) * STEPS
                    KITT.Motors.RotateLeft(SECONDS)
                    if globals.SLOW_MODE: KITT.Motors.Stop()
        elif PROPOSED_DIRECTION == 'STOP':
            KITT.Actions("stopping")
            globals.DIRECTION = 'STOP'
            KITT.Motors.Stop()
            
    def Drive():
        while(globals.DRIVE_MODE != 'MANUAL'):
            try:
                RESULTS = FIREFLY.SonarScan(globals.MODE)
                FIREFLY.Motors(RESULTS[0],RESULTS[1])
                if globals.MODE == 'EXPLORE':
                    if ticks_diff(ticks_us(), globals.ACTION_TICK) >= (globals.ACTION_INTERVAL * 1000000):
                        KITT.Actions("shuffling lights and music")
                        globals.ACTION_TICK = ticks_us()
                if ticks_diff(ticks_us(), globals.MODE_CHANGE_TICK) >= (globals.MODE_CHANGE_INTERVAL * 1000000):
                    CURRENT_MODE = 0
                    if globals.MODE == 'EXPLORE': CURRENT_MODE = 1
                    if globals.MODE == 'FOLLOW': CURRENT_MODE = 2
                    if globals.MODE == 'AVOID': CURRENT_MODE = 3
                    if CURRENT_MODE == 'AVOID' or CURRENT_MODE == 'FOLLOW':
                        globals.MODE = 'EXPLORE'
                        globals.MODE_CHANGE_INTERVAL = 120
                    else:
                        CHANCE = random.randint(1,2) #3 FOR FOLLOW
                        while(CHANCE == CURRENT_MODE):
                            CHANCE = random.randint(1,2) #3 FOR FOLLOW
                        if CHANCE == 1:
                            globals.MODE = 'EXPLORE'
                            globals.MODE_CHANGE_INTERVAL = 120
                        elif CHANCE == 2:
                            globals.MODE = 'AVOID'
                            globals.MODE_CHANGE_INTERVAL = 15
                        elif CHANCE == 3:
                            globals.MODE = 'FOLLOW'
                            globals.MODE_CHANGE_INTERVAL = 15
                    globals.MODE_CHANGE_TICK = ticks_us()

            except Exception as e:
                KITT.Log("CAREFULY had a Drive method failure: " + str(e))