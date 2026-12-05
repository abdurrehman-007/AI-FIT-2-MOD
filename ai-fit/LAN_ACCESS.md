# Same Wi-Fi phone and kiosk access

From `D:\ai-fit\ai-fit`, run `scripts\run_lan.ps1` in PowerShell. It selects the active Wi-Fi IPv4 address and starts the existing launcher in LAN mode. Alternatively:

```powershell
.\.gpu-runtime\Scripts\python.exe -u scripts\run_local.py --lan-ip 192.168.18.37
```

Replace that example with the laptop's current Wi-Fi IPv4 address. The website listens on the network and store QR codes encode that address; the GPU remains on `127.0.0.1:8001`. The ordinary launcher, without `--lan-ip`, retains localhost-only defaults. If an already running website has different QR settings, stop only its `app.py` process before switching modes; do not restart the GPU unnecessarily.

Connect the phone/tablet to the same Wi-Fi. Refresh **In-store access** and scan the newly generated QR rather than an older localhost QR. Tablet kiosk mode uses `http://<laptop-ip>:5050/kiosk?store=<store-id>`.

Windows Firewall must allow TCP 5050 for the actual Python executable, restricted to the Wi-Fi interface and local subnet. Adding this rule requires Windows administrator permission. Wi-Fi client isolation can also prevent device-to-device access. No router port forwarding or public tunnel is required.

If DHCP changes the laptop address, restart LAN mode and replace the QR. Use a router DHCP reservation for a stable printed LAN QR. Laptop and services must remain running. Local HTTP access is intended for a trusted demo LAN; use a reviewed HTTPS deployment for public use.
