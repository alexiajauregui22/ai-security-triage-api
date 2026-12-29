# Security Policy

## Reporting a vulnerability
Please do not open a public issue for security problems.
Report vulnerabilities privately through **Security → Report a vulnerability** in this repository.

You can expect an initial response within 5 business days.

## Security design
- User input is sent to the model only as data (never as instructions) and limited to 2000 characters
- Model output is validated with Pydantic before reaching users
- The AI provider API key is only read from the environment and is never logged
- Provider errors return a generic message; details go to internal logs
- CI runs tests, Bandit (SAST), pip-audit (SCA), CodeQL, zizmor and OpenSSF Scorecard
