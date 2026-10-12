# VPN Access

Remote access to internal systems requires the Brightline VPN client.

## Getting access
VPN access is granted automatically to full-time employees on their first day. Contractors need a manager-approved access request ticket with an end date.

## Common problems
- "Authentication failed": usually an expired MFA enrollment. Re-enroll the Authenticator app.
- Connected but internal sites do not load: disconnect, clear the DNS cache, and reconnect. On macOS run `sudo dscacheutil -flushcache`.
- VPN client will not install: the device may not be managed. Only company-managed laptops can run the VPN client.

## Outages
If more than 10 people report VPN failures within 30 minutes, the help desk should open a single P1 incident and link the individual tickets to it rather than working each ticket separately.
