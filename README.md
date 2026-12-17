
# Smart Classroom Management System

An Arduino-based smart classroom system that combines RFID-based student attendance tracking and automated door access with an infrared-based fire detection and water suppression system.

## Project Overview

This project consists of two main systems.

### 1. RFID-Based Attendance Tracking System

- Students provide their ID using an RFID sensor.
- A C++ program validates the student ID.
- If the ID is valid, the M18 motor is activated to open the door.
- A Python program exports attendance records into an Excel file.

### 2. Automated Fire Detection and Suppression System

- An IR sensor detects fire.
- Arduino Uno processes the sensor input.
- A relay module controls the water pump.
- The pump releases water towards the detected fire location.

## Technologies & Components

### Programming
- C++
- Python

### Hardware
- Arduino Uno
- RFID Sensor
- M18 Motor
- IR Sensor
- Relay Module
- Water Pump
- Power Supply Units

### Data Export
- Excel

## Main Objectives

- Automate student identification and attendance tracking.
- Provide controlled classroom door access.
- Detect fire using an infrared sensor.
- Automate water pump activation through a relay-controlled system.

## Project Structure

- RFID Attendance Tracking
- Automated Door Access
- Fire Detection
- Water Suppression
- Attendance Export

## Project Type

Hardware-Based System | Embedded Systems | Automation
