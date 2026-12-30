# certificate-47-day-readiness

[![tests](https://github.com/shankarajan/certificate-47-day-readiness/actions/workflows/tests.yml/badge.svg)](https://github.com/shankarajan/certificate-47-day-readiness/actions/workflows/tests.yml)

Public TLS certificates are getting shorter lives. A certificate someone renews by hand twice a year will need it about once a month by 2029. This tool shows which of yours will hurt, and how much work is coming.

**Jump to:** [Start](#start) · [The deadlines](#the-deadlines) · [Architecture](#architecture) · [What it checks](#what-it-checks) · [Build your inventory](#build-your-inventory) · [Plan](#a-plan-that-works) · [Limits](#assumptions-and-limits) · [References](#references)

## Start

Requires Python 3.11 or later and has no dependencies.

```bash
git clone https://github.com/shankarajan/certificate-47-day-readiness.git
cd certificate-47-day-readiness
python -m cert_readiness examples/inventory.csv --today 2026-12-30
```

```text
Public certificates: 3  Renewed by hand: 2
Next limit: 100 days, from 2027-03-15 (75 days away)
Manual renewals a year if nothing changes:
  from 2026-03-15 (200-day limit): 6
  from 2027-03-15 (100-day limit): 12
  from 2029-03-15 (47-day limit): 24
Findings: 4
  high   portal.example.com: expires in 11 days
  medium portal.example.com: renewed by hand, about 3 times a year after 2027-01-10 (limit 200 days)
  medium vpn.example.com: no owner
  medium vpn.example.com: renewed by hand, about 6 times a year after 2027-04-15 (limit 100 days)
```

## The deadlines

Set by the CA/Browser Forum in ballot SC-081v3, approved in April 2025. The date a certificate is **issued** decides which limit applies.

| Issued from | Longest validity | Domain check can be reused for |
|---|---|---|
| March 15, 2026 | 200 days | 200 days |
| **March 15, 2027** | **100 days** | **100 days** |
| March 15, 2029 | 47 days | 10 days |

The last column is easy to miss. From 2029, the proof that you own a domain also lasts only 10 days, so that step has to be automatic too.

These limits cover **public** certificates. Certificates from your own internal authority follow your own policy.

## Architecture

![Workflow from finding certificates, through an inventory and a check, to automatic renewal](docs/architecture.svg)

Open and edit in draw.io: [architecture](https://app.diagrams.net/#Uhttps%3A%2F%2Fraw.githubusercontent.com%2Fshankarajan%2Fcertificate-47-day-readiness%2Fmain%2Fdocs%2Farchitecture.drawio) · [workflow](https://app.diagrams.net/#Uhttps%3A%2F%2Fraw.githubusercontent.com%2Fshankarajan%2Fcertificate-47-day-readiness%2Fmain%2Fdocs%2Fworkflow.drawio)

![What to do with each certificate, as a flowchart](docs/workflow.svg)

## What it checks

| Finding | What to do |
|---|---|
| `expires in N days` or `expired` | Renew now |
| `renewed by hand` | Automate it. The number shows the work if you do not |
| `no owner` | Assign a team |
| `limit was N` | It lived longer than public certificates may. It is probably internal, so correct the row |

| Exit code | Meaning |
|---|---|
| 0 | No findings |
| 1 | At least one finding |
| 2 | The inventory could not be used, or a host could not be read |

## Build your inventory

| Column | Values |
|---|---|
| `name` | The host name |
| `public` | `yes` if a public authority issued it, otherwise `no` |
| `issued`, `expires` | Year-month-day |
| `renewal` | `auto` or `manual` |
| `owner` | A team. Leave it empty if you do not know |

To read a live certificate from a host you are responsible for:

```bash
python -m cert_readiness --probe www.example.com vpn.example.com:8443 > inventory.csv
```

It fills in `manual` and no owner, so you have to confirm both.

**Places people forget:** VPN gateways, load balancers, mail servers, phone systems, printers, Wi-Fi sign-in pages, SSO signing pages, partner connections, and anything a contractor set up. Certificate Transparency logs list public certificates for your domains, including ones you did not know about.

## A plan that works

1. **This month:** list everything, and give each certificate an owner.
2. **Before March 15, 2027:** automate the ones that would need six manual renewals a year.
3. **During 2027:** replace or front the systems that cannot renew themselves.
4. **Before 2029:** automate domain checks as well, using DNS or HTTP validation.

Renewing is only half the job. Many outages happen because the new certificate was issued but never installed, so monitor what the server **presents**, not what the authority issued.

**Stop pinning.** Apps and partners that pin a specific certificate will break more often. Move them to trusting an authority.

## Assumptions and limits

- Renewal counts assume you renew at two thirds of the lifetime.
- It does not discover certificates or renew them.
- `--probe` reads only certificates your computer trusts. An expired or internal one is reported as an error.

## File tree

```text
certificate-47-day-readiness/
├── cert_readiness/
│   ├── check.py        the schedule and the rules
│   ├── probe.py        reads a live certificate
│   └── __main__.py     the command line
├── examples/inventory.csv
├── tests/test_cert.py
├── docs/               diagrams, as images and editable draw.io files
└── LICENSE
```

Run the tests with `python -m pip install pytest` and `python -m pytest`.

## References

- [CA/Browser Forum ballot SC-081v3](https://cabforum.org/2025/04/11/ballot-sc081v3-introduce-schedule-of-reducing-validity-and-data-reuse-periods/)
- [DigiCert: TLS certificate lifetimes will reduce to 47 days](https://www.digicert.com/blog/position-on-1-year-certificates)
- [cert-manager documentation](https://cert-manager.io/docs/)
- [Let's Encrypt: ACME clients](https://letsencrypt.org/docs/client-options/)

## Questions and contributions

Issues and pull requests are welcome. Please leave out real host names and anything confidential. If this helped you, a star helps others find it.

## License and trademarks

[MIT](LICENSE). This is an independent project, not affiliated with or endorsed by any organization named here. Diagrams were made with draw.io. Product names and icons belong to their owners.
