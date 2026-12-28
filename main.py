#!/usr/bin/env python3
"""
Magic Keyboard Switcher - Easily switch your Magic Keyboard between Macs
"""

import subprocess
import json
import re
from pathlib import Path
import click


CONFIG_FILE = Path.home() / ".magic-keyboard-switcher.json"


class BluetoothDevice:
    """Represents a Bluetooth device"""
    
    def __init__(self, address: str, name: str, connected: bool, paired: bool):
        self.address = address
        self.name = name
        self.connected = connected
        self.paired = paired
    
    def __repr__(self):
        status = "connected" if self.connected else "disconnected"
        return f"{self.name} ({self.address}) - {status}"


class BluetoothManager:
    """Manages Bluetooth operations using blueutil"""
    
    @staticmethod
    def check_blueutil():
        """Check if blueutil is installed"""
        try:
            subprocess.run(["blueutil", "--help"], capture_output=True, check=True)
            return True
        except (subprocess.CalledProcessError, FileNotFoundError):
            return False
    
    @staticmethod
    def get_paired_devices():
        """Get list of paired Bluetooth devices"""
        try:
            result = subprocess.run(
                ["blueutil", "--paired"],
                capture_output=True,
                text=True,
                check=True
            )
            
            devices = []
            for line in result.stdout.strip().split('\n'):
                if not line:
                    continue
                
                # Parse the blueutil output
                address_match = re.search(r'address: ([0-9a-f-]+)', line, re.IGNORECASE)
                name_match = re.search(r'name: "([^"]+)"', line)
                connected = "connected" in line and "not connected" not in line
                paired = "paired" in line
                
                if address_match and name_match:
                    device = BluetoothDevice(
                        address=address_match.group(1),
                        name=name_match.group(1),
                        connected=connected,
                        paired=paired
                    )
                    devices.append(device)
            
            return devices
        except subprocess.CalledProcessError as e:
            click.echo(f"Error getting paired devices: {e}", err=True)
            return []
    
    @staticmethod
    def connect_device(address: str):
        """Connect to a Bluetooth device by MAC address"""
        try:
            subprocess.run(
                ["blueutil", "--connect", address],
                capture_output=True,
                check=True
            )
            return True
        except subprocess.CalledProcessError as e:
            click.echo(f"Error connecting to device: {e}", err=True)
            return False
    
    @staticmethod
    def disconnect_device(address: str):
        """Disconnect from a Bluetooth device by MAC address"""
        try:
            subprocess.run(
                ["blueutil", "--disconnect", address],
                capture_output=True,
                check=True
            )
            return True
        except subprocess.CalledProcessError as e:
            click.echo(f"Error disconnecting from device: {e}", err=True)
            return False
    
    @staticmethod
    def unpair_device(address: str):
        """Unpair a Bluetooth device by MAC address (EXPERIMENTAL)"""
        try:
            subprocess.run(
                ["blueutil", "--unpair", address],
                capture_output=True,
                check=True
            )
            return True
        except subprocess.CalledProcessError as e:
            click.echo(f"Error unpairing device: {e}", err=True)
            return False
    
    @staticmethod
    def pair_device(address: str):
        """Pair with a Bluetooth device by MAC address"""
        try:
            subprocess.run(
                ["blueutil", "--pair", address],
                capture_output=True,
                check=True,
                timeout=10
            )
            return True
        except subprocess.TimeoutExpired:
            click.echo("Pairing timed out. Make sure the device is in pairing mode.", err=True)
            return False
        except subprocess.CalledProcessError as e:
            click.echo(f"Error pairing device: {e}", err=True)
            return False
    
    @staticmethod
    def auto_accept_dialog():
        """Use AppleScript to automatically accept Bluetooth connection dialog
        
        Requires Accessibility permissions for Terminal/iTerm.
        Returns True if dialog was found and clicked, False otherwise.
        """
        applescript = '''
        tell application "System Events"
            repeat 40 times
                try
                    -- Check for UserNotificationCenter (notification dialogs)
                    if exists process "UserNotificationCenter" then
                        tell process "UserNotificationCenter"
                            if exists window 1 then
                                try
                                    click button "Connect" of window 1
                                    return true
                                end try
                            end if
                        end tell
                    end if
                    
                    -- Check for SystemUIServer alerts
                    tell process "SystemUIServer"
                        if exists window 1 then
                            try
                                click button "Connect" of window 1
                                return true
                            end try
                        end if
                    end tell
                    
                    -- Check for ControlCenter
                    if exists process "ControlCenter" then
                        tell process "ControlCenter"
                            if exists window 1 then
                                try
                                    click button "Connect" of window 1
                                    return true
                                end try
                            end if
                        end tell
                    end if
                    
                    -- Check for NotificationCenter
                    if exists process "NotificationCenter" then
                        tell process "NotificationCenter"
                            if exists window 1 then
                                try
                                    click button "Connect" of window 1
                                    return true
                                end try
                            end if
                        end tell
                    end if
                    
                on error errMsg
                    -- Continue on error
                end try
                delay 0.3
            end repeat
            return false
        end tell
        '''
        
        try:
            result = subprocess.run(
                ["osascript", "-e", applescript],
                capture_output=True,
                text=True,
                timeout=15
            )
            return result.returncode == 0 and "true" in result.stdout
        except (subprocess.TimeoutExpired, subprocess.CalledProcessError):
            return False


