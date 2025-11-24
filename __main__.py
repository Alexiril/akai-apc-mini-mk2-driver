"""Entry point for the Akai APC mini mk2 driver application."""

from base.application import Application


def main() -> None:
    """Main entry point of the application."""
    Application().run()


if __name__ == "__main__":
    main()
