import pytest
from cron_health_checker.cli.cron_checker import CronHealthChecker
from cron_health_checker.core.cron_parser import CronParser
from cron_health_checker.core.health_checker import HealthChecker
from cron_health_checker.core.types import CronJob, CronJobResult


class TestCronParser:
    def test_parse_valid_standard_expression(self):
        content = "0 * * * * /usr/bin/backup /tmp/backup.log"
        jobs = CronParser.parse(content)
        assert len(jobs) == 1
        assert jobs[0].name == "backup-log"
        assert jobs[0].expression['command'] == "/usr/bin/backup /tmp/backup.log"

    def test_parse_standard_with_comments(self):
        content = "0 * * * * /usr/bin/backup /tmp/backup.log # backup job"
        jobs = CronParser.parse(content)
        assert len(jobs) == 1
        assert jobs[0].name == "backup-log"

    def test_parse_special_schedules(self):
        content = "@daily /usr/local/bin/daily_cleanup"
        jobs = CronParser.parse(content)
        assert len(jobs) == 1
        assert jobs[0].name == "daily-cleanup"

    def test_parse_reboot_schedule(self):
        content = "@reboot /usr/local/bin/init_system"
        jobs = CronParser.parse(content)
        assert len(jobs) == 1
        assert jobs[0].name == "init-system"

    def test_parse_weekly_schedule(self):
        content = "@weekly /usr/bin/weekly_report"
        jobs = CronParser.parse(content)
        assert len(jobs) == 1

    def test_parse_monthly_schedule(self):
        content = "@monthly /usr/bin/monthly_report"
        jobs = CronParser.parse(content)
        assert len(jobs) == 1

    def test_parse_hourly_schedule(self):
        content = "@hourly /usr/bin/hourly_cleanup"
        jobs = CronParser.parse(content)
        assert len(jobs) == 1

    def test_parse_multiple_jobs(self):
        content = """0 * * * * /usr/bin/backup
0 0 * * * /usr/bin/weekly_report
0 * * * * /usr/bin/daily_backup"""
        jobs = CronParser.parse(content)
        assert len(jobs) == 3

    def test_parse_empty_lines(self):
        content = """0 * * * * /usr/bin/backup

0 0 * * * /usr/bin/weekly_report"""
        jobs = CronParser.parse(content)
        assert len(jobs) == 2

    def test_parse_comments_only(self):
        content = "# Comment only"
        jobs = CronParser.parse(content)
        assert len(jobs) == 0

    def test_parse_comment_lines(self):
        content = """# Backup job
0 * * * * /usr/bin/backup
# Another comment
0 0 * * * /usr/bin/weekly_report"""
        jobs = CronParser.parse(content)
        assert len(jobs) == 2

    def test_parse_whitespace_lines(self):
        content = """0 * * * * /usr/bin/backup


0 0 * * * /usr/bin/weekly_report"""
        jobs = CronParser.parse(content)
        assert len(jobs) == 2


