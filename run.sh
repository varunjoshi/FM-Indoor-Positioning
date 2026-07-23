#!/bin/bash
# Linux/Mac launcher for FM Locator

echo "==================================="
echo "FM Indoor Positioning System"
echo "==================================="
echo ""

while true; do
    echo "Choose an option:"
    echo "1. Scan FM band"
    echo "2. Record location"
    echo "3. Find current location"
    echo "4. List locations"
    echo "5. View statistics"
    echo "6. Start web interface"
    echo "7. Calibrate system"
    echo "8. Generate visualizations"
    echo "9. Export data"
    echo "0. Exit"
    echo ""
    
    read -p "Enter choice (0-9): " choice
    
    case $choice in
        1)
            echo ""
            python3 fm_locator.py scan --duration 10 --visualize
            echo ""
            read -p "Press Enter to continue..."
            ;;
        2)
            echo ""
            read -p "Enter location name: " location
            read -p "Enter notes (optional): " notes
            if [ -z "$notes" ]; then
                python3 fm_locator.py record --location "$location"
            else
                python3 fm_locator.py record --location "$location" --notes "$notes"
            fi
            echo ""
            read -p "Press Enter to continue..."
            ;;
        3)
            echo ""
            python3 fm_locator.py locate --duration 10 --visualize
            echo ""
            read -p "Press Enter to continue..."
            ;;
        4)
            echo ""
            python3 fm_locator.py list
            echo ""
            read -p "Press Enter to continue..."
            ;;
        5)
            echo ""
            python3 fm_locator.py stats
            echo ""
            read -p "Press Enter to continue..."
            ;;
        6)
            echo ""
            echo "Starting web server..."
            echo "Open http://localhost:5000 in your browser"
            echo "Press Ctrl+C to stop"
            echo ""
            python3 web_server.py
            ;;
        7)
            echo ""
            python3 fm_locator.py calibrate
            echo ""
            read -p "Press Enter to continue..."
            ;;
        8)
            echo ""
            python3 fm_locator.py visualize
            echo ""
            read -p "Press Enter to continue..."
            ;;
        9)
            echo ""
            read -p "Enter output filename (default: export.csv): " output
            output=${output:-export.csv}
            python3 fm_locator.py export --output "$output"
            echo ""
            read -p "Press Enter to continue..."
            ;;
        0)
            echo "Goodbye!"
            exit 0
            ;;
        *)
            echo "Invalid choice!"
            ;;
    esac
    
    echo ""
done
