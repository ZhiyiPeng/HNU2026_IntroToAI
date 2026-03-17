#!/usr/bin/env python3
"""
Simple HTTP server to launch Python visualization apps from the slides.
Run this before opening report_slides.html
"""

import http.server
import socketserver
import subprocess
import os
import json
from pathlib import Path

PORT = 8765
MINE_DIR = Path(__file__).parent

class LaunchHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path.startswith('/launch/'):
            app_name = self.path.split('/')[-1]
            self.launch_app(app_name)
        else:
            # Serve static files
            super().do_GET()
    
    def launch_app(self, app_name):
        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        
        scripts = {
            'astar': 'astar_trace_visual.py',
            'ga': 'ga_iterative_visual.py',
            'compare': 'ga_vs_astar_visual.py',
            'theory': 'heuristic_visualizer.py'
        }
        
        if app_name not in scripts:
            response = {'success': False, 'message': f'Unknown app: {app_name}'}
            self.wfile.write(json.dumps(response).encode())
            return
        
        script_path = MINE_DIR / scripts[app_name]
        
        if not script_path.exists():
            response = {'success': False, 'message': f'Script not found: {script_path}'}
            self.wfile.write(json.dumps(response).encode())
            return
        
        try:
            # Launch the script in a new process
            if os.name == 'nt':  # Windows
                subprocess.Popen(
                    ['python', str(script_path)],
                    cwd=str(MINE_DIR),
                    creationflags=subprocess.CREATE_NEW_CONSOLE
                )
            else:  # Unix/Linux/Mac
                subprocess.Popen(
                    ['python3', str(script_path)],
                    cwd=str(MINE_DIR)
                )
            
            response = {'success': True, 'message': f'Launched {app_name}'}
        except Exception as e:
            response = {'success': False, 'message': str(e)}
        
        self.wfile.write(json.dumps(response).encode())
    
    def log_message(self, format, *args):
        # Suppress default logging
        pass

def main():
    os.chdir(MINE_DIR.parent)  # Change to code directory to serve files
    
    with socketserver.TCPServer(("", PORT), LaunchHandler) as httpd:
        print(f"=" * 60)
        print(f"Launch server running at http://localhost:{PORT}")
        print(f"=" * 60)
        print(f"\nNow you can open report_slides.html in your browser.")
        print(f"Click on the visualization cards to launch apps.")
        print(f"\nPress Ctrl+C to stop the server.")
        print(f"=" * 60)
        
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n\nServer stopped.")

if __name__ == "__main__":
    main()
