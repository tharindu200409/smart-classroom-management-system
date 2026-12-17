import serial
import time
import threading
import os
from datetime import datetime
import xlwings as xw
import pythoncom  # Required for threading

# --- CONFIGURATION ---
ARDUINO_PORT = 'COM3'   # <--- CHECK YOUR PORT
BAUD_RATE = 9600
TOTAL_STUDENTS = 150    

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
current_subject = "Unknown" 
current_filename = None # <--- STORES THE NAME OF THE CURRENT FILE

# --- HELPER: CREATE/OPEN SPECIFIC LECTURE FILE ---
def setup_lecture_file(subject_name):
    """Creates a unique file for the lecture based on Subject + Date"""
    
    # 1. Clean up the subject name (remove spaces/bad characters)
    clean_subject = subject_name.strip().replace(" ", "_").upper()
    
    # 2. Get today's date
    today_str = datetime.now().strftime("%Y-%m-%d")
    
    # 3. Create the filename: e.g., "Attendance_JAVA_2025-10-21.xlsx"
    filename = f"Attendance_{clean_subject}_{today_str}.xlsx"
    
    # 4. Check if file exists. If not, create it with headers.
    if not os.path.exists(filename):
        import openpyxl
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Attendance"
        ws.append(["Student ID", "Date", "Time", "Subject"])
        wb.save(filename)
        print(f"[SYSTEM] Created NEW file: {filename}")
    else:
        print(f"[SYSTEM] Found existing file: {filename}. Appending data...")

    # 5. Open it in Excel so we can see it live
    try:
        xw.Book(filename)
        print(f"[SYSTEM] Live Excel opened: {filename}")
        return filename
    except Exception as e:
        print(f"[ERROR] Could not open Excel: {e}")
        return None

def read_serial_data():
    # Enable Excel connection in this background thread
    pythoncom.CoInitialize()

    global attendance_count, current_filename
    
    # We will connect to the sheet only when logging starts
    wb = None
    sheet = None

    try:
        ser = serial.Serial(ARDUINO_PORT, BAUD_RATE, timeout=1)
        time.sleep(2) 
        print(f"\n[SYSTEM] Connected to {ARDUINO_PORT} successfully.")
        
        while not stop_thread:
            if is_logging:
                
                # --- CONNECT TO THE CORRECT EXCEL FILE ---
                # If we don't have a sheet, or the filename changed, reconnect.
                try:
                    if current_filename and (wb is None or wb.name != current_filename):
                        # Connect to the specific book we created
                        wb = xw.Book(current_filename)
                        sheet = wb.sheets[0]
                except Exception:
                    # If Excel was closed by accident, wait and try again
                    pass

                # --- READ ARDUINO DATA ---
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
                                    timestamp_str = now.strftime("%Y-%m-%d %H:%M:%S")
                                    
                                    print(f" ✅ [ACCESS GRANTED] {final_student_id} | Count: {attendance_count}/{TOTAL_STUDENTS}")
                                    
                                    # --- SAVE TO LIVE EXCEL ---
                                    if sheet:
                                        try:
                                            dt_obj = datetime.strptime(timestamp_str, "%Y-%m-%d %H:%M:%S")
                                            date_only = dt_obj.strftime("%Y-%m-%d")
                                            time_only = dt_obj.strftime("%H:%M:%S")

                                            # Find next empty row
                                            if sheet.range('A2').value is None:
                                                next_row = 2
                                            else:
                                                next_row = sheet.range('A' + str(sheet.cells.last_cell.row)).end('up').row + 1
                                            
                                            # Write Data
                                            sheet.range(f'A{next_row}').value = [final_student_id, date_only, time_only, current_subject]
                                            sheet.range(f'A{next_row}').select()
                                        except Exception as e:
                                            print(f" [EXCEL ERROR] {e}")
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
    global is_logging, stop_thread, scanned_ids, attendance_count, current_subject, current_filename

    listener = threading.Thread(target=read_serial_data)
    listener.start()

    print("\n--- ATTENDANCE SYSTEM MANAGER (SEPARATE FILES) ---")
    print(" [1] START Logging (Creates New File)")
    print(" [0] STOP System and Exit")
    print("-----------------------------------")

    while True:
        try:
            user_input = input("\nEnter Command (1 or 0): ")

            if user_input == '1':
                if not is_logging:
                    # 1. Ask for Subject Name First
                    raw_subject = input("ENTER THE SUBJECT NAME: ").strip()
                    if not raw_subject:
                        print("Subject cannot be empty!")
                        continue
                        
                    current_subject = raw_subject.upper()
                    
                    # 2. Setup the specific file for this subject
                    current_filename = setup_lecture_file(current_subject)
                    
                    if current_filename:
                        # 3. Reset counters
                        scanned_ids.clear()
                        attendance_count = 0
                        print(f">>> Memory Cleared. Count reset to 0/{TOTAL_STUDENTS}.")
                        
                        # 4. Start Logging
                        is_logging = True
                        print(f"\n>>> SYSTEM STARTED for {current_subject}. Waiting for ID cards...")
                    else:
                        print(">>> FAILED to create Excel file. System did not start.")
                else:
                    print(">>> System is ALREADY running! Press 0 to stop first.")

            elif user_input == '0':
                print("\n>>> STOPPING SYSTEM...")
                is_logging = False
                stop_thread = True
                listener.join()
                
                # Try to save the workbook one last time
                if current_filename:
                    try:
                        xw.Book(current_filename).save()
                        print(f">>> SAVED FILE: {current_filename}")
                    except:
                        pass
                        
                print(">>> Goodbye!")
                break
            
            else:
                print("Invalid input.")
                
        except KeyboardInterrupt:
            stop_thread = True
            break

if __name__ == "__main__":
    main_menu()