# Get Public IP Address Script

A Python script for Home Assistant that retrieves the current WAN (Internet) IP address and detects changes to trigger notifications.

## Overview

This script queries multiple public IP providers to reliably fetch your current external IP address. It tracks changes to your IP and integrates seamlessly with Home Assistant automations for notifications when your WAN IP changes.

## Features

- **Multi-provider failover**: Uses three different services with random provider selection
- **Validation**: Ensures responses are valid IP addresses
- **Persistence**: Tracks previous IP in `previous_ip.txt` for change detection
- **Debug mode**: Detailed logging for troubleshooting
- **Script-relative paths**: Works correctly regardless of working directory

## Requirements

- Python 3.12+
- No external dependencies (uses standard library only)

## Usage

### Basic Usage

```bash
python3 get_public_ip.py
```

Returns the current public IP address:
```
203.0.113.42
```

### Debug Mode

Enable detailed logging to see which provider is used, validation steps, and file operations:

```bash
python3 get_public_ip.py --debug
```

Output example:
```
[DEBUG] Starting get_public_ip script
[DEBUG] Provider evaluation order: ['https://ident.me', 'https://api.ipify.org', 'https://ifconfig.me/ip']
[DEBUG] Trying provider: https://ident.me
[DEBUG] Fetching IP from provider: https://ident.me
[DEBUG] Received response from https://ident.me: '203.0.113.42'
[DEBUG] Validated IP address: 203.0.113.42
[DEBUG] Valid IP found: 203.0.113.42 (provider https://ident.me)
[DEBUG] Read previous IP from file: ''
[DEBUG] IP changed from '' to '203.0.113.42'; updating file
[DEBUG] Writing current IP to file: 203.0.113.42
203.0.113.42
```

### Error Handling

If all providers fail or return invalid data:
```
Failed to retrieve IP Address
```

## How It Works

1. **Provider Selection**: Randomly shuffles three providers and queries them in order
2. **Validation**: Checks that responses are valid IP addresses using Python's `ipaddress` module
3. **Comparison**: Compares retrieved IP against `previous_ip.txt` (created on first run with empty content)
4. **Update**: Writes new IP to file only if it differs from the stored value
5. **Output**: Returns the IP address to stdout

## File Location

- **Script**: `get_public_ip.py`
- **IP History**: `previous_ip.txt` (created automatically in same directory as script)

The script always uses the same directory as its location, so it works correctly even when called from other directories.

## Home Assistant Integration

### Automation: Notify on WAN IP Change

This script is designed to work with a Home Assistant automation that monitors for IP changes and sends notifications.

**Trigger**: When WAN IP Address changes state or attributes  
**Action**: Send a notification

### Setup Steps

1. Place `get_public_ip.py` in a directory accessible to Home Assistant (e.g., `/config/scripts/`)

2. Create a shell command in `configuration.yaml`:
   ```yaml
   shell_command:
     get_wan_ip: python3 /config/scripts/get_public_ip.py
   ```

3. Create or update a template sensor to capture the result:
   ```yaml
   template:
     - sensor:
         - name: "WAN IP Address"
           unique_id: wan_ip_address
           command: "python3 /config/scripts/get_public_ip.py"
           unit_of_measurement: ""
   ```

4. Create an automation to notify on IP change:
   ```yaml
   automation:
     - alias: "Notify on WAN IP Change"
       trigger:
         - platform: state
           entity_id: sensor.wan_ip_address
       action:
         - service: notify.notify
           data:
             title: "WAN IP Changed"
             message: "New IP: {{ states('sensor.wan_ip_address') }}"
   ```

## Providers

The script uses these public IP services:
- `https://api.ipify.org`
- `https://ifconfig.me/ip`
- `https://ident.me`

Providers are queried in random order for load distribution. If one fails, the next is tried.

## Troubleshooting

### Debug Mode
Run with `--debug` flag to see detailed output of each step, provider queries, and validation results.

### Network Issues
If all providers fail:
- Check internet connectivity
- Verify firewall/proxy doesn't block these services
- Try running with `--debug` to see which provider failed and why

### File Permissions
Ensure the script has write permissions in its directory (needed to create/update `previous_ip.txt`).

## Return Values

| Scenario | Output |
|----------|--------|
| Valid IP found | `XXX.XXX.XXX.XXX` |
| All providers failed | `Failed to retrieve IP Address` |

## Exit Codes

- `0`: Successful execution (regardless of whether IP was found)
- `1`: Runtime error (check stderr)

---

Created for Home Assistant WAN IP monitoring and change notifications.
