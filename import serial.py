import serial
import time
import threading
import os
from datetime import datetime
import openpyxl  # <--- NEW LIBRARY FOR EXCEL

# --- CONFIGURATION ---
ARDUINO_PORT = 'COM3'   # <--- CHECK YOUR PORT
BAUD_RATE = 9600
FILE_NAME = "attendance.xlsx" # <--- CHANGED TO EXCEL
TOTAL_STUDENTS = 150    # Class size

# --- STUDENT DATABASE ---
STUDENT_DB = {
    "DCE71F88": "2023ICTS01",
    "D3DA3214": "2023ICTS02",
    "0C464B84": "2023ICTS03",
    "D38FB429": "2023ICTS04"
}

# --- GLOBAL VARIABLES ---
is_logging = False      
stop_thread = False     
scanned_ids = set()     
attendance_count = 0    
current_subject = "Unknown" # <--- NEW GLOBAL TO STORE SUBJECT

# --- HELPER: INITIALIZE EXCEL FILE ---
def initialize_excel():
    """Creates the Excel file with headers if it doesn't exist."""
    if not os.path.exists(FILE_NAME):
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Attendance"
        # Create Headers
        ws.append(["Student ID", "Date", "Time", "Subject"])
        wb.save(FILE_NAME)
        print(f"[SYSTEM] Created new Excel file: {FILE_NAME}")

def log_to_excel(student_id, timestamp_str):
    """Saves a row to the Excel file safely."""
    try:
        wb = openpyxl.load_workbook(FILE_NAME)
        ws = wb.active
        
        # Split timestamp into Date and Time for cleaner Excel columns
        dt_obj = datetime.strptime(timestamp_str, "%Y-%m-%d %H:%M:%S")
        date_only = dt_obj.strftime("%Y-%m-%d")
        time_only = dt_obj.strftime("%H:%M:%S")
        
        # Append the row
        ws.append([student_id, date_only, time_only, current_subject])
        
        wb.save(FILE_NAME)
    except PermissionError:
        print(f" ⚠️ [ERROR] Could not save to Excel! Is {FILE_NAME} open? Please close it.")
    except Exception as e:
        print(f" ⚠️ [ERROR] Excel save failed: {e}")

def read_serial_data():
    global attendance_count
    try:
        ser = serial.Serial(ARDUINO_PORT, BAUD_RATE, timeout=1)
        time.sleep(2) 
        print(f"\n[SYSTEM] Connected to {ARDUINO_PORT} successfully.")
        
        while not stop_thread:
            if is_logging:
                if ser.in_waiting > 0:
                    try:
                        line = ser.readline().decode('utf-8').strip()
                        
                        # --- 1. HANDLE SYSTEM MESSAGES ---
                        if line.startswith("LOG:"):
                            message = line.replace("LOG:", "").strip()
                            print(f" 🔔 [SYSTEM MESSAGE] {message}")
                            
                        # --- 2. HANDLE STUDENT IDs ---
                        elif len(line) > 4 and "System" not in line and "Door" not in line:
                            
                            raw_uid = line.replace("ID:", "")
                            
                            # A. Check Registration
                            if raw_uid in STUDENT_DB:
                                final_student_id = STUDENT_DB[raw_uid]
                                
                                # Tell Arduino to Open Door
                                ser.write(b'1')  
                                
                                # B. Duplicate Check
                                if final_student_id in scanned_ids:
                                    print(f" ⚠️  [ALREADY READ] {final_student_id} is already marked present.")
                                else:
                                    # C. New Valid Student
                                    scanned_ids.add(final_student_id)
                                    attendance_count += 1 
                                    
                                    now = datetime.now()
                                    timestamp = now.strftime("%Y-%m-%d %H:%M:%S")
                                    
                                    print(f" ✅ [ACCESS GRANTED] {final_student_id} | Time: {timestamp} | Count: {attendance_count}/{TOTAL_STUDENTS}")
                                    
                                    # --- SAVE TO EXCEL ---
                                    log_to_excel(final_student_id, timestamp)
                            else:
                                # D. Unregistered Card
                                print(f" ❌ [ACCESS DENIED] Unknown Card: {raw_uid}")

                    except Exception:
                        pass 
            
            time.sleep(0.05) 
        ser.close()
        print("[SYSTEM] Serial connection closed.")

    except Exception as e:
        print(f"[ERROR] Could not connect to Arduino: {e}")

# --- MAIN MENU ---
def main_menu():
    global is_logging, stop_thread, scanned_ids, attendance_count, current_subject

    # Ensure Excel file exists before starting
    initialize_excel()

    listener = threading.Thread(target=read_serial_data)
    listener.start()

    print("\n--- ATTENDANCE SYSTEM MANAGER (EXCEL VERSION) ---")
    print(" [1] START Logging (New Class)")
    print(" [0] STOP System and Exit")
    print("-----------------------------------")

    while True:
        try:
            user_input = input("\nEnter Command (1 or 0): ")

            if user_input == '1':
                if not is_logging:
                    # Capture the subject and store in Global variable
                    current_subject = input("ENTER THE SUBJECT: ").strip().upper()
                    print(f"WELCOME FOR THE {current_subject}")
                    
                    scanned_ids.clear()
                    attendance_count = 0
                    print(f">>> Memory Cleared. Count reset to 0/{TOTAL_STUDENTS}.")
                    
                    is_logging = True
                    print("\n>>> SYSTEM STARTED. Waiting for ID cards...")
                else:
                    print(">>> System is ALREADY running!")

            elif user_input == '0':
                print("\n>>> STOPPING SYSTEM...")
                is_logging = False
                stop_thread = True
                listener.join()
                print(f">>> Final Count: {attendance_count}/{TOTAL_STUDENTS}")
                print(f">>> Data saved to {FILE_NAME}")
                print(">>> Goodbye!")
                break
            
            else:
                print("Invalid input.")
                
        except KeyboardInterrupt:
            stop_thread = True
            break

if __name__ == "__main__":
    main_menu()