class TestCronJob:
    def test_job_line_preservation(self):
        job = CronJob("0 * * * * /usr/bin/backup")
        assert job.line == "0 * * * * /usr/bin/backup"

    def test_job_name_extraction(self):
        job = CronJob("0 * * * * /usr/bin/backup /tmp/backup.log")
        assert "backup-log" in job.name

    def test_job_name_from_command(self):
        job = CronJob("0 * * * * /usr/local/bin/check.sh")
        assert "check-sh" in job.name

    def test_job_name_with_at_schedule(self):
        job = CronJob("@daily /usr/local/bin/daily_cleanup")
        assert "daily-cleanup" in job.name

    def test_job_name_with_hash(self):
        job = CronJob("0 * * * * /usr/bin/backup # comment")
        assert "backup-log" in job.name

    def test_job_name_short(self):
        job = CronJob("0 * * * * ls")
        assert len(job.name) <= 50

    def test_job_expression_parsing(self):
        job = CronJob("0 5 * * * /usr/bin/command")
        assert job.expression['minute'] == "0"
        assert job.expression['hour'] == "5"
        assert job.expression['day_of_month'] == "*"
        assert job.expression['month'] == "*"
        assert job.expression['day_of_week'] == "*"

    def test_job_expression_with_special(self):
        job = CronJob("*/5 * * * * /usr/bin/command")
        assert job.expression['minute'] == "*/5"

    def test_job_expression_with_weekday(self):
        job = CronJob("0 0 * * 1 /usr/bin/command")
        assert job.expression['day_of_week'] == "1"

    def test_job_expression_with_day_of_month(self):
        job = CronJob("0 0 15 * * /usr/bin/command")
        assert job.expression['day_of_month'] == "15"

    def test_job_expression_with_month(self):
        job = CronJob("0 0 * 12 * /usr/bin/command")
        assert job.expression['month'] == "12"

    def test_special_schedule_expression(self):
        job = CronJob("@daily /usr/bin/command")
        assert job.expression['minute'] == "*"
        assert job.expression['hour'] == "*"
        assert job.expression['day_of_month'] == "*"
        assert job.expression['month'] == "*"
        assert job.expression['day_of_week'] == "*"

    def test_invalid_expression_raises_error(self):
        with pytest.raises(ValueError):
            CronJob("invalid cron line")


class TestCronJobResult:
    def test_result_with_no_issues(self):
        job = CronJob("0 * * * * /usr/bin/backup")
        result = CronJobResult(job, [])
        assert result.is_healthy is True
        assert result.has_issues is False

    def test_result_with_issues(self):
        job = CronJob("0 * * * * /usr/bin/command")
        result = CronJobResult(job, ["Test issue"])
        assert result.is_healthy is False
        assert result.has_issues is True

    def test_result_with_multiple_issues(self):
        job = CronJob("0 * * * * /usr/bin/command")
        result = CronJobResult(job, ["Issue 1", "Issue 2"])
        assert result.has_issues is True
        assert len(result.issues) == 2

    def test_result_last_run_default(self):
        job = CronJob("0 * * * * /usr/bin/command")
        result = CronJobResult(job, [])
        assert result.last_run is None

    def test_result_last_run_set(self):
        job = CronJob("0 * * * * /usr/bin/command")
        result = CronJobResult(job, [])
        result.last_run = "2024-01-01 00:00:00"
        assert result.last_run == "2024-01-01 00:00:00"

    def test_result_is_healthy_false_with_any_issues(self):
        job = CronJob("0 * * * * /usr/bin/command")
        result = CronJobResult(job, ["Issue"])
        assert result.is_healthy is False

    def test_result_is_healthy_true_without_issues(self):
        job = CronJob("0 * * * * /usr/bin/command")
        result = CronJobResult(job, [])
        assert result.is_healthy is True


class TestHealthChecker:
    def test_check_comment_only(self):
        job = CronJob("0 * * * * # comment")
        result = HealthChecker.check(job)
        assert result.is_healthy is True
        assert "Comment only" in result.issues

    def test_check_empty_command(self):
        job = CronJob("0 * * * *")
        result = HealthChecker.check(job)
        assert result.is_healthy is False
        assert "Empty command" in result.issues

    def test_check_external_command_ssh(self):
        job = CronJob("0 * * * * ssh user@host command")
        result = HealthChecker.check(job)
        assert "Potentially external command" in result.issues

    def test_check_external_command_ssh_keyscan(self):
        job = CronJob("0 * * * * ssh-keyscan host")
        result = HealthChecker.check(job)
        assert "Potentially external command" in result.issues

    def test_check_external_command_ping(self):
        job = CronJob("0 * * * * ping host")
        result = HealthChecker.check(job)
        assert "Potentially external command" in result.issues

    def test_check_absolute_path(self):
        job = CronJob("0 * * * * /usr/bin/command")
        result = HealthChecker.check(job)
        assert "Absolute path without home directory check" in result.issues

    def test_check_pipeline_operator(self):
        job = CronJob("0 * * * * command1 && command2")
        result = HealthChecker.check(job)
        assert "Pipeline operator detected" in result.issues

    def test_check_pipeline_or_operator(self):
        job = CronJob("0 * * * * command1 || command2")
        result = HealthChecker.check(job)
        assert "Pipeline operator detected" in result.issues

    def test_check_rsync_without_ssh(self):
        job = CronJob("0 * * * * rsync -avz source dest")
        result = HealthChecker.check(job)
        assert "rsync without SSH destination" in result.issues

    def test_check_mail_without_destination(self):
        job = CronJob("0 * * * * mail -s 'test' recipient@example.com")
        result = HealthChecker.check(job)
        assert "Email command without destination address" in result.issues

    def test_check_clean_job(self):
        job = CronJob("0 * * * * /usr/local/bin/clean_script --verbose")
        result = HealthChecker.check(job)
        assert result.is_healthy is True
        assert len(result.issues) == 0

    def test_check_deduplicate_issues(self):
        job = CronJob("0 * * * * /bin/bash -c 'echo a && echo b'")
        result = HealthChecker.check(job)
        assert len(result.issues) == 1


