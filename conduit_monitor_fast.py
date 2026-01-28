#!/usr/bin/env python3
"""
Psiphon Conduit Status Monitor - Fast Parallel Version
Connects to all servers simultaneously for faster results
"""

import paramiko
import re
import sys
from datetime import datetime
from typing import List, Dict, Optional
from concurrent.futures import ThreadPoolExecutor, as_completed
import threading


class ConduitMonitor:
    """Monitor Psiphon Conduit status across multiple servers"""
    
    def __init__(self, username: str, password: Optional[str] = None, key_path: Optional[str] = None):
        self.username = username
        self.password = password
        self.key_path = key_path
        self.print_lock = threading.Lock()  # Thread-safe printing
        
    def connect_ssh(self, host: str, port: int = 22) -> paramiko.SSHClient:
        client = paramiko.SSHClient()
        client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        
        try:
            if self.key_path:
                client.connect(hostname=host, port=port, username=self.username,
                             key_filename=self.key_path, timeout=10)
            else:
                client.connect(hostname=host, port=port, username=self.username,
                             password=self.password, timeout=10)
            return client
        except Exception as e:
            raise Exception(f"Connection failed: {str(e)}")
    
    def parse_conduit_stats(self, logs: str) -> Dict:
        stats_lines = re.findall(r'\[STATS\].*', logs)
        
        if not stats_lines:
            return None
        
        last_stat = stats_lines[-1]
        
        stats = {
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'connecting': 0,
            'connected': 0,
            'upload_gb': 0.0,
            'download_gb': 0.0,
            'uptime': 'N/A'
        }
        
        connecting_match = re.search(r'Connecting:\s*(\d+)', last_stat)
        connected_match = re.search(r'Connected:\s*(\d+)', last_stat)
        upload_match = re.search(r'Up:\s*([\d.]+)\s*GB', last_stat)
        download_match = re.search(r'Down:\s*([\d.]+)\s*GB', last_stat)
        uptime_match = re.search(r'Uptime:\s*(\S+)', last_stat)
        
        if connecting_match:
            stats['connecting'] = int(connecting_match.group(1))
        if connected_match:
            stats['connected'] = int(connected_match.group(1))
        if upload_match:
            stats['upload_gb'] = float(upload_match.group(1))
        if download_match:
            stats['download_gb'] = float(download_match.group(1))
        if uptime_match:
            stats['uptime'] = uptime_match.group(1)
        
        return stats
    
    def get_conduit_status(self, client: paramiko.SSHClient, container_name: str = "conduit") -> Dict:
        commands = {
            'hostname': 'hostname',
            'container_status': f'docker inspect {container_name} --format "{{{{.State.Status}}}}" 2>/dev/null || echo "not found"',
            'recent_logs': f'docker logs --tail 100 {container_name} 2>&1',
            'max_clients': f'docker inspect {container_name} --format "{{{{range .Args}}}}{{{{.}}}} {{{{end}}}}" 2>/dev/null | grep -oP "(?<=--max-clients )\\d+" || echo "200"',
            'bandwidth_limit': f'docker inspect {container_name} --format "{{{{range .Args}}}}{{{{.}}}} {{{{end}}}}" 2>/dev/null | grep -oP "(?<=--bandwidth-limit )[0-9.]+" || echo "5.0"',
            'container_start_time': f'docker inspect {container_name} --format "{{{{.State.StartedAt}}}}" 2>/dev/null || echo "unknown"',
        }
        
        results = {}
        
        for key, command in commands.items():
            try:
                stdin, stdout, stderr = client.exec_command(command)
                output = stdout.read().decode('utf-8', errors='ignore')
                results[key] = output.strip()
            except Exception as e:
                results[key] = ''
        
        stats = self.parse_conduit_stats(results.get('recent_logs', ''))
        if stats:
            results['stats'] = stats
        
        return results
    
    def monitor_single_server(self, server: Dict) -> Dict:
        """Monitor a single server (thread-safe)"""
        host = server.get('host')
        port = server.get('port', 22)
        container = server.get('container', 'conduit')
        
        with self.print_lock:
            print(f"Connecting to {host}:{port}...")
        
        try:
            client = self.connect_ssh(host, port)
            
            with self.print_lock:
                print(f"✓ Connected to {host}:{port}")
            
            status_data = self.get_conduit_status(client, container)
            client.close()
            
            return status_data
            
        except Exception as e:
            with self.print_lock:
                print(f"✗ Failed to connect to {host}:{port} - {str(e)}")
            
            return {
                'hostname': host,
                'container_status': 'error',
                'error': str(e)
            }
    
    def format_table_row(self, hostname: str, status: str, max_clients: str, 
                        stats: Dict, bandwidth_limit: str = "5.0", container_start_time: str = "unknown") -> str:
        
        if not stats:
            return f"{hostname:20} | {'Not Running':12} | {'N/A':12} | {'N/A':8} | {'N/A':12} | {'N/A':10} | {'N/A':12} | {'N/A':12} | {'N/A':16}"
        
        status_symbol = "✓ Connected" if status == "running" else "✗ Stopped"
        
        uptime_str = stats.get('uptime', '0h0m0s')
        
        # Format bandwidth
        bandwidth_display = f"{bandwidth_limit} Mbps"
        
        # Calculate actual average download speed in Mbps
        download_gb = stats.get('download_gb', 0)
        
        # Convert uptime to hours for calculation
        uptime_match = re.match(r'(?:(\d+)h)?(?:(\d+)m)?(?:(\d+)s)?', uptime_str)
        total_hours = 0
        if uptime_match:
            hours = int(uptime_match.group(1) or 0)
            minutes = int(uptime_match.group(2) or 0)
            seconds = int(uptime_match.group(3) or 0)
            total_hours = hours + (minutes / 60) + (seconds / 3600)
        
        # Calculate average Mbps: (GB * 8 * 1024) / (hours * 3600) = Mbps
        avg_mbps = 0
        if total_hours > 0:
            avg_mbps = (download_gb * 8 * 1024) / (total_hours * 3600)
        
        avg_mbps_display = f"{avg_mbps:.2f} Mbps" if avg_mbps > 0 else "N/A"
        
        row = (
            f"{hostname:20} | "
            f"{status_symbol:12} | "
            f"{max_clients:12} | "
            f"{stats.get('connected', 0):8} | "
            f"{bandwidth_display:12} | "
            f"{stats.get('upload_gb', 0):.1f} GB{' ':6} | "
            f"{stats.get('download_gb', 0):.1f} GB{' ':5} | "
            f"{uptime_str:12} | "
            f"{avg_mbps_display:16}"
        )
        
        return row
    
    def format_output(self, all_server_data: List[Dict]) -> str:
        output = []
        output.append("\n" + "=" * 160)
        output.append(f"Psiphon Conduit Status Monitor - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        output.append("=" * 160)
        
        header = (
            f"{'Hostname':20} | "
            f"{'Status':12} | "
            f"{'Max Clients':12} | "
            f"{'Clients':8} | "
            f"{'Bandwidth':12} | "
            f"{'Upload':12} | "
            f"{'Download':12} | "
            f"{'Uptime':12} | "
            f"{'Avg Download Mbps':16}"
        )
        output.append(header)
        output.append("-" * 160)
        
        total_clients = 0
        total_upload = 0.0
        total_download = 0.0
        
        for server_data in all_server_data:
            hostname = server_data.get('hostname', 'Unknown')
            status = server_data.get('container_status', 'unknown')
            max_clients = server_data.get('max_clients', '200')
            bandwidth_limit = server_data.get('bandwidth_limit', '5.0')
            container_start_time = server_data.get('container_start_time', 'unknown')
            stats = server_data.get('stats')
            
            row = self.format_table_row(hostname, status, max_clients, stats, bandwidth_limit, container_start_time)
            output.append(row)
            
            if stats:
                total_clients += stats.get('connected', 0)
                total_upload += stats.get('upload_gb', 0)
                total_download += stats.get('download_gb', 0)
        
        output.append("=" * 160)
        output.append(f"\nTotal Clients across all servers: {total_clients}")
        output.append(f"Total Upload: {total_upload:.2f} GB")
        output.append(f"Total Download: {total_download:.2f} GB")
        output.append("\n")
        
        return "\n".join(output)
    
    def monitor_servers_parallel(self, servers: List[Dict], max_workers: int = 10, output_file: Optional[str] = None):
        """
        Monitor multiple servers in parallel for faster results
        
        Args:
            servers: List of server dictionaries
            max_workers: Maximum number of concurrent connections (default: 10)
            output_file: Optional file path to save output
        """
        print(f"\nConnecting to {len(servers)} server(s) in parallel...\n")
        start_time = datetime.now()
        
        all_server_data = []
        
        # Use ThreadPoolExecutor to connect to multiple servers simultaneously
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            # Submit all server monitoring tasks
            future_to_server = {
                executor.submit(self.monitor_single_server, server): server 
                for server in servers
            }
            
            # Collect results as they complete
            for future in as_completed(future_to_server):
                server_data = future.result()
                all_server_data.append(server_data)
        
        end_time = datetime.now()
        elapsed = (end_time - start_time).total_seconds()
        
        print(f"\n✓ All connections completed in {elapsed:.2f} seconds\n")
        
        # Format and display output
        formatted_output = self.format_output(all_server_data)
        print(formatted_output)
        
        # Save to file if requested
        if output_file:
            try:
                with open(output_file, 'w', encoding='utf-8') as f:
                    f.write(formatted_output)
                print(f"Output saved to: {output_file}")
            except Exception as e:
                print(f"Error saving to file: {str(e)}")


def read_config(config_file: str = "servers.txt"):
    """
    Read configuration from servers.txt
    
    Format:
    USERNAME=root
    PASSWORD=your_password
    KEY_PATH=C:/Users/username/.ssh/id_rsa
    CONTAINER=conduit
    MAX_WORKERS=10
    
    SERVER=192.168.1.1:22
    SERVER=192.168.1.1:2222
    SERVER=192.168.1.2:9595
    """
    config = {
        'username': 'root',
        'password': None,
        'key_path': None,
        'container': 'conduit',
        'max_workers': 10,
        'servers': []
    }
    
    try:
        with open(config_file, 'r') as f:
            for line in f:
                line = line.strip()
                
                # Skip empty lines and comments
                if not line or line.startswith('#'):
                    continue
                
                if '=' in line:
                    key, value = line.split('=', 1)
                    key = key.strip().upper()
                    value = value.strip()
                    
                    if key == 'USERNAME':
                        config['username'] = value
                    elif key == 'PASSWORD':
                        config['password'] = value if value else None
                    elif key == 'KEY_PATH':
                        config['key_path'] = value if value else None
                    elif key == 'CONTAINER':
                        config['container'] = value
                    elif key == 'MAX_WORKERS':
                        config['max_workers'] = int(value)
                    elif key == 'SERVER':
                        if ':' in value:
                            host, port = value.split(':')
                            config['servers'].append({'host': host, 'port': int(port)})
                        else:
                            config['servers'].append({'host': value, 'port': 22})
        
        return config
        
    except FileNotFoundError:
        print(f"Error: Config file '{config_file}' not found!")
        print("\nPlease create a servers.txt file with this format:")
        print("USERNAME=root")
        print("PASSWORD=your_password_here")
        print("CONTAINER=conduit")
        print("MAX_WORKERS=10")
        print("SERVER=192.168.1.1:22")
        print("SERVER=192.168.1.1:2222")
        print("SERVER=192.168.1.2:9575")
        sys.exit(1)


def main():
    print("=" * 60)
    print("Psiphon Conduit Status Monitor - Fast Parallel Version")
    print("=" * 60)
    
    config = read_config("servers.txt")
    
    if not config['servers']:
        print("Error: No servers configured in servers.txt")
        sys.exit(1)
    
    # Add container name to each server
    for server in config['servers']:
        server['container'] = config['container']
    
    # Create monitor
    monitor = ConduitMonitor(
        username=config['username'],
        password=config['password'],
        key_path=config['key_path']
    )
    
    # Monitor servers in parallel
    monitor.monitor_servers_parallel(
        config['servers'], 
        max_workers=config['max_workers']
    )


if __name__ == '__main__':
    main()
