from __future__ import annotations
from typing import List, Optional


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
            'command': ' '.join(parts[6:])
        }


class CronJobResult:
    def __init__(self, job: CronJob, issues: List[str] = None):
        self.job = job
        self.issues: List[str] = list(issues) if issues else []
        self.last_run: Optional[str] = None

    @property
    def is_healthy(self) -> bool:
        return not self.issues

    @property
    def has_issues(self) -> bool:
        return len(self.issues) > 0