class ConfigManager:
    """Manages device configuration"""
    
    @staticmethod
    def load_config():
        """Load configuration from file"""
        if not CONFIG_FILE.exists():
            return {}
        
        try:
            with open(CONFIG_FILE, 'r') as f:
                return json.load(f)
        except json.JSONDecodeError:
            click.echo("Warning: Config file is corrupted. Starting fresh.", err=True)
            return {}
    
    @staticmethod
    def save_config(config):
        """Save configuration to file"""
        with open(CONFIG_FILE, 'w') as f:
            json.dump(config, f, indent=2)
    
    @staticmethod
    def add_device(alias: str, address: str, name: str):
        """Add a device to the configuration"""
        config = ConfigManager.load_config()
        config[alias] = {
            "address": address,
            "name": name
        }
        ConfigManager.save_config(config)
    
    @staticmethod
    def remove_device(alias: str):
        """Remove a device from the configuration"""
        config = ConfigManager.load_config()
        if alias in config:
            del config[alias]
            ConfigManager.save_config(config)
            return True
        return False
    
    @staticmethod
    def get_device(alias: str):
        """Get device info by alias"""
        config = ConfigManager.load_config()
        return config.get(alias)


@click.group()
def cli():
    """Magic Keyboard Switcher - Easily switch your Magic Keyboard between Macs"""
    if not BluetoothManager.check_blueutil():
        click.echo("Error: blueutil is not installed. Install it with: brew install blueutil", err=True)
        raise click.Abort()


@cli.command()
def list_devices():
    """List all paired Bluetooth devices"""
    devices = BluetoothManager.get_paired_devices()
    
    if not devices:
        click.echo("No paired devices found.")
        return
    
    click.echo("\nPaired Bluetooth Devices:")
    click.echo("-" * 80)
    for device in devices:
        status = click.style("●", fg="green") if device.connected else click.style("○", fg="red")
        click.echo(f"{status} {device.name}")
        click.echo(f"  Address: {device.address}")
        click.echo()


@cli.command()
def profiles():
    """List saved device profiles"""
    config = ConfigManager.load_config()
    
    if not config:
        click.echo("No saved profiles. Use 'add' to save a device profile.")
        return
    
    click.echo("\nSaved Device Profiles:")
    click.echo("-" * 80)
    for alias, info in config.items():
        click.echo(f"Alias: {click.style(alias, fg='cyan', bold=True)}")
        click.echo(f"  Name: {info['name']}")
        click.echo(f"  Address: {info['address']}")
        click.echo()


@cli.command()
@click.argument('alias')
@click.option('--address', '-a', help='Device MAC address (e.g., c4-14-11-01-b8-7c)')
@click.option('--name', '-n', help='Device name')
def add(alias, address, name):
    """Add a device profile for quick switching"""
    
    # If address not provided, show list of devices to choose from
    if not address:
        devices = BluetoothManager.get_paired_devices()
        if not devices:
            click.echo("No paired devices found.")
            return
        
        click.echo("\nSelect a device:")
        for i, device in enumerate(devices, 1):
            click.echo(f"{i}. {device.name} ({device.address})")
        
        choice = click.prompt("\nEnter device number", type=int)
        if 1 <= choice <= len(devices):
            selected = devices[choice - 1]
            address = selected.address
            name = name or selected.name
        else:
            click.echo("Invalid selection.")
            return
    
    if not name:
        name = click.prompt("Enter device name")
    
    ConfigManager.add_device(alias, address, name)
    click.echo(f"✓ Added profile '{alias}' for {name} ({address})")


