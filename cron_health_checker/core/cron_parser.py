from cron_health_checker.core.types import CronJob
from typing import List


class CronParser:
    @staticmethod
    def parse(content: str) -> List[CronJob]:
        jobs = []
        for line in content.split('\n'):
            line = line.strip()

            if not line or line.startswith('#'):
                continue

            if any(
                prefix in line
                for prefix in ['@reboot', '@daily', '@weekly', '@monthly', '@hourly']
            ):
                jobs.append(CronJob(line, ""))
            elif len(line.split()) >= 5:
                jobs.append(CronJob(line, ""))

        return jobs
