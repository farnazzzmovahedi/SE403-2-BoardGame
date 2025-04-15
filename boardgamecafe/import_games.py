import pandas as pd
from django.core.management.base import BaseCommand
from cafe.models import Game
from django.utils import timezone

class Command(BaseCommand):
    help = 'Import board games from BGG dataset'

    def handle(self, *args, **kwargs):
  
        file_path = 'BGG_Data_Set.xlsx'
        
        df = pd.read_excel(file_path)
        
       
        Game.objects.all().delete()
        
     
        for index, row in df.iterrows():
            Game.objects.create(
                name=row['Name'],
                year_published=row['Year Published'],
                min_players=row['Min Players'],
                max_players=row['Max Players'],
                play_time=row['Play Time'],
                min_age=row['Min Age'],
                users_rated=row['Users Rated'],
                rating_average=row['Rating Average'],
                bgg_rank=row['BGG Rank'],
                complexity_average=row['Complexity Average'],
                owned_users=row['Owned Users'],
                mechanics=row['Mechanics'],
                domains=row['Domains'],
                description='',  # فعلاً خالی، اگه توضیحات داری اضافه کن
                created_at=timezone.now()
            )
        
        self.stdout.write(self.style.SUCCESS(f'Successfully imported {len(df)} games'))