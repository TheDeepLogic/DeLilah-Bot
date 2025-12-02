# DeLilah-Bot 🤖

A custom-built educational robot created for my niece, DeLilah. This project was designed to introduce her to robotics, programming, and interactive technology in a fun and engaging way.

![DeLilah-Bot Front View](media/PXL_20220213_060434729.PORTRAIT.jpg)

> **AI-Assisted Documentation Notice**
> 
> Hello, fellow human! My name is Aaron Smith. I've been in the IT field for nearly three decades and have extensive experience as both an engineer and architect. While I've had various projects in the past that have made their way into the public domain, I've always wanted to release more than I could. I write useful utilities all the time that aid me with my vintage computing and hobbyist electronic projects, but rarely publish them. I've had experience in both the public and private sectors and can unfortunately slip into treating each one of these as a fully polished cannonball ready for market. It leads to scope creep and never-ending updates to documentation.
> 
> I created and compiled this codebase in February of 2022 without the assistance of AI. When choosing to release it to the public, I leveraged GitHub Copilot and Claude Sonnet 4.5 to create the README.MD. All code is as it was originally created but the documentation has not been reviewed for accuracy. It may contain mistakes. If you find an error, please feel free to submit a pull request with a correction!

## About This Project

This robot was built as a personal gift and learning tool for my niece. While the code and build instructions are being shared publicly, please note that **this is a highly customized build** tailored to specific parts I had available at the time. The Bill of Materials (BOM) represents what was used in the original DeLilah-Bot, but availability of these exact components may vary.

![DeLilah-Bot Side View](media/PXL_20220213_060501793.PORTRAIT.jpg)

## Features

- **Autonomous Navigation**: Uses 4 ultrasonic sensors (HC-SR04P) for 360-degree obstacle detection
- **LED Light Show**: 38 individually addressable WS2811 RGB LED pixels create dynamic lighting effects
- **Expressive Display**: MAX7219 8x8 LED matrix "mouth" displays emotions and feedback
- **Musical Robot**: Plays various songs and tones through a buzzer (Twinkle Twinkle, Pirates of the Caribbean, Super Mario, and more!)
- **Bluetooth Control**: Remote control via HM-19 Bluetooth 5.0 BLE module
- **Multiple Drive Modes**: Explore mode, follow mode, and manual control
- **Firefly Light Patterns**: Beautiful RGB color patterns and animations
- **2WD Chassis**: Motor-driven wheels with speed encoders

![DeLilah-Bot Full View](media/PXL_20220224_232727491.jpg)

## Hardware Components

The original DeLilah-Bot was built using the following components:

### Core Electronics
- **1x Raspberry Pi Pico** - Main microcontroller (MicroPython)
- **1x DSD TECH HM-19 Bluetooth 5.0 BLE Module** - Wireless control (CC2640R2F)
- **1x Onwon 170 Points Mini Solderless Prototype Breadboard** - Component mounting

### Chassis & Motors
- **1x YIKESHU 2WD Smart Robot Car Chassis Kit** - Frame, wheels, motors, and speed encoders
- **4x 18650 Batteries** - Power supply
- **2x Plastic 18650 Battery Storage Case** (2-slot, 3.7V, with ON/OFF switch) - Battery holders

### Sensors & Feedback
- **4x uxcell Ultrasonic Module HC-SR04P** - Distance sensors for obstacle detection
  - North (Front)
  - South (Rear)
  - Northeast (Front-Right)
  - Northwest (Front-Left)

### Display & Lighting
- **1x HiLetgo MAX7219 8x8 Dot Matrix LED Display Module** - "Mouth" and feedback display
- **38x ALITOVE WS2811 12mm Diffused Digital RGB LED Pixels** (DC 5V, IP68 Waterproof) - Decorative lighting

### Sound
- **1x Cylewet SFM-27 DC 3-24V Electronic Buzzer** - Sound effects and music playback

## Software Architecture

The codebase is organized into modular Python files:

- **`main.py`** - Main entry point and execution loop
- **`globals.py`** - Global configuration, constants, and song data
- **`kitt.py`** - Core robot control class (KITT) with motor, sensor, LED, and music methods
- **`motor.py`** - Motor control and PCA9685 PWM driver (if used)
- **`neopixel.py`** - WS2811/WS2812 LED strip control using PIO
- **`matrix.py`** - MAX7219 8x8 LED matrix driver

### Key Features in Code

