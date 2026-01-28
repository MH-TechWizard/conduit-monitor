# Psiphon Conduit Status Monitor

A Python tool to monitor multiple Psiphon Conduit servers via SSH and display real-time statistics in a clean table format.

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

## Features

- 🚀 **Parallel Connections** - Connect to multiple servers simultaneously for fast results
- 📊 **Real-time Stats** - Live monitoring of clients, bandwidth, upload/download, and uptime
- 🔐 **Secure Auth** - Support for both SSH keys and password authentication
- ⚡ **Fast** - Monitor 10+ servers in under 30 seconds
- 📝 **Easy Config** - Simple text file configuration
- 💾 **Export Results** - Save output to file for reporting

## Quick Start

### Installation

1. **Clone the repository**
```bash
git clone https://github.com/yourusername/conduit-monitor.git
cd conduit-monitor
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

### Configuration

1. **Copy the example config**
```bash
cp servers_example.txt servers.txt
```

2. **Edit `servers.txt`** with your server details:
```ini
# SSH Credentials
USERNAME=root
PASSWORD=your_password_here

# Docker container name
CONTAINER=conduit

# Maximum parallel connections
MAX_WORKERS=10

# Your servers
SERVER=your-server-ip-1:22
SERVER=your-server-ip-2:2222
SERVER=your-server-ip-3:9595
```

### Usage

**Fast Parallel Version (Recommended)**
```bash
python conduit_monitor_fast.py
```

## Output Example

```
================================================================================================
Psiphon Conduit Status Monitor - 2026-01-28 14:30:15
================================================================================================
Hostname             | Status       | Max Clients  | Clients  | Bandwidth    | Upload       | Download     | Uptime       | Avg Download Mbps
------------------------------------------------------------------------------------------------
Server-1       | ✓ Connected  | 200          | 195      | 5.0 Mbps     | 12.4 GB      | 156.8 GB     | 48h15m32s    | 32.45 Mbps
Server-2       | ✓ Connected  | 200          | 187      | 5.0 Mbps     | 10.2 GB      | 142.3 GB     | 48h10m18s    | 29.87 Mbps
Server-3       | ✓ Connected  | 150          | 143      | 10.0 Mbps    | 8.5 GB       | 98.2 GB      | 36h05m45s    | 27.12 Mbps
================================================================================================

Total Clients across all servers: 525
Total Upload: 31.10 GB
Total Download: 397.30 GB
```

## Available Scripts

| Script | Description | Best For |
|--------|-------------|----------|
| `conduit_monitor_fast.py` | Parallel connections, fastest | **Production use with many servers** |

## Configuration Options

### servers.txt Format

```ini
# Authentication
USERNAME=root                          # SSH username
PASSWORD=your_password                 # SSH password (or use KEY_PATH)
KEY_PATH=/path/to/ssh/key             # SSH private key path (optional)

# Docker Settings
CONTAINER=conduit                      # Docker container name

# Performance
MAX_WORKERS=10                         # Parallel connections (1-20)

# Servers
SERVER=ip_address:port                 # Add multiple SERVER lines
```

### JSON Config (config.json)

```json
{
  "ssh": {
    "username": "root",
    "password": "your_password",
    "key_path": null
  },
  "servers": [
    {
      "name": "Server 1",
      "host": "192.168.1.1",
      "port": 22,
      "container": "conduit"
    }
  ]
}
```

## Requirements

- Python 3.8 or higher
- SSH access to servers
- Docker running on target servers
- Psiphon Conduit container

## Performance

| Servers | Sequential | Parallel | Speedup |
|---------|-----------|----------|---------|
| 5       | ~150s     | ~30s     | 5x      |
| 10      | ~300s     | ~35s     | 8.5x    |
| 20      | ~600s     | ~40s     | 15x     |

*Note: Times may vary based on network latency and server response*

## Troubleshooting

### Connection Issues

**Permission denied (publickey)**
```bash
# Make sure your SSH key has correct permissions
chmod 600 ~/.ssh/id_rsa

# Or add your key to the server
ssh-copy-id root@your-server-ip
```

**Container not found**
```bash
# Check the actual container name
ssh root@your-server-ip
docker ps

# Update servers.txt with correct name
CONTAINER=your_actual_container_name
```

**Slow performance**
```bash
# Use the fast parallel version
python conduit_monitor_fast.py

# Increase parallel workers in servers.txt
MAX_WORKERS=20
```

## Security Notes

- ⚠️ **Never commit `servers.txt` with real passwords to Git**
- 🔑 Use SSH keys instead of passwords when possible
- 🔒 Ensure `servers.txt` has restrictive permissions: `chmod 600 servers.txt`
- 🚫 Add `servers.txt` to `.gitignore`

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- Built for monitoring [Psiphon Conduit](https://github.com/SamNet-dev/conduit-manager) servers
- Uses [Paramiko](https://www.paramiko.org/) for SSH connections

## Support

If you encounter any issues or have questions:

1. Check the [Troubleshooting](#troubleshooting) section
2. Search existing [Issues](https://github.com/yourusername/conduit-monitor/issues)
3. Open a new issue with details about your problem

---

**Made with ❤️ for FREE IRAN**