@cli.command()
@click.argument('alias')
def remove(alias):
    """Remove a saved device profile"""
    if ConfigManager.remove_device(alias):
        click.echo(f"✓ Removed profile '{alias}'")
    else:
        click.echo(f"Profile '{alias}' not found.")


@cli.command()
@click.argument('alias')
def connect(alias):
    """Connect to a saved device profile"""
    device_info = ConfigManager.get_device(alias)
    
    if not device_info:
        click.echo(f"Profile '{alias}' not found. Use 'add' to create it.")
        return
    
    address = device_info['address']
    name = device_info['name']
    
    click.echo(f"Connecting to {name}...")
    if BluetoothManager.connect_device(address):
        click.echo(f"✓ Connected to {name}")
    else:
        click.echo(f"✗ Failed to connect to {name}")


@cli.command()
@click.argument('alias')
@click.option('--force', '-f', is_flag=True, help='Unpair the device to prevent auto-reconnect')
def disconnect(alias, force):
    """Disconnect from a saved device profile
    
    Use --force to unpair the device completely, which prevents automatic reconnection.
    This is useful for Magic Keyboards that keep trying to reconnect.
    """
    device_info = ConfigManager.get_device(alias)
    
    if not device_info:
        click.echo(f"Profile '{alias}' not found. Use 'add' to create it.")
        return
    
    address = device_info['address']
    name = device_info['name']
    
    if force:
        click.echo(f"Unpairing {name} (prevents auto-reconnect)...")
        if BluetoothManager.unpair_device(address):
            click.echo(f"✓ Unpaired {name}")
            click.echo(f"Note: You'll need to manually pair the device again or use 'pair {alias}'")
        else:
            click.echo(f"✗ Failed to unpair {name}")
    else:
        click.echo(f"Disconnecting from {name}...")
        if BluetoothManager.disconnect_device(address):
            click.echo(f"✓ Disconnected from {name}")
            click.echo("Note: Device may auto-reconnect. Use --force to unpair completely.")
        else:
            click.echo(f"✗ Failed to disconnect from {name}")


@cli.command()
@click.argument('alias')
@click.option('--manual', '-m', is_flag=True, help='Open System Settings for manual pairing')
@click.option('--auto-accept', '-a', is_flag=True, help='Automatically accept connection dialog (requires Accessibility permissions)')
def pair(alias, manual, auto_accept):
    """Pair with a saved device (after unpairing)
    
    This command uses automatic pairing by attempting to connect.
    For Magic Keyboards, this works if the keyboard is turned on and in range.
    
    Use --auto-accept to automatically click the connection dialog (requires Accessibility).
    """
    device_info = ConfigManager.get_device(alias)
    
    if not device_info:
        click.echo(f"Profile '{alias}' not found. Use 'add' to create it.")
        return
    
    address = device_info['address']
    name = device_info['name']
    
    if manual:
        # Manual pairing through System Settings
        click.echo(f"Opening System Settings to pair with {name} manually...")
        click.echo()
        click.echo("Steps:")
        click.echo("1. Turn on your device")
        click.echo("2. Look for it in the Bluetooth settings")
        click.echo("3. Click 'Connect'")
        click.echo()
        
        import subprocess
        subprocess.run(["open", "x-apple.systempreferences:com.apple.BluetoothSettings"])
        
        click.echo(f"Device: {name}")
        click.echo(f"Address: {address}")
        click.echo()
        click.echo("Press Enter when pairing is complete...")
        input()
        
        # Check if device is now connected
        result = subprocess.run(["blueutil", "--is-connected", address], capture_output=True, text=True)
        if result.stdout.strip() == "1":
            click.echo(f"✓ {name} is now connected!")
        else:
            click.echo(f"⚠ Device may be paired but not connected. Try 'connect {alias}'")
    else:
        # Automatic pairing via connect
        click.echo(f"Pairing and connecting to {name}...")
        click.echo("Make sure the device is turned on and in range.")
        
        if auto_accept:
            click.echo("Auto-accept is enabled - will automatically click connection dialog.")
            click.echo("Note: Check Console.app for 'osascript' logs if this doesn't work.")
            click.echo()
            
            # Start auto-accept in background thread
            import threading
            import time
            
            auto_accept_result = [False]  # Use list to allow modification in thread
            
            def run_auto_accept():
                auto_accept_result[0] = BluetoothManager.auto_accept_dialog()
            
            auto_accept_thread = threading.Thread(target=run_auto_accept)
            auto_accept_thread.daemon = True
            auto_accept_thread.start()
            
            # Small delay to let the thread start
            time.sleep(0.5)
        else:
            click.echo("You may see a connection request dialog - click 'Connect' to approve.")
            click.echo("(Use --auto-accept to automatically approve next time)")
            click.echo()
        
        # Using --connect automatically pairs if not already paired
        if BluetoothManager.connect_device(address):
            click.echo(f"✓ Successfully paired and connected to {name}")
        else:
            click.echo(f"✗ Failed to pair/connect to {name}")
            click.echo()
            click.echo("Troubleshooting:")
            click.echo("  • Make sure the device is turned on")
            click.echo("  • Move the device closer to this Mac")
            click.echo("  • Try manual pairing: 'pair {alias} --manual'")
            click.echo("  • Check if another Mac is connected to it")
            if not auto_accept:
                click.echo("  • Use --auto-accept to automatically accept the connection dialog")


