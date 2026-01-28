# Magic Keyboard Switcher

Easily switch your Magic Keyboard (or any Bluetooth device) between multiple Macs with a single command.

## The Problem

When sharing a Magic Keyboard between two Macs, you typically need to:
1. Turn the keyboard off
2. Remove it from Bluetooth devices on the first Mac
3. Turn the keyboard back on
4. Reconnect it to the second Mac

This script automates the entire process!

## Installation

### Prerequisites

- macOS
- Python 3.11+
- Homebrew

### Install blueutil

```bash
brew install blueutil
```

### Install the script

```bash
# Clone or navigate to the project directory
cd magic_keyboard_switcher

# Install dependencies with uv
uv sync
```

## Usage

### Run the script

You can run the script directly with uv:

```bash
uv run python main.py [command]
```

Or create an alias for convenience (add to your `~/.zshrc` or `~/.bashrc`):

```bash
alias kb-switch="uv run python ~/path/to/magic_keyboard_switcher/main.py"
```

Then use it as:

```bash
kb-switch list-devices
kb-switch connect work
```

### Available Commands

#### List all paired Bluetooth devices

```bash
uv run python main.py list-devices
```

This shows all paired Bluetooth devices with their connection status.

#### Add a device profile

```bash
# Interactive mode (recommended)
uv run python main.py add work-keyboard

# Or specify details manually
uv run python main.py add work-keyboard --address c4-14-11-01-b8-7c --name "Magic Keyboard"
```

This saves the device with an alias for easy switching.

#### List saved profiles

```bash
uv run python main.py profiles
```

#### Connect to a device

```bash
uv run python main.py connect work-keyboard
```

#### Disconnect from a device

```bash
uv run python main.py disconnect work-keyboard
```

#### Switch between devices

```bash
uv run python main.py switch current-device new-device
```

This disconnects from the first device and connects to the second in one command.

### Remove a profile

```bash
uv run python main.py remove work-keyboard
```

## Quick Start Example

1. **Set up your devices:**

```bash
# Add your work Mac's keyboard
uv run python main.py add work
# Select your Magic Keyboard from the list

# Add your personal Mac's keyboard  
uv run python main.py add personal
# Select the same keyboard
```

2. **Switch between Macs:**

```bash
# On your work Mac, when switching to personal Mac
uv run python main.py disconnect work

# On your personal Mac
uv run python main.py connect personal
```

Or use the switch command:

```bash
uv run python main.py switch work personal
```

## Configuration

Device profiles are stored in `~/.magic-keyboard-switcher.json`

Example configuration:

```json
{
  "work": {
    "address": "c4-14-11-01-b8-7c",
    "name": "Magic Keyboard with Numeric Keypad"
  },
  "personal": {
    "address": "c4-14-11-01-b8-7c",
    "name": "Magic Keyboard with Numeric Keypad"
  }
}
```

## Tips

- Create shell aliases for even faster switching:
  ```bash
  # Add to your ~/.zshrc or ~/.bashrc
  alias kb-work="uv run python /path/to/main.py connect work"
  alias kb-personal="uv run python /path/to/main.py connect personal"
  ```

- Use the same alias on both Macs to make switching consistent

## Troubleshooting

**Device not connecting?**
- Make sure the device is turned on
- Try disconnecting first: `uv run python main.py disconnect [alias]`
- Check if the device is paired: `uv run python main.py list-devices`

**blueutil not found?**
- Install it: `brew install blueutil`

**Permission issues?**
- macOS may require Bluetooth permissions for Terminal/your shell

## Credits

Built to solve the problem described in [this Reddit thread](https://www.reddit.com/r/MacOS/comments/vytkja/how_to_share_magic_keyboard_between_two_macs/).

Uses [blueutil](https://github.com/toy/blueutil) for Bluetooth management.