from django.core.management.base import BaseCommand
from games.models import Game
import json
import ast


class Command(BaseCommand):
    help = 'Fix invalid JSON in domains field of Game model'

    def handle(self, *args, **options):
        for game in Game.objects.filter(domains__isnull=False):
            try:
                json.loads(game.domains)
                self.stdout.write(f"Game ID {game.game_id}: Valid JSON - {game.domains}")
            except json.JSONDecodeError:
                try:
                    domains_list = ast.literal_eval(game.domains)
                    if isinstance(domains_list, list):
                        game.domains = json.dumps(domains_list)
                        game.save()
                        self.stdout.write(self.style.SUCCESS(
                            f"Fixed Game ID {game.game_id}: {game.domains}"
                        ))
                    else:
                        self.stdout.write(self.style.WARNING(
                            f"Game ID {game.game_id} has invalid format: {game.domains}"
                        ))
                except (ValueError, SyntaxError):
                    self.stdout.write(self.style.ERROR(
                        f"Could not fix Game ID {game.game_id}: {game.domains}"
                    ))