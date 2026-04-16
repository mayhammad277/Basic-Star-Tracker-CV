



import serial
import threading
import time

from final_final_star_command_nofft_lpf_temp_match_main import *
global ser 


ser = serial.Serial('/dev/serial0', 115200, timeout=1)


def read_tele():
        #while True:
        received_data = ser.readline().decode('utf-8')
        if received_data:
            print(f'Received: {received_data}')

def write_tele(give_tele):
        #while True:

        ser.write(give_tele)
        time.sleep(1)

def process_tele():
    pass



# Create threads
read_thread = threading.Thread(target=read_thread)
write_thread = threading.Thread(target=write_thread)
process_thread = threading.Thread(target=main_command,args=(angle_dist,to_tele,get_orient,detect,status))

# Start threads
read_thread.start()
write_thread.start()
process_thread.start()

# Wait for threads to finish (if needed)
read_thread.join()
write_thread.join()
process_thread.join()

# Close serial connection (if needed)
ser.close()
