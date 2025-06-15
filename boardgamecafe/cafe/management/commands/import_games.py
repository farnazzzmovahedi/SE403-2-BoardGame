import pandas as pd
import numpy as np
from django.core.management.base import BaseCommand
from cafe.models import Game
import json

class Command(BaseCommand):
    help = 'Import board games from BGG dataset'

    def handle(self, *args, **kwargs):
        file_path = 'BGG_data_set_farsi.xlsx'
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
        df['Complexity Average'] = df['Complexity Average'].fillna('').astype(str)
        df['Owned Users'] = df['Owned Users'].fillna(0).astype(int)
        df['Mechanics'] = df['Mechanics'].fillna('').astype(str)
        df['Domains'] = df['Domains'].fillna('').astype(str)

        # پاک کردن داده‌های قبلی
        Game.objects.all().delete()

        for index, row in df.iterrows():
            try:
                # پردازش فیلد domains
                domains = row['Domains'].strip()
                if domains:
                    domains_list = [domain.strip() for domain in domains.split(',')]
                else:
                    domains_list = []

                # پردازش فیلد mechanics
                mechanics = row['Mechanics'].strip()
                if mechanics:
                    mechanics_list = [mechanic.strip() for mechanic in mechanics.split(',')]
                else:
                    mechanics_list = []

                # ذخیره مستقیم لیست‌ها (JSONField خودش به JSON تبدیل می‌کند)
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
                    mechanics=mechanics_list,
                    domains=domains_list,
                    description=''
                )
            except Exception as e:
                self.stdout.write(self.style.ERROR(f'Error importing game at index {index}: {e}'))

        self.stdout.write(self.style.SUCCESS(f'Successfully imported {len(df)} games'))