@cli.command()
@click.argument('from_alias')
@click.argument('to_alias')
@click.option('--force', '-f', is_flag=True, help='Unpair the source device to prevent auto-reconnect')
def switch(from_alias, to_alias, force):
    """Switch from one device to another
    
    Use --force to unpair the source device, preventing it from auto-reconnecting.
    This is recommended for Magic Keyboards that aggressively try to reconnect.
    """
    
    # Disconnect/unpair from first device
    from_device = ConfigManager.get_device(from_alias)
    if from_device:
        if force:
            click.echo(f"Unpairing {from_device['name']} to prevent auto-reconnect...")
            BluetoothManager.unpair_device(from_device['address'])
        else:
            click.echo(f"Disconnecting from {from_device['name']}...")
            BluetoothManager.disconnect_device(from_device['address'])
    
    # Small delay to ensure disconnect completes
    import time
    time.sleep(1)
    
    # Connect to second device
    to_device = ConfigManager.get_device(to_alias)
    if not to_device:
        click.echo(f"Profile '{to_alias}' not found.")
        return
    
    click.echo(f"Connecting to {to_device['name']}...")
    if BluetoothManager.connect_device(to_device['address']):
        click.echo(f"✓ Switched to {to_device['name']}")
        if force and from_device:
            click.echo(f"Note: {from_device['name']} was unpaired. Use 'pair {from_alias}' to pair it again.")
    else:
        click.echo(f"✗ Failed to connect to {to_device['name']}")
        click.echo(f"The device may need to be paired first. Try: 'pair {to_alias}'")


@cli.command()
@click.argument('alias')
def release(alias):
    """Unpair a device to release it for another Mac
    
    This completely unpairs the device, preventing auto-reconnection.
    Use this when switching the keyboard to another Mac.
    """
    device_info = ConfigManager.get_device(alias)
    
    if not device_info:
        click.echo(f"Profile '{alias}' not found. Use 'add' to create it.")
        return
    
    address = device_info['address']
    name = device_info['name']
    
    click.echo(f"Releasing {name} (unpairing)...")
    if BluetoothManager.unpair_device(address):
        click.echo(f"✓ Released {name}")
        click.echo()
        click.echo("Next steps:")
        click.echo("  • On THIS Mac: The device is unpaired and won't auto-reconnect")
        click.echo(f"  • On ANOTHER Mac: Pair the device through System Settings > Bluetooth")
        click.echo(f"  • To use on THIS Mac again: Run 'pair {alias}'")
    else:
        click.echo(f"✗ Failed to release {name}")


def main():
    cli()


if __name__ == "__main__":
    main()
