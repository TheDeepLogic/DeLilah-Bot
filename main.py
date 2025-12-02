from time import sleep
import globals
globals.initialize(globals)
sleep(0.25)
from kitt import KITT
TESTING = False

if __name__ == '__main__':
    KITT.Log(globals.HEADER + "Hello DeLilah! I'm awake!")
    KITT.Music.BeQuiet()
    KITT.Log("I've initialized the ""global"" variables. These can be used by any of our code files and the values can be shared across different methods.")
    globals.CONTINUE_EXECUTION = True
    KITT.Lights.FullFirefly(globals.MINT)
    KITT.Log(globals.HEADER + "I'm checking the range finders. This serves as a battery check.")
    FAILURE_COUNT = 0
    while(KITT.Testing.SonarCheck()) == False:
        FAILURE_COUNT = FAILURE_COUNT + 1
        if FAILURE_COUNT == 1:
            KITT.Log("The range finder failed! This might just be a bad reading or it could represent a problem. I'll keep checking it.")
            KITT.Lights.FullFirefly(globals.RED)
        elif FAILURE_COUNT == 2:
            KITT.Log("It failed again.")
        else:
            KITT.Log("And again...")
    KITT.Log("The range finder seems to be working! Let's get started!" + globals.FOOTER)
    KITT.Lights.FullFirefly(globals.MINT)
    KITT.Face("@")
    if TESTING == False: KITT.Actions("initializing")
    try:
        while(globals.CONTINUE_EXECUTION):
            if TESTING:
                KITT.Actions('shuffling lights and music')
                #KITT.Testing.Bluetooth()
                #KITT.Bluetooth()
                pass
            else:
                try:
                    KITT.Drive()
                except Exception as e:
                    KITT.Lights.RealisticFirefly(globals.RED)
                    KITT.Face("MESSAGE:" + str(e) + "::::-1")
    except KeyboardInterrupt:
        globals.CONTINUE_EXECUTION = False