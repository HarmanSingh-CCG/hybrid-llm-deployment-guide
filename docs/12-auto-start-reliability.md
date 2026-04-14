# Auto-Start & Reliability

## LaunchAgent Pattern (macOS)

Both your reverse proxy and inference server should auto-start on login and restart on crash.

**Template plist:**

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN"
  "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.your-org.service-name</string>
    <key>ProgramArguments</key>
    <array>
        <string>/path/to/executable</string>
        <string>arg1</string>
    </array>
    <key>WorkingDirectory</key>
    <string>/path/to/project</string>
    <key>EnvironmentVariables</key>
    <dict>
        <key>YOUR_VAR</key>
        <string>value</string>
    </dict>
    <key>RunAtLoad</key>
    <true/>
    <key>KeepAlive</key>
    <true/>
    <key>StandardOutPath</key>
    <string>/path/to/logs/stdout.log</string>
    <key>StandardErrorPath</key>
    <string>/path/to/logs/stderr.log</string>
</dict>
</plist>
```

**Install:**

```bash
cp my-service.plist ~/Library/LaunchAgents/com.your-org.service-name.plist
launchctl load ~/Library/LaunchAgents/com.your-org.service-name.plist
```

**For Python scripts, use the venv Python directly** — LaunchAgents can't run `source activate`:

```xml
<key>ProgramArguments</key>
<array>
    <string>/path/to/project/.venv/bin/python</string>
    <string>my_server.py</string>
</array>
```

## Always-On Configuration

```bash
# Prevent sleep, auto-restart after power failure
sudo pmset -a sleep 0 displaysleep 0 disksleep 0 autorestart 1

# Verify
pmset -g | grep -E "sleep|autorestart"
```

## LaunchAgent Gotcha: Throttling

If a LaunchAgent crashes too many times in quick succession, macOS throttles it (exit code 78). It won't restart for ~10 minutes. When debugging:

```bash
# Force restart despite throttle
launchctl kickstart -kp gui/$(id -u)/com.your-org.service-name

# Nuclear option: remove and re-add
launchctl remove com.your-org.service-name
sleep 10
launchctl load ~/Library/LaunchAgents/com.your-org.service-name.plist
```

---
[<- Previous: Open WebUI Setup](11-open-webui.md) | [Home](../README.md) | [Next: Performance Reference ->](13-performance-reference.md)