- **Educational Comments**: The code includes detailed comments explaining concepts to help DeLilah (and others) learn programming
- **Multiple Songs**: Pre-programmed melodies including:
  - Twinkle Twinkle Little Star
  - Beauty and the Beast
  - Pirates of the Caribbean
  - Aladdin Theme
  - Super Mario Bros
  - Star Wars Theme
  - And many more!
- **Dynamic Lighting Modes**: Rainbow gradients, firefly patterns, and custom color sequences
- **Bluetooth Commands**: D-pad style control with PS2-style button codes
- **Sonar Navigation**: Smart obstacle avoidance with configurable stopping distance

## Pin Configuration (Raspberry Pi Pico)

```
Motors:
- GP10: Right Motor Pin 2
- GP11: Left Motor Pin 1
- GP12: Left Motor Pin 2
- GP13: Right Motor Pin 1
- GP26: Left Motor PWM
- GP27: Right Motor PWM

Ultrasonic Sensors:
- GP2/GP3: Northeast Sensor (Echo/Trig)
- GP4/GP5: North Sensor (Echo/Trig)
- GP14/GP15: Northwest Sensor (Echo/Trig)
- GP18/GP19: South Sensor (Echo/Trig)

Display & LEDs:
- GP6: SPI SCK (MAX7219)
- GP7: SPI MOSI (MAX7219)
- GP9: SPI Chip Select (MAX7219)
- GP17: NeoPixel Data

Sound & Communication:
- GP28: Buzzer PWM
- GP0/GP1: UART (Bluetooth)
```

## Getting Started

### Prerequisites
- MicroPython installed on Raspberry Pi Pico
- Basic understanding of Python
- Components from BOM (or equivalent substitutes)

### Installation

1. Flash MicroPython to your Raspberry Pi Pico
2. Clone or download this repository
3. Upload all `.py` files to the Pico
4. Wire components according to pin configuration
5. Power on and run `main.py`

### First Boot

On first boot, DeLilah-Bot will:
1. Display a battery indicator on the LED matrix
2. Initialize all global variables
3. Test the ultrasonic sensors
4. Display a happy face (`@`)
5. Play initialization music
6. Begin autonomous exploration mode

## Usage

### Bluetooth Control

Use a compatible Bluetooth controller (or smartphone app with gamepad support) to send control commands:

- **D-Pad Up**: Move forward
- **D-Pad Down**: Move backward
- **D-Pad Left**: Rotate left
- **D-Pad Right**: Rotate right
- **Select**: Clear command chain and play jabber sound
- **Start**: Emergency stop
- **Select + Triangle + Circle + Cross**: Toggle slow mode

### Drive Modes

- **Explore Mode**: Autonomous navigation with obstacle avoidance
- **Manual Mode**: Full Bluetooth control
- **Firefly Mode**: Special LED lighting patterns

## Customization

This robot was built for DeLilah with specific customization in mind. Feel free to:

- Modify songs in `globals.py`
- Add new LED patterns in the `KITT.Lights` class
- Adjust motor speeds and chassis measurements
- Create new face expressions for the LED matrix
- Add custom drive modes

## Important Notes

⚠️ **Component Availability**: The exact components used in the original build may not be available at all times. Equivalent parts can be substituted with minor code adjustments.

⚠️ **Power Requirements**: Ensure proper power supply and voltage regulation. The 18650 batteries provide ~7.4V, which powers motors directly and regulated 5V for electronics.

⚠️ **Safety**: Always supervise robot operation, especially around small children. Motors and batteries require proper handling.

## Code Quality

The code has been written with educational clarity in mind, featuring:
- Descriptive variable names
- Helpful comments explaining concepts
- Modular organization
- Family-friendly content (verified clean - suitable for all ages)

## Future Enhancements

Ideas for expanding DeLilah-Bot:
- Camera module for vision capabilities
- Voice recognition
- Line following sensors
- Gripper arm attachment
- Web interface for control
- Machine learning obstacle navigation

## License

This is a personal educational project shared publicly. Feel free to use, modify, and learn from the code. If you build your own version, I'd love to see it!

## Acknowledgments

Built with love for DeLilah - may this robot inspire curiosity, creativity, and a love for technology! 💜

---

**Note**: This robot was designed as a one-off custom build. While the documentation aims to be comprehensive, some assembly details may require problem-solving and adaptation based on your specific components. That's part of the fun of robotics!
