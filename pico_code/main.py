# main.py
# Serial controller for the Kitronik Pico Robotics Board (5329)
# Requires the external PicoRobotics.py library file to be uploaded to the Pico.

import sys
import utime

# --- IMPORTANT: This requires the PicoRobotics.py library ---
# The Kitronik library abstracts away the PWM and Pin control, ensuring reliability.
try:
    import PicoRobotics
except ImportError:
    print("FATAL ERROR: Missing 'PicoRobotics.py' library file.")
    print("Please upload PicoRobotics.py to the Pico's root directory.")
    sys.exit()

# Initialize the robotics board object
board = PicoRobotics.KitronikPicoRobotics()

print("Pico 3-Motor Control Ready (Kitronik Library Active).")
print("Send commands over serial:")
print("  - M<N>+<speed> (Forward), M<N>-<speed> (Reverse)")
print("  - S (Stop All)")
print("  - TEST (Run all motors in a short sequence)")

# --- Motor Control Functions ---

def motor_move(motor_index, speed, direction_char):
    """
    Controls a single motor using the Kitronik motorOn function.
    Speed is 0-100.
    Direction: '+' (Forward) or '-' (Reverse).
    """
    
    # The Kitronik library uses 'f' for forward and 'r' for reverse
    if direction_char == '+':
        direction = 'f'
    elif direction_char == '-':
        direction = 'r'
    else: # Should only happen if called internally for stopping
        board.motorOff(motor_index)
        return

    # The Kitronik Robotics Board supports motors 1 through 4.
    if motor_index in [1, 2, 3, 4]:
        # motorOn(motor, direction, speed)
        board.motorOn(motor_index, direction, speed)
    else:
        print(f"Error: Motor M{motor_index} is not defined (use M1, M2, M3, or M4).")

def stop_all():
    """Immediately stops all three motors."""
    board.motorOff(1)
    board.motorOff(2)
    board.motorOff(3)
    board.motorOff(4) # Added Motor 4 stop
    print("Move: All Motors Stopped")

def run_test():
    """Ramps all four motors up and down in a sequence."""
    print("--- Running 4-Motor Test (Ramp 0-100-0) ---")
    
    # Ramp up
    for speed in range(0, 101, 10):
        # M1 and M3 forward, M2 and M4 reverse to test all directions/motors
        motor_move(1, speed, '+')
        motor_move(2, speed, '-')
        motor_move(3, speed, '+')
        motor_move(4, speed, '-')
        utime.sleep_ms(100)
    
    # Ramp down
    for speed in range(100, -1, -10):
        motor_move(1, speed, '+')
        motor_move(2, speed, '-')
        motor_move(3, speed, '+')
        motor_move(4, speed, '-')
        utime.sleep_ms(100)
        
    stop_all()
    print("--- Test Complete ---")


def process_command(command):
    """Parses a command string (e.g., 'M1+50', 'M3-80', 'S') and executes the action."""
    command = command.strip().upper()

    if not command:
        return
    
    if command == 'S':
        stop_all()
        return

    if command == 'TEST':
        run_test()
        return

    if command.startswith('M') and len(command) >= 4:
        # Expected format: M<N><+/-><speed>
        try:
            motor_index = int(command[1])
        except ValueError:
            print(f"Error: Invalid motor number in command: {command}")
            return

        direction_char = command[2]
        if direction_char not in ['+', '-']:
            print(f"Error: Invalid direction symbol in command: {command}. Use '+' (forward) or '-' (reverse).")
            return

        try:
            # The remainder of the string is the speed value
            speed = int(command[3:])
            speed = max(0, min(100, speed)) # Clamp speed between 0 and 100
        except ValueError:
            print(f"Error: Invalid speed value in command: {command}")
            return

        # Execute motor movement
        motor_move(motor_index, speed, direction_char)
        print(f"Move: M{motor_index} {direction_char} @ {speed}%")

    else:
        print(f"Unknown command format: {command}")


# --- Main Serial Listener Loop ---

def main():
    # Read the full command line from stdin (USB Serial)
    try:
        command_line = sys.stdin.readline()
        if command_line:
            process_command(command_line)

    except KeyboardInterrupt:
        print("Exiting motor control script.")
        stop_all()
        # This is MicroPython, so we raise the exception to stop the script execution
        raise
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        stop_all()


print("Starting main loop.")
while True:
    main()
    utime.sleep_ms(10) # Use utime.sleep_ms for better Pico performance
