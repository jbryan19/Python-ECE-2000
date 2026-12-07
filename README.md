To start the game run the following script in the terminal:

./run_game.sh

The game is pretty simple, you start at the bottom and need to jump to the top. 
The game goes up to 80 meters, you can see you current height in the top bar H:XX as well as you jump power P:XX%. 
Jump power controls how far your jump goes and the joy stick controls the direction. 
When you move the joystick your character will jump in that direction with whatever power is set prior to the jump.
The game will keep going until you make it to the last platform at 80m. You can't die or game over, you just fall down.
You can cancel the game by pressing q.

The run_game.sh script will activate the enviroment and run the play_game.py file to start the game.

Hardware setup

  Connect the joystick to the ADS1115 analog inputs.
  
  Connect the slide potentiometer to channel 0 of the MCP3008.
  
  Connect the MCP3008 to the Raspberry Pi using SPI.
  
  Connect the ADS1115 and OLED display to the Raspberry Pi using I²C.
  
  Make sure all components share a common ground and have the appropriate power connections.

![](platform_game/Platform_Game_wiring.png)
  
Software setup

  Install Raspberry Pi OS and Python.
  
  Enable SPI and I²C using the Raspberry Pi configuration settings.
  
  Install the required Python libraries.
  
  Download or clone the project from GitHub.
  
  Navigate to the platform_game directory. 
  
  cd ~/platform_game
  
  Run ./run_game.sh to launch the game.
  
![](platform_game/Platform%20Game%20Workflow%20Diagram.jpg)

Required Python libraries

  spidev
  
  gpiozero
  
  adafruit-blinka
  
  adafruit-circuitpython-ads1x15
  
  adafruit-circuitpython-ssd1306
  
  Pillow

Good Luck and Enjoy
