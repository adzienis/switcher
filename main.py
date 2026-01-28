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
def disconnect(alias):
    """Disconnect from a saved device profile"""
    device_info = ConfigManager.get_device(alias)
    
    if not device_info:
        click.echo(f"Profile '{alias}' not found. Use 'add' to create it.")
        return
    
    address = device_info['address']
    name = device_info['name']
    
    click.echo(f"Disconnecting from {name}...")
    if BluetoothManager.disconnect_device(address):
        click.echo(f"✓ Disconnected from {name}")
    else:
        click.echo(f"✗ Failed to disconnect from {name}")


@cli.command()
@click.argument('from_alias')
@click.argument('to_alias')
def switch(from_alias, to_alias):
    """Switch from one device to another (disconnect from first, connect to second)"""
    
    # Disconnect from first device
    from_device = ConfigManager.get_device(from_alias)
    if from_device:
        click.echo(f"Disconnecting from {from_device['name']}...")
        BluetoothManager.disconnect_device(from_device['address'])
    
    # Connect to second device
    to_device = ConfigManager.get_device(to_alias)
    if not to_device:
        click.echo(f"Profile '{to_alias}' not found.")
        return
    
    click.echo(f"Connecting to {to_device['name']}...")
    if BluetoothManager.connect_device(to_device['address']):
        click.echo(f"✓ Switched to {to_device['name']}")
    else:
        click.echo(f"✗ Failed to connect to {to_device['name']}")


def main():
    cli()


if __name__ == "__main__":
    main()
