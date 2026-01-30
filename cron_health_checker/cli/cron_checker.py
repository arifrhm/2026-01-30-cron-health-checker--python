from cron_health_checker.core.types import CronJob, CronJobResult
from cron_health_checker.core.cron_parser import CronParser
from cron_health_checker.core.health_checker import HealthChecker
from typing import List


class CronHealthChecker:
    def __init__(
        self,
        crontab_path: str,
        output_format: str = "text",
        verbose: bool = False
    ):
        self.crontab_path = crontab_path
        self.output_format = output_format
        self.verbose = verbose
        self.results: List[CronJobResult] = []

    def run(self) -> None:
        try:
            with open(self.crontab_path, 'r') as f:
                content = f.read()

            jobs = CronParser.parse(content)
            self.results = [HealthChecker.check(job) for job in jobs]

            self._print_results()

        except FileNotFoundError as e:
            print(f"Error: {e}", file=__import__('sys').stderr)
            __import__('sys').exit(1)
        except Exception as e:
            print(f"Error processing crontab: {e}", file=__import__('sys').stderr)
            __import__('sys').exit(1)

    def _print_results(self) -> None:
        if self.output_format == "json":
            import json
            print(json.dumps(self.results, indent=2))
        else:
            for result in self.results:
                status_icon = "✓" if result.is_healthy else "✗"
                print(f"{status_icon} {result.job.name}")
                if result.has_issues:
                    for issue in result.issues:
                        print(f"  - {issue}")
                if self.verbose and result.last_run:
                    print(f"  Last run: {result.last_run}")
                print()


class CronJob:
    def __init__(self, line: str, name: str = ""):
        self.line = line.strip()
        self.name = name or self._extract_name(line)
        self.expression = self._parse_expression(line)

    def _extract_name(self, line: str) -> str:
        parts = line.split('#', 1)[0].strip()
        command = parts.split()[-1] if parts.split() else ""
        return command.split('/')[-1].split('@')[0].replace('.', '-')[:50]

    def _parse_expression(self, line: str) -> dict:
        parts = line.split()
        if len(parts) < 5:
            if any(
                prefix in line
                for prefix in ['@reboot', '@daily', '@weekly', '@monthly', '@hourly']
            ):
                return {
                    'minute': '*',
                    'hour': '*',
                    'day_of_month': '*',
                    'month': '*',
                    'day_of_week': '*',
                    'command': ' '.join(parts[1:])
                }
            raise ValueError(f"Invalid cron expression: {line}")

        minute, hour, dom, month, dow, command = parts[:6]

        return {
            'minute': minute,
            'hour': hour,
            'day_of_month': dom,
            'month': month,
            'day_of_week': dow,
            'command': command
        }


class CronJobResult:
    def __init__(self, job: CronJob, issues: List[str] = None):
        self.job = job
        self.issues = issues or []
        self.last_run = None

    @property
    def is_healthy(self) -> bool:
        return not self.issues

    @property
    def has_issues(self) -> bool:
        return len(self.issues) > 0


def check_job_health(job: CronJob) -> CronJobResult:
    return HealthChecker.check(job)
