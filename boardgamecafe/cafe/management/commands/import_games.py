import pandas as pd
import numpy as np
from django.core.management.base import BaseCommand
from cafe.models import Game
from django.utils import timezone


class Command(BaseCommand):
    help = 'Import board games from BGG dataset'

    def handle(self, *args, **kwargs):
        file_path = 'BGG_Data_Set.xlsx'
        df = pd.read_excel(file_path)

        # جایگزین کردن NaN با مقدار پیش‌فرض
        df['Year Published'] = df['Year Published'].fillna(0).astype(int)
        df['Min Players'] = df['Min Players'].fillna(1).astype(int)
        df['Max Players'] = df['Max Players'].fillna(4).astype(int)
        df['Play Time'] = df['Play Time'].fillna(30).astype(int)
        df['Min Age'] = df['Min Age'].fillna(8).astype(int)
        df['Users Rated'] = df['Users Rated'].fillna(0).astype(int)
        df['Rating Average'] = df['Rating Average'].fillna(0.0).astype(float)
        df['BGG Rank'] = df['BGG Rank'].fillna(0).astype(int)
        df['Complexity Average'] = df['Complexity Average'].fillna(0.0).astype(float)
        df['Owned Users'] = df['Owned Users'].fillna(0).astype(int)
        df['Mechanics'] = df['Mechanics'].fillna('').astype(str)
        df['Domains'] = df['Domains'].fillna('').astype(str)

        Game.objects.all().delete()  # پاک کردن داده‌های قبلی

        for index, row in df.iterrows():
            try:
                Game.objects.create(
                    name=row['Name'],
                    year_published=row['Year Published'],
                    min_players=row['Min Players'],
                    max_players=row['Max Players'],
                    play_time_minutes=row['Play Time'],
                    min_age=row['Min Age'],
                    users_rated=row['Users Rated'],
                    rating_average=row['Rating Average'],
                    bgg_rank=row['BGG Rank'],
                    complexity_average=row['Complexity Average'],
                    owned_users=row['Owned Users'],
                    mechanics=row['Mechanics'],
                    domains=row['Domains'],
                    description='',
                    created_at=timezone.now()
                )
            except Exception as e:
                self.stdout.write(self.style.ERROR(f'Error importing game at index {index}: {e}'))

        self.stdout.write(self.style.SUCCESS(f'Successfully imported {len(df)} games'))