#!/usr/bin/env python3
"""
Test script to verify enhanced listener logging
"""

import logging
from pathlib import Path
from datetime import datetime
import json

# Configure detailed logging
logging.basicConfig(
    level=logging.DEBUG,  # Set to DEBUG for maximum detail
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/test_listener.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

def test_trigger_file():
    """Test trigger file reading and logging"""
    
    print("=" * 80)
    print("TESTING ENHANCED LISTENER LOGGING")
    print("=" * 80)
    
    trigger_file = Path("excel_frontend/.trigger.json")
    
    if trigger_file.exists():
        print(f"✅ Trigger file exists: {trigger_file}")
        
        try:
            with open(trigger_file, 'r') as f:
                trigger_data = json.load(f)
            
            print(f"📋 Trigger file contents:")
            print(json.dumps(trigger_data, indent=2))
            
            print(f"\n🔍 Analysis:")
            print(f"  - Tickers: {trigger_data.get('tickers', 'Not found')}")
            print(f"  - Timestamp: {trigger_data.get('timestamp', 'Not found')}")
            print(f"  - Processed: {trigger_data.get('processed', 'Not found')}")
            print(f"  - Status: {trigger_data.get('status', 'Not found')}")
            
            if 'error' in trigger_data:
                print(f"  - Error: {trigger_data['error']}")
            
            # Calculate age
            try:
                trigger_time = datetime.fromisoformat(trigger_data.get('timestamp', ''))
                time_diff = (datetime.now() - trigger_time).total_seconds()
                print(f"  - Age: {time_diff:.1f} seconds")
            except:
                print(f"  - Age: Could not calculate")
            
        except json.JSONDecodeError as e:
            print(f"❌ JSON decode error: {e}")
        except Exception as e:
            print(f"❌ Error reading trigger file: {e}")
    else:
        print(f"❌ Trigger file not found: {trigger_file}")
        print(f"   This is normal if Excel hasn't triggered scraping yet")
    
    print("=" * 80)

def check_listener_log():
    """Check the listener log file"""
    
    print("\n" + "=" * 80)
    print("CHECKING LISTENER LOG")
    print("=" * 80)
    
    log_file = Path("logs/excel_listener.log")
    
    if log_file.exists():
        print(f"✅ Log file exists: {log_file}")
        print(f"📊 File size: {log_file.stat().st_size} bytes")
        
        # Show last 50 lines
        with open(log_file, 'r', encoding='utf-8', errors='ignore') as f:
            lines = f.readlines()
            
            print(f"\n📄 Last 50 lines of listener log:")
            print("-" * 80)
            
            for line in lines[-50:]:
                print(line.rstrip())
    else:
        print(f"❌ Log file not found: {log_file}")
        print(f"   Listener may not have been started yet")
    
    print("=" * 80)

def check_scraper_log():
    """Check the scraper log file"""
    
    print("\n" + "=" * 80)
    print("CHECKING SCRAPER LOG")
    print("=" * 80)
    
    log_file = Path("logs/enhanced_scraper.log")
    
    if log_file.exists():
        print(f"✅ Log file exists: {log_file}")
        print(f"📊 File size: {log_file.stat().st_size} bytes")
        
        # Show last 50 lines
        with open(log_file, 'r', encoding='utf-8', errors='ignore') as f:
            lines = f.readlines()
            
            print(f"\n📄 Last 50 lines of scraper log:")
            print("-" * 80)
            
            for line in lines[-50:]:
                print(line.rstrip())
    else:
        print(f"⚠️ Enhanced scraper log not found")
    
    print("=" * 80)

def main():
    """Main test function"""
    
    print("\n🔍 DIAGNOSTIC TEST FOR ENHANCED LISTENER LOGGING")
    print(f"⏰ Test time: {datetime.now().isoformat()}")
    print()
    
    # Test trigger file
    test_trigger_file()
    
    # Check logs
    check_listener_log()
    check_scraper_log()
    
    print("\n" + "=" * 80)
    print("DIAGNOSTIC TEST COMPLETE")
    print("=" * 80)
    print("\n📋 NEXT STEPS:")
    print("1. If trigger file exists, check its contents above")
    print("2. Review the listener log to see what happened")
    print("3. Check the scraper log for detailed scraping information")
    print("4. If there are errors, the detailed logs will show the cause")
    print()

if __name__ == "__main__":
    main()
