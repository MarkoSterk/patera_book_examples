from patera.cli import CLIController, cli_controller, command


@cli_controller(name="greetings")
class GreetingCLI(CLIController):
    @command("repeat", help="Print a greeting several times")
    async def repeat(self, name: str, times: int = 1):
        for _ in range(times):
            print(f"Hello, {name}!")

