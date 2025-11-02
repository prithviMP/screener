#!/usr/bin/env python3
"""
Excel Listener - Monitors Excel for changes and triggers backend
This is a background process that watches the Excel file for changes
"""

import time
import subprocess
import logging
import sys
from pathlib import Path
from datetime import datetime
import json

# Configure logging (UTF-8 file, emoji-safe console)
class _EmojiSafeFilter(logging.Filter):
    def filter(self, record: logging.LogRecord) -> bool:
        try:
            enc = sys.stdout.encoding or 'cp1252'
            # Safely strip characters the console can't encode
            record.msg = str(record.msg).encode(enc, errors='ignore').decode(enc, errors='ignore')
        except Exception:
            # As a fallback, coerce to ascii
            record.msg = str(record.msg).encode('ascii', errors='ignore').decode('ascii', errors='ignore')
        return True

formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')

file_handler = logging.FileHandler('logs/excel_listener.log', encoding='utf-8')
file_handler.setFormatter(formatter)

stream_handler = logging.StreamHandler()
stream_handler.setFormatter(formatter)
stream_handler.addFilter(_EmojiSafeFilter())

logging.basicConfig(level=logging.INFO, handlers=[file_handler, stream_handler])
logger = logging.getLogger(__name__)

class ExcelListener:
    """Listens to Excel file for changes and triggers backend"""
    
    def __init__(self, excel_file_path, trigger_file_path):
        self.excel_file_path = excel_file_path
        self.trigger_file_path = trigger_file_path
        self.last_check_time = datetime.now()
        self.running = False
        
    def check_for_trigger(self):
        """Check if Excel has triggered a scrape with enhanced logging"""
        try:
            if not Path(self.trigger_file_path).exists():
                logger.debug(f"📭 No trigger file found at: {self.trigger_file_path}")
                return None
            
            logger.debug(f"🔍 Checking trigger file: {self.trigger_file_path}")
            
            # Read trigger file
            with open(self.trigger_file_path, 'r') as f:
                trigger_data = json.load(f)
            
            logger.debug(f"📋 Trigger file contents: {json.dumps(trigger_data, indent=2)}")
            
            # Check if trigger is recent (within last minute)
            trigger_time = datetime.fromisoformat(trigger_data['timestamp'])
            time_diff = (datetime.now() - trigger_time).total_seconds()
            
            logger.debug(f"⏰ Trigger age: {time_diff:.1f} seconds")
            
            if time_diff < 300:  # Trigger is recent (extended to 5 minutes)
                if trigger_data.get('processed', False) == False:
                    logger.info(f"✅ NEW TRIGGER DETECTED for tickers: {trigger_data.get('tickers', 'unknown')}")
                    logger.info(f"⏰ Trigger age: {time_diff:.1f} seconds")
                    logger.info(f"📊 Status: {trigger_data.get('status', 'pending')}")
                    return trigger_data
                else:
                    logger.debug(f"⏭️ Trigger already processed (status: {trigger_data.get('status', 'unknown')})")
            else:
                # Old trigger, mark as processed
                logger.debug(f"⏭️ Trigger is old ({time_diff:.1f} seconds), marking as processed")
                trigger_data['processed'] = True
                with open(self.trigger_file_path, 'w') as f:
                    json.dump(trigger_data, f)
            
            return None
            
        except json.JSONDecodeError as e:
            logger.error(f"❌ JSON decode error in trigger file: {e}")
            logger.error(f"File path: {self.trigger_file_path}")
            return None
        except Exception as e:
            logger.error(f"❌ Error checking trigger: {e}")
            import traceback
            logger.error(f"Traceback: {traceback.format_exc()}")
            return None
    
    def trigger_scraping(self, tickers):
        """Trigger the Python scraper with enhanced logging"""
        try:
            logger.info(f"=" * 60)
            logger.info(f"🚀 STARTING SCRAPING PROCESS")
            logger.info(f"📊 Tickers: {tickers}")
            logger.info(f"⏰ Timestamp: {datetime.now().isoformat()}")
            
            # Get the virtual environment Python executable
            import sys
            import os
            
            # Determine which Python to use
            if sys.platform == 'win32':
                # Use venv Python on Windows
                venv_python = os.path.join(Path(__file__).parent.parent, 'venv', 'Scripts', 'python.exe')
                if os.path.exists(venv_python):
                    python_cmd = venv_python
                    logger.info(f"✅ Using venv Python: {python_cmd}")
                else:
                    python_cmd = 'python'
                    logger.warning(f"⚠️ Venv Python not found at: {venv_python}")
                    logger.warning(f"⚠️ Using system Python: {python_cmd}")
                    # Check if system python works
                    try:
                        python_version = subprocess.run([python_cmd, '--version'], 
                                                         capture_output=True, text=True, timeout=5)
                        logger.info(f"📌 System Python version: {python_version.stdout.strip()}")
                    except Exception as e:
                        logger.error(f"❌ System Python check failed: {e}")
            else:
                python_cmd = 'python3'
            
            # Log working directory
            wd = Path(__file__).parent.parent
            logger.info(f"📁 Working directory: {wd}")
            logger.info(f"📁 Absolute path: {wd.absolute()}")
            
            # Check if trigger_scraping.py exists
            trigger_script = wd / 'trigger_scraping.py'
            if trigger_script.exists():
                logger.info(f"✅ Found trigger_scraping.py at: {trigger_script}")
            else:
                logger.error(f"❌ trigger_scraping.py NOT FOUND at: {trigger_script}")
                return False
            
            # Prepare command
            cmd_list = [python_cmd, 'trigger_scraping.py'] + list(tickers)
            logger.info(f"🔧 Command: {' '.join(cmd_list)}")
            logger.info(f"⏱️ Timeout: 600 seconds (10 minutes)")
            
            # Log current environment
            logger.info(f"🔍 Environment check:")
            logger.info(f"   - Platform: {sys.platform}")
            logger.info(f"   - Python path: {sys.executable}")
            logger.info(f"   - Current directory: {os.getcwd()}")
            
            # Run the scraper with extended timeout (10 minutes for comprehensive data)
            logger.info(f"🚀 Launching scraping subprocess...")
            start_time = datetime.now()
            
            result = subprocess.run(
                cmd_list,
                capture_output=True,
                text=True,
                timeout=600,  # Extended to 10 minutes for comprehensive scraping
                cwd=wd  # Run from project root
            )
            
            end_time = datetime.now()
            duration = (end_time - start_time).total_seconds()
            logger.info(f"⏱️ Scraping completed in {duration:.2f} seconds")
            
            # Log stdout and stderr
            if result.stdout:
                logger.info("📤 STDOUT:")
                for line in result.stdout.split('\n'):
                    if line.strip():
                        logger.info(f"   {line}")
            
            if result.stderr:
                logger.info("📤 STDERR:")
                for line in result.stderr.split('\n'):
                    if line.strip():
                        logger.warning(f"   {line}")
            
            # Check return code
            logger.info(f"📊 Return code: {result.returncode}")
            
            if result.returncode == 0:
                logger.info("✅ SCRAPING COMPLETED SUCCESSFULLY")
                
                # Mark trigger as processed
                trigger_data = {
                    'timestamp': datetime.now().isoformat(),
                    'tickers': tickers,
                    'processed': True,
                    'status': 'success',
                    'duration_seconds': duration
                }
                with open(self.trigger_file_path, 'w') as f:
                    json.dump(trigger_data, f)
                
                logger.info(f"=" * 60)
                return True
            else:
                logger.error("❌ SCRAPING FAILED")
                logger.error(f"Return code: {result.returncode}")
                if result.stderr:
                    logger.error(f"Error output: {result.stderr}")
                
                # Mark trigger as processed but failed
                trigger_data = {
                    'timestamp': datetime.now().isoformat(),
                    'tickers': tickers,
                    'processed': True,
                    'status': 'failed',
                    'return_code': result.returncode,
                    'error': result.stderr[:500] if result.stderr else "Unknown error"
                }
                with open(self.trigger_file_path, 'w') as f:
                    json.dump(trigger_data, f)
                
                logger.info(f"=" * 60)
                return False
                
        except subprocess.TimeoutExpired as e:
            logger.error("⏱️ SCRAPING TIMEOUT")
            logger.error(f"Timeout after: {e.timeout} seconds")
            logger.error("The scraping process took too long (> 10 minutes)")
            logger.error("Possible causes:")
            logger.error("  - Network issues")
            logger.error("  - Screener.in rate limiting")
            logger.error("  - Complex company data processing")
            
            # Mark trigger as processed but timed out
            trigger_data = {
                'timestamp': datetime.now().isoformat(),
                'tickers': tickers,
                'processed': True,
                'status': 'timeout',
                'error': 'Scraping process exceeded 10 minute timeout'
            }
            with open(self.trigger_file_path, 'w') as f:
                json.dump(trigger_data, f)
            
            logger.info(f"=" * 60)
            return False
            
        except FileNotFoundError as e:
            logger.error("❌ FILE NOT FOUND ERROR")
            logger.error(f"Python executable not found: {python_cmd}")
            logger.error(f"Error details: {e}")
            logger.error("Please ensure Python is installed and in PATH")
            logger.info(f"=" * 60)
            return False
            
        except Exception as e:
            logger.error("❌ UNEXPECTED ERROR TRIGGERING SCRAPING")
            logger.error(f"Error type: {type(e).__name__}")
            logger.error(f"Error message: {str(e)}")
            import traceback
            logger.error(f"Traceback:\n{traceback.format_exc()}")
            
            # Mark trigger as processed but with error
            trigger_data = {
                'timestamp': datetime.now().isoformat(),
                'tickers': tickers,
                'processed': True,
                'status': 'error',
                'error': str(e)
            }
            with open(self.trigger_file_path, 'w') as f:
                json.dump(trigger_data, f)
            
            logger.info(f"=" * 60)
            return False
    
    def run(self, check_interval=5):
        """Run the listener with enhanced logging"""
        self.running = True
        logger.info("=" * 80)
        logger.info("🚀 EXCEL LISTENER STARTING")
        logger.info("=" * 80)
        logger.info(f"📊 Listening for triggers every {check_interval} seconds")
        logger.info(f"📁 Trigger file path: {self.trigger_file_path}")
        logger.info(f"📁 Excel file path: {self.excel_file_path}")
        logger.info(f"⏱️ Timeout per scrape: 600 seconds (10 minutes)")
        logger.info("=" * 80)
        
        loop_count = 0
        
        try:
            while self.running:
                loop_count += 1
                
                # Log every 12 iterations (1 minute at 5 sec intervals)
                if loop_count % 12 == 0:
                    logger.info(f"🔄 Listener running... (check #{loop_count}, {loop_count * check_interval} seconds elapsed)")
                
                # Check for triggers
                trigger = self.check_for_trigger()
                
                if trigger:
                    logger.info("🎯 TRIGGER DETECTED - Processing...")
                    tickers = trigger.get('tickers', [])
                    if tickers:
                        logger.info(f"📊 Processing {len(tickers)} ticker(s): {tickers}")
                        start_time = datetime.now()
                        success = self.trigger_scraping(tickers)
                        end_time = datetime.now()
                        duration = (end_time - start_time).total_seconds()
                        
                        if success:
                            logger.info(f"✅ Trigger processing completed successfully in {duration:.2f} seconds")
                        else:
                            logger.error(f"❌ Trigger processing failed after {duration:.2f} seconds")
                    else:
                        logger.warning("⚠️ Trigger has no tickers")
                else:
                    # Only log debug messages occasionally
                    if loop_count % 60 == 0:  # Every 5 minutes
                        logger.debug("💤 No triggers detected, waiting...")
                
                # Wait before next check
                time.sleep(check_interval)
                
        except KeyboardInterrupt:
            logger.info("🛑 Listener stopped by user (Ctrl+C)")
            self.running = False
        except Exception as e:
            logger.error(f"❌ Listener error: {e}")
            import traceback
            logger.error(f"Traceback: {traceback.format_exc()}")
            self.running = False
        
        logger.info("=" * 80)
        logger.info(f"🛑 EXCEL LISTENER STOPPED")
        logger.info(f"📊 Total loops: {loop_count}")
        logger.info(f"⏱️ Total runtime: {loop_count * check_interval} seconds")
        logger.info("=" * 80)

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
