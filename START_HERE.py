#!/usr/bin/env python3
"""
START HERE - Binance Meme Coin Tracker
Quick setup and launch guide
"""

import os
import sys
import subprocess
import platform

print("""
╔════════════════════════════════════════════════════════════╗
║                                                            ║
║   📊 Binance Meme Coin Tracker                            ║
║   Real-Time Technical Analysis Engine                     ║
║                                                            ║
║   🚀 Quick Start Guide                                    ║
║                                                            ║
╚════════════════════════════════════════════════════════════╝
""")

print("📋 Project Contents:")
print("✅ Complete Flask web application")
print("✅ Real-time Binance WebSocket integration")
print("✅ Advanced technical analysis (RSI, MACD, EMA, etc.)")
print("✅ Beautiful dark theme UI")
print("✅ Trading signals (BUY/SELL/HOLD)")
print("✅ Comprehensive documentation")
print("")

# Three options
print("═" * 60)
print("🎯 CHOOSE YOUR SETUP METHOD:")
print("═" * 60)
print("")

print("Option 1: FASTEST (Recommended) ⚡")
print("───────────────────────────────────")
if platform.system() == 'Windows':
    print("  Run: setup.bat")
else:
    print("  Run: bash setup.sh")
print("")

print("Option 2: MANUAL SETUP 🔧")
print("────────────────────────")
print("  1. python3 -m venv venv")
if platform.system() == 'Windows':
    print("  2. venv\\Scripts\\activate")
else:
    print("  2. source venv/bin/activate")
print("  3. pip install -r requirements.txt")
print("  4. python test_analysis.py  (optional)")
print("  5. python app.py")
print("  6. Open: http://localhost:5000")
print("")

print("Option 3: DOCKER 🐳")
print("───────────────────")
print("  1. docker build -t binance-tracker .")
print("  2. docker run -p 5000:5000 binance-tracker")
print("  3. Open: http://localhost:5000")
print("")

print("═" * 60)
print("📖 DOCUMENTATION:")
print("═" * 60)
print("• README.md          - Complete guide & features")
print("• QUICK_REFERENCE.md - Common tasks & tips")
print("• API_DOCS.md        - Technical API reference")
print("• DEVELOPMENT.md     - Architecture & development")
print("• PROJECT_SUMMARY.md - Full project overview")
print("")

print("═" * 60)
print("🎓 GETTING HELP:")
print("═" * 60)
print("1. Run tests:        python test_analysis.py")
print("2. Check config:     Edit config.py")
print("3. View logs:        Check browser console (F12)")
print("4. Troubleshoot:     See QUICK_REFERENCE.md")
print("")

print("═" * 60)
print("⚠️  IMPORTANT:")
print("═" * 60)
print("• This is for EDUCATION purposes only")
print("• NOT financial or investment advice")
print("• Always PAPER TRADE first (no real money)")
print("• Start with very small amounts")
print("• ALWAYS use stop losses")
print("• Understand the risk")
print("")

print("═" * 60)
print("🚀 START NOW:")
print("═" * 60)
print("")

choice = input("Ready to start? Proceed with option [1/2/3] or [q]uit? > ").strip().lower()

if choice == '1':
    if platform.system() == 'Windows':
        print("\nLaunching setup.bat...")
        os.system('setup.bat')
    else:
        print("\nLaunching setup.sh...")
        os.system('bash setup.sh')
elif choice == '2':
    print("\n📖 Manual setup instructions above")
    print("Go step-by-step through Option 2")
elif choice == '3':
    print("\n🐳 Docker setup instructions above")
    print("Run the commands for Option 3")
elif choice == 'q':
    print("\n👋 Goodbye! Check documentation when you're ready.")
    sys.exit(0)
else:
    print("\n❓ Invalid choice. Please run this script again.")
    sys.exit(1)
