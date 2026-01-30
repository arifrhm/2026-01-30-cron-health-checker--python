# Cron Health Checker

A production-ready Python CLI tool for validating and checking cron job configurations for potential issues and security concerns.

## Features

- **Cron Expression Validation**: Detects and reports invalid cron expressions
- **Security Issue Detection**: Identifies potential security vulnerabilities
- **Health Score**: Calculates overall cron job health score
- **Multiple Output Formats**: Support for text and JSON output formats
- **Verbose Mode**: Detailed reporting for debugging and analysis
- **Comprehensive Checks**: 
  - External command detection
  - Absolute path validation
  - Pipeline operator warnings
  - Missing destination addresses
  - Multiple issue identification

## Installation

### From Source

```bash
git clone <repository-url>
cd cron-health-checker
pip install -e .
```

### Requirements

- Python 3.7+
- No external dependencies (uses only standard library)

## Usage

### Basic Usage

```bash
# Check a specific crontab file
python -m cron_health_checker.cli.main -c /etc/crontab

# Check with JSON output
python -m cron_health_checker.cli.main -c /etc/crontab -o json

# Verbose mode for detailed information
python -m cron_health_checker.cli.main -c /etc/crontab -v

# Help
python -m cron_health_checker.cli.main --help
```

### Command Line Arguments

| Argument | Short | Description | Default |
|----------|-------|-------------|---------|
| `--crontab` | `-c` | Path to crontab file to check | required |
| `--output` | `-o` | Output format (text/json) | text |
| `--verbose` | `-v` | Enable verbose output | false |
| `--version` | - | Display version information | - |

### Examples

```bash
# Check user crontab
python -m cron_health_checker.cli.main -c /var/spool/cron/crontabs/root

# Check with verbose JSON output
python -m cron_health_checker.cli.main -c /etc/crontab -o json -v

# Check and save to file
python -m cron_health_checker.cli.main -c /etc/crontab > cron_report.txt
```

## Output Formats

### Text Format

```
✓ backup-log
✓ --email=admin
✓ 2>&1
✗ --force
✗ "test"
✗ "failed"
✗ 
✗ --destination=admin
✗ known_hosts
✗ null
✗ --force
✗ test
```

### JSON Format

```json
[
  {
    "job": {
      "line": "0 * * * * /usr/bin/backup /tmp/backup.log",
      "name": "backup-log",
      "expression": {
        "minute": "0",
        "hour": "*",
        "day_of_month": "*",
        "month": "*",
        "day_of_week": "*",
        "command": "/usr/bin/backup /tmp/backup.log"
      }
    },
    "issues": [],
    "last_run": null,
    "is_healthy": true,
    "has_issues": false
  },
  {
    "job": {
      "line": "0 * * * * /usr/bin/ping -c 1 example.com > /dev/null",
      "name": "ping-example.com",
      "expression": {
        "minute": "0",
        "hour": "*",
        "day_of_month": "*",
        "month": "*",
        "day_of_week": "*",
        "command": "/usr/bin/ping -c 1 example.com > /dev/null"
      }
    },
    "issues": [
      "Potentially external command"
    ],
    "last_run": null,
    "is_healthy": false,
    "has_issues": true
  }
]
```

## Detected Issues

### Security Concerns

1. **External Command**: Commands using SSH, SSH key scanning, or ping may indicate external system access
2. **Absolute Path**: Commands with absolute paths may not work correctly in all contexts
3. **Pipeline Operator**: Pipeline operators (`&&`, `||`) can cause unexpected behavior
4. **Missing Destination**: Email commands without destination addresses
5. **rsync Without SSH**: rsync commands without SSH destination are insecure

### Quality Issues

1. **Comment Only**: Lines that are only comments
2. **Empty Command**: Empty or whitespace-only commands
3. **Repeated Issues**: Duplicate issue descriptions are automatically deduplicated

## Project Structure

```
cron-health-checker/
├── cli/
│   ├── args.py          # Command-line argument parsing
│   ├── cron_checker.py  # Main checker logic
│   └── main.py          # CLI entry point
├── core/
│   ├── cron_parser.py   # Cron expression parser
│   ├── health_checker.py # Health check logic
│   └── types.py         # Type definitions
└── README.md
```

## Development

### Running Tests

```bash
# Run with default test crontab
python -m cron_health_checker.cli.main -c test_crontab

# Run with verbose output
python -m cron_health_checker.cli.main -c test_crontab -v

# Test specific file
python -m cron_health_checker.cli.main -c /etc/crontab
```

### Code Quality

The project follows Python best practices:

- Type hints throughout
- Single responsibility principle
- Clean separation of concerns
- No external dependencies
- Comprehensive error handling

## License

MIT License - see LICENSE file for details

## Contributing

Contributions are welcome! Please ensure:

1. Code passes linting and type checking
2. New features include appropriate tests
3. Documentation is updated accordingly
4. No breaking changes to existing functionality

## Troubleshooting

### Common Issues

**ModuleNotFoundError**: Ensure you're running from the project root directory or use `python -m cron_health_checker.cli.main`.

**Permission Denied**: Run with appropriate permissions to access the crontab file.

**Invalid Expression**: Some special cron expressions (like `@daily`) are handled correctly. Standard 5-field cron expressions require all fields to be present.

## Changelog

### Version 1.0.0

- Initial release
- Basic cron expression parsing
- Security issue detection
- Multiple output formats
- Verbose mode
- Comprehensive health checking
