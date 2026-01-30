from cron_health_checker.cli.cron_checker import CronHealthChecker
from cron_health_checker.cli.args import parse_args


def main():
    args = parse_args()
    checker = CronHealthChecker(
        crontab_path=args.crontab,
        output_format=args.output,
        verbose=args.verbose
    )
    checker.run()


if __name__ == '__main__':
    main()