class TestCronHealthChecker:
    def test_checker_initialization(self):
        checker = CronHealthChecker("/path/to/crontab", "text", False)
        assert checker.crontab_path == "/path/to/crontab"
        assert checker.output_format == "text"
        assert checker.verbose is False

    def test_checker_with_verbose(self):
        checker = CronHealthChecker("/path/to/crontab", "text", True)
        assert checker.verbose is True

    def test_checker_with_json_output(self):
        checker = CronHealthChecker("/path/to/crontab", "json", False)
        assert checker.output_format == "json"

    def test_checker_initializes_empty_results(self):
        checker = CronHealthChecker("/path/to/crontab")
        assert len(checker.results) == 0

    def test_checker_valid_crontab_file(self):
        import tempfile
        import os

        with tempfile.NamedTemporaryFile(mode='w', delete=False) as f:
            f.write("0 * * * * /usr/bin/backup\n")
            temp_file = f.name

        try:
            checker = CronHealthChecker(temp_file)
            checker.run()
            assert len(checker.results) == 1
        finally:
            os.unlink(temp_file)

    def test_checker_invalid_crontab_file(self):
        import tempfile
        import os

        with tempfile.NamedTemporaryFile(mode='w', delete=False) as f:
            f.write("not a valid cron file\n")
            temp_file = f.name

        try:
            checker = CronHealthChecker(temp_file)
            checker.run()
            assert len(checker.results) == 1
        finally:
            os.unlink(temp_file)

    def test_checker_file_not_found_error(self):
        import os
        import sys

        checker = CronHealthChecker("/nonexistent/path/crontab")
        checker.run()
        assert sys.exit_code == 1

    def test_checker_special_schedules_in_file(self):
        import tempfile
        import os

        content = """@daily /usr/local/bin/daily_cleanup
@weekly /usr/bin/weekly_report
@reboot /usr/local/bin/init_system"""
        with tempfile.NamedTemporaryFile(mode='w', delete=False) as f:
            f.write(content)
            temp_file = f.name

        try:
            checker = CronHealthChecker(temp_file)
            checker.run()
            assert len(checker.results) == 3
        finally:
            os.unlink(temp_file)

    def test_checker_text_output(self):
        import tempfile
        import os

        with tempfile.NamedTemporaryFile(mode='w', delete=False) as f:
            f.write("0 * * * * /usr/bin/backup\n")
            temp_file = f.name

        try:
            checker = CronHealthChecker(temp_file)
            checker.run()
            checker.output_format = "text"
        finally:
            os.unlink(temp_file)

    def test_checker_json_output(self):
        import tempfile
        import os

        with tempfile.NamedTemporaryFile(mode='w', delete=False) as f:
            f.write("0 * * * * /usr/bin/backup\n")
            temp_file = f.name

        try:
            checker = CronHealthChecker(temp_file)
            checker.run()
            checker.output_format = "json"
        finally:
            os.unlink(temp_file)
