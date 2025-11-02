#!/usr/bin/env python3
"""
Excel Listener - Monitors Excel for changes and triggers backend
This is a background process that watches the Excel file for changes
"""

import time
import subprocess
import logging
from pathlib import Path
from datetime import datetime
import json

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/excel_listener.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class ExcelListener:
    """Listens to Excel file for changes and triggers backend"""
    
    def __init__(self, excel_file_path, trigger_file_path):
        self.excel_file_path = excel_file_path
        self.trigger_file_path = trigger_file_path
        self.last_check_time = datetime.now()
        self.running = False
        
    def check_for_trigger(self):
        """Check if Excel has triggered a scrape"""
        try:
            if not Path(self.trigger_file_path).exists():
                return None
            
            # Read trigger file
            with open(self.trigger_file_path, 'r') as f:
                trigger_data = json.load(f)
            
            # Check if trigger is recent (within last minute)
            trigger_time = datetime.fromisoformat(trigger_data['timestamp'])
            time_diff = (datetime.now() - trigger_time).total_seconds()
            
            if time_diff < 60:  # Trigger is recent
                if trigger_data.get('processed', False) == False:
                    return trigger_data
            else:
                # Old trigger, mark as processed
                trigger_data['processed'] = True
                with open(self.trigger_file_path, 'w') as f:
                    json.dump(trigger_data, f)
            
            return None
            
        except Exception as e:
            logger.error(f"Error checking trigger: {e}")
            return None
    
    def trigger_scraping(self, tickers):
        """Trigger the Python scraper"""
        try:
            logger.info(f"Triggering scraping for tickers: {tickers}")
            
            # Get the virtual environment Python executable
            import sys
            import os
            
            # Determine which Python to use
            if sys.platform == 'win32':
                # Use venv Python on Windows
                venv_python = os.path.join(Path(__file__).parent.parent, 'venv', 'Scripts', 'python.exe')
                if os.path.exists(venv_python):
                    python_cmd = venv_python
                    logger.info(f"Using venv Python: {python_cmd}")
                else:
                    python_cmd = 'python'
                    logger.warning(f"Venv Python not found, using system Python: {python_cmd}")
            else:
                python_cmd = 'python3'
            
            # Run the scraper
            result = subprocess.run(
                [python_cmd, 'trigger_scraping.py'] + list(tickers),
                capture_output=True,
                text=True,
                timeout=300,
                cwd=Path(__file__).parent.parent  # Run from project root
            )
            
            if result.returncode == 0:
                logger.info("Scraping completed successfully")
                
                # Mark trigger as processed
                trigger_data = {
                    'timestamp': datetime.now().isoformat(),
                    'tickers': tickers,
                    'processed': True,
                    'status': 'success'
                }
                with open(self.trigger_file_path, 'w') as f:
                    json.dump(trigger_data, f)
                
                return True
            else:
                logger.error(f"Scraping failed: {result.stderr}")
                return False
                
        except subprocess.TimeoutExpired:
            logger.error("Scraping timeout")
            return False
        except Exception as e:
            logger.error(f"Error triggering scraping: {e}")
            return False
    
    def run(self, check_interval=5):
        """Run the listener"""
        self.running = True
        logger.info(f"Starting Excel listener (check every {check_interval} seconds)")
        
        try:
            while self.running:
                # Check for triggers
                trigger = self.check_for_trigger()
                
                if trigger:
                    tickers = trigger.get('tickers', [])
                    if tickers:
                        self.trigger_scraping(tickers)
                
                # Wait before next check
                time.sleep(check_interval)
                
        except KeyboardInterrupt:
            logger.info("Listener stopped by user")
            self.running = False

def main():
    """Main function"""
    # File paths
    excel_file_path = 'excel_frontend/QuarterlyDataAutomation.xlsm'
    trigger_file_path = 'excel_frontend/.trigger.json'
    
    # Create logs directory
    Path('logs').mkdir(exist_ok=True)
    
    print("🔍 Excel Listener - Monitoring Excel for Changes")
    print("=" * 50)
    print(f"Excel File: {excel_file_path}")
    print(f"Trigger File: {trigger_file_path}")
    print("Press Ctrl+C to stop")
    print("=" * 50)
    
    # Create listener
    listener = ExcelListener(excel_file_path, trigger_file_path)
    
    try:
        # Start listening
        listener.run(check_interval=5)  # Check every 5 seconds
    except KeyboardInterrupt:
        print("\n🛑 Listener stopped")

if __name__ == "__main__":
    main()
