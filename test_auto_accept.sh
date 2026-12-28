#!/bin/bash

echo "Starting comprehensive auto-accept test..."
echo "Monitoring for Bluetooth prompts..."
echo "Trigger the pairing now!"
echo ""

osascript << 'EOF'
tell application "System Events"
    repeat 50 times
        try
            -- Get ALL application processes and check each one
            set allProcs to name of every application process
            
            repeat with procName in allProcs
                try
                    tell application process procName
                        -- Check for ANY window
                        if (count of windows) > 0 then
                            repeat with w from 1 to (count of windows)
                                try
                                    set theWindow to window w
                                    set winTitle to ""
                                    try
                                        set winTitle to name of theWindow
                                    end try
                                    
                                    -- Look for Bluetooth-related text
                                    if winTitle contains "Connection" or winTitle contains "Bluetooth" or winTitle contains "C4:14:11" then
                                        do shell script "echo '>>> FOUND POTENTIAL DIALOG in " & procName & ": " & winTitle & "'"
                                        
                                        -- List all UI elements
                                        set allElements to every UI element of theWindow
                                        do shell script "echo 'UI element count: " & (count of allElements) & "'"
                                        
                                        -- List buttons
                                        set allButtons to every button of theWindow
                                        do shell script "echo 'Button count: " & (count of allButtons) & "'"
                                        repeat with btn in allButtons
                                            try
                                                set btnName to name of btn
                                                do shell script "echo 'Button: " & btnName & "'"
                                            end try
                                        end repeat
                                        
                                        -- Try clicking Connect
                                        try
                                            click button "Connect" of theWindow
                                            do shell script "echo '✓ SUCCESS: Clicked Connect!'"
                                            return "SUCCESS"
                                        on error e1
                                            do shell script "echo 'Failed to click Connect: " & e1 & "'"
                                            -- Try button 1 or 2
                                            try
                                                click button 1 of theWindow
                                                do shell script "echo '✓ SUCCESS: Clicked button 1'"
                                                return "SUCCESS"
                                            end try
                                        end try
                                    end if
                                end try
                            end repeat
                        end if
                    end tell
                end try
            end repeat
            
        on error errMsg
            -- Continue silently
        end try
        
        delay 0.2
    end repeat
    
    do shell script "echo '[TIMEOUT] No Bluetooth dialog found'"
    return "TIMEOUT"
end tell
EOF

echo ""
echo "Test completed"
