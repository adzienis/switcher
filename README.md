# Magic Keyboard Switcher

Easily switch your Magic Keyboard (or any Bluetooth device) between multiple Macs with a single command.

## The Problem

When sharing a Magic Keyboard between two Macs, you typically need to:
1. Turn the keyboard off
2. Remove it from Bluetooth devices on the first Mac
3. Turn the keyboard back on
4. Reconnect it to the second Mac

**Even worse**: Magic Keyboards aggressively try to auto-reconnect to the last Mac, making switching frustrating!

This script automates the entire process and provides strategies to handle auto-reconnection.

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
# Normal disconnect (device may auto-reconnect)
uv run python main.py disconnect work-keyboard

# Force unpair (prevents auto-reconnect)
uv run python main.py disconnect work-keyboard --force
```

**Important**: Magic Keyboards automatically try to reconnect. Use `--force` to unpair completely.

#### Pair a device

After unpairing, you'll need to pair the device again:

```bash
uv run python main.py pair work-keyboard
```

#### Release a device for another Mac

Unpair the device so it can connect to another Mac:

```bash
uv run python main.py release work-keyboard
```

#### Switch between devices

```bash
# Normal switch (device may auto-reconnect to first Mac)
uv run python main.py switch current-device new-device

# Force switch (unpairs from first Mac, recommended for Magic Keyboards)
uv run python main.py switch current-device new-device --force
```

This disconnects from the first device and connects to the second in one command.

**Recommended for Magic Keyboards**: Use `--force` to unpair from the source device, preventing auto-reconnection.

### Remove a profile

```bash
uv run python main.py remove work-keyboard
```

## Quick Start Example

### For Magic Keyboards (Recommended Approach)

Magic Keyboards aggressively auto-reconnect. Here's the workflow:

**First Time Setup on Mac 1:**
```bash
# Add the keyboard profile (select from list)
uv run python main.py add mac1

# Keyboard should already be paired via System Settings
uv run python main.py connect mac1
```

**Switching to Mac 2:**
```bash
# On Mac 1: Release the keyboard (unpairs it)
uv run python main.py release mac1

# On Mac 2: Add profile and pair manually
uv run python main.py add mac2
uv run python main.py pair mac2
# This opens System Settings - manually connect the keyboard
```

**Switching back to Mac 1:**
```bash
# On Mac 2: Release the keyboard
uv run python main.py release mac2

# On Mac 1: Pair it again (manually via System Settings)
uv run python main.py pair mac1
```

**Note**: Magic Keyboards require manual pairing through System Settings. The `pair` command will open System Settings for you and guide you through the process.

### For Other Bluetooth Devices

If your device doesn't auto-reconnect aggressively:

```bash
# Add your work Mac's device
uv run python main.py add work
# Select your device from the list

# Add your personal Mac's device  
uv run python main.py add personal
# Select the same device

# Switch between Macs
uv run python main.py disconnect work
uv run python main.py connect personal
```

## Understanding Auto-Reconnection

**The Issue**: Magic Keyboards (and some other Apple devices) automatically try to reconnect to the last paired Mac. Even after disconnecting, they will keep trying to reconnect within seconds.

**Why This Happens**: This is a macOS Bluetooth feature designed for convenience - your keyboard should "just work" when you open your Mac. However, it becomes a problem when sharing between multiple Macs.

**The Solution**: We provide two strategies:

1. **Normal Disconnect** (`disconnect`): Disconnects the device, but it remains paired and may auto-reconnect
   - Good for: Quick, temporary disconnections
   - Bad for: Switching between Macs (device will try to reconnect)

2. **Force Unpair** (`disconnect --force` or `release`): Completely unpairs the device
   - Good for: Switching between Macs, preventing auto-reconnect
   - Bad for: Requires re-pairing next time you use it
   - **Recommended for Magic Keyboards**

### Recommended Workflows

#### Workflow 1: Daily Switcher (Best for Magic Keyboards)

If you switch frequently between two Macs:

```bash
# On Mac 1 (when done working):
uv run python main.py release mac1

# On Mac 2 (when starting work):
uv run python main.py pair mac2
```

#### Workflow 2: Occasional Switch

If you rarely switch:

```bash
# On current Mac:
uv run python main.py disconnect current --force

# On new Mac:
uv run python main.py pair new
```

#### Workflow 3: Using Switch Command

The switch command combines disconnect + connect:

```bash
# Without force (device may reconnect to first Mac)
uv run python main.py switch mac1 mac2

# With force (recommended - unpairs from first Mac)
uv run python main.py switch mac1 mac2 --force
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

**Pairing fails or times out?**
- Magic Keyboards cannot be paired programmatically via `blueutil`
- Use the manual pairing method: `uv run python main.py pair [alias]`
- This opens System Settings where you can pair manually
- Alternatively, pair directly: System Settings > Bluetooth > Connect

**Device not connecting after pairing?**
- Make sure the device is turned on
- Try: `uv run python main.py connect [alias]`
- Check if paired: `uv run python main.py list-devices`

**Keyboard keeps reconnecting to the wrong Mac?**
- This is the auto-reconnect issue
- Solution: Use `release` on the current Mac before switching
- `uv run python main.py release [alias]` completely unpairs the device

**blueutil not found?**
- Install it: `brew install blueutil`

**Permission issues?**
- macOS may require Bluetooth permissions for Terminal/your shell
- Go to System Settings > Privacy & Security > Bluetooth

## Credits

Built to solve the problem described in [this Reddit thread](https://www.reddit.com/r/MacOS/comments/vytkja/how_to_share_magic_keyboard_between_two_macs/).

Uses [blueutil](https://github.com/toy/blueutil) for Bluetooth management.