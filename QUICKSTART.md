# Quick Start Guide

## For First-Time Users

### Step 1: Install Python Dependencies
```bash
pip install paramiko
```

### Step 2: Configure Your Servers
```bash
# Copy the example configuration
cp servers_example.txt servers.txt

# Edit with your favorite text editor
notepad servers.txt        # Windows
nano servers.txt           # Linux/Mac
```

### Step 3: Add Your Server Details

Edit `servers.txt`:
```ini
USERNAME=root
PASSWORD=your_actual_password
CONTAINER=conduit
MAX_WORKERS=10

SERVER=your-ip-1:22
SERVER=your-ip-2:2222
SERVER=your-ip-3:9595
```

### Step 4: Run the Monitor

**Fast Version (Recommended for 3+ servers):**
```bash
python conduit_monitor_fast.py
```

---

## Speed Comparison

### Example: 5 Servers

**Before (Sequential):**
```
Connecting to server 1... (30s)
Connecting to server 2... (30s)
Connecting to server 3... (30s)
Connecting to server 4... (30s)
Connecting to server 5... (30s)
Total: ~150 seconds (2.5 minutes)
```

**After (Parallel):**
```
Connecting to all 5 servers simultaneously...
All connections completed in 32.5 seconds
Total: ~32 seconds
```

**Result: 5x faster!** ⚡

---

## Which Script Should I Use?

| Your Situation | Best Script | Why |
|----------------|-------------|-----|
| 5+ servers, need speed | `conduit_monitor_fast.py` | Parallel connections |

---

## Common Issues

### "No module named 'paramiko'"
```bash
pip install paramiko
```

### "Permission denied"
Your SSH credentials are wrong. Check:
- Username is correct (usually `root`)
- Password is correct
- Or SSH key path is correct

### "Container not found"
```bash
# SSH to your server and check the container name
ssh root@your-server-ip
docker ps

# Look at the NAMES column, then update servers.txt:
CONTAINER=actual_container_name
```

### Still slow with fast version?
Increase parallel workers:
```ini
MAX_WORKERS=20  # Try higher values (10-50)
```

---

## Security Tips

✅ **DO:**
- Use SSH keys instead of passwords
- Keep `servers.txt` private
- Set file permissions: `chmod 600 servers.txt`

❌ **DON'T:**
- Commit `servers.txt` to Git with real passwords
- Share your `servers.txt` file
- Use weak passwords

---

## Next Steps

1. ✅ Get it working with 1 server
2. ✅ Add all your servers
3. ✅ Try the fast parallel version
4. ✅ Set up SSH keys for better security
5. ✅ Create a cron job for automatic monitoring

---

**Need help?** Open an issue on GitHub!
