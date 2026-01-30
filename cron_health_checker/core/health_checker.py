from cron_health_checker.core.types import CronJob, CronJobResult
from typing import List


class HealthChecker:
    @staticmethod
    def check(job: CronJob) -> CronJobResult:
        issues: List[str] = []
        result = CronJobResult(job, issues)

        command = job.expression.get('command', '').lower()

        if command.startswith('#'):
            issues.append("Comment only")
            return result

        if not command:
            issues.append("Empty command")
            return result

        if any(p in command for p in ['ssh', 'ssh-keyscan', 'ping']):
            issues.append("Potentially external command")

        if any(p in command for p in ['/', '/bin/', '/usr/bin/']):
            issues.append("Absolute path without home directory check")

        if '&&' in command or '||' in command:
            issues.append("Pipeline operator detected")

        if 'rsync' in command and 'ssh' not in command:
            issues.append("rsync without SSH destination")

        if 'mail' in command and 'destination' not in command:
            issues.append("Email command without destination address")

        if result.issues:
            result.issues = list(set(result.issues))

        return result
