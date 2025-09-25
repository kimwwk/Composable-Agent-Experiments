#!/usr/bin/env python3
"""
Simplified script to run main.py with real-time output and timestamped logging.
Usage: python run_with_logging.py
"""

import subprocess
import sys
import os
from datetime import datetime

def create_log_filename():
    """Create a timestamped log filename."""
    timestamp = datetime.now().strftime("%Y%m%d%H%M")
    return f"logs/{timestamp}-main_output.log"

def main():
    """Run main.py and log all output with real-time display."""
    # Ensure logs directory exists
    os.makedirs("logs", exist_ok=True)
    log_filename = create_log_filename()
    
    print(f"Starting main.py...")
    print(f"Logging to: {log_filename}")
    print("-" * 40)
    
    # Start the process
    try:
        with open(log_filename, 'w', encoding='utf-8') as log_file:
            # Write header
            start_time = datetime.now()
            header = f"=== Started at {start_time.strftime('%Y-%m-%d %H:%M:%S')} ===\n"
            log_file.write(header)
            log_file.flush()
            
            # Run process with real-time output
            process = subprocess.Popen(
                [sys.executable, "main.py"],
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,  # Merge stderr into stdout
                universal_newlines=True,
                bufsize=1
            )
            
            # Read and display output line by line
            for line in process.stdout:
                # Print to console
                print(line, end='')
                
                # Write to log with timestamp
                timestamp = datetime.now().strftime("%H:%M:%S")
                log_file.write(f"[{timestamp}] {line}")
                log_file.flush()
            
            # Wait for process to complete
            return_code = process.wait()
            
            # Write footer
            end_time = datetime.now()
            duration = end_time - start_time
            footer = f"\n=== Ended at {end_time.strftime('%Y-%m-%d %H:%M:%S')} ===\n"
            footer += f"=== Duration: {duration} ===\n"
            footer += f"=== Exit code: {return_code} ===\n"
            log_file.write(footer)
    
    except FileNotFoundError:
        print("Error: main.py not found in current directory")
        return 1
    except KeyboardInterrupt:
        print("\nInterrupted by user")
        if 'process' in locals():
            process.terminate()
        return 130
    except Exception as e:
        print(f"Error: {e}")
        return 1
    
    print("-" * 40)
    print(f"Completed with exit code: {return_code}")
    print(f"Duration: {duration}")
    print(f"Log saved to: {log_filename}")
    
    return return_code

if __name__ == "__main__":
    sys.exit(main())