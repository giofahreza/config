# Business VM controls

`business start|stop|restart|status` manages the Sellbird and Google Maps
Scraper MCP registrations on the configured host (`192.168.77.230`) over SSH.
Override the address with `BUSINESS_VM_HOST`. The manager source lives here and
is sent to the VM when run. The MCP applications remain installed on the VM